"""Live demo: two signal controllers on the same traffic, simulated in SUMO and drawn in the browser as they run.

Nothing is precomputed. Each panel runs its own SUMO (libsumo allows one per process) with the project's own
controller code, stepped in real time at the chosen speed. Changing a setting (pattern, demand level, seed,
controller, beta, start minute) restarts both panels from the start minute with the same cars; speed and pause
act at once.

Usage: python server.py [project folder] [--port 8000]   then open http://localhost:8000
Without a project folder it uses MO50000_Project4 next to this file, unpacking MO50000_Project4.zip from this
folder or the one above it if needed.
"""
import argparse
import errno
import json
import multiprocessing as mp
import signal
import sys
import tempfile
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from multiprocessing.connection import wait as wait_for_pipes
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_NAME = "MO50000_Project4"
FRAME_INTERVAL_S = 0.05      # wall time between frame checks (20 per second)
PROGRESS_EVERY_S = 0.3       # wall time between progress reports while skipping to the start minute
KEEPALIVE_S = 15.0           # an idle event stream sends a comment this often, so closed pages are noticed
VIEW_HALF_M = 70.0           # metres from the junction centre that the page draws
QUEUE_SPEED_MPS = 2.0        # slower cars beyond the view count as queued
STATS_EVERY_S = 10.0         # simulated seconds between updates of the hour statistics
PROJECT_LEVELS = {1.0: "", 1.3: "H", 1.5: "HH"}   # demand factor -> the project's scenario name suffix
DEMAND_RANGE = (0.1, 3.0)
SEEDS = list(range(20))      # the project's sample seeds (0-9 main, 10-19 replication)
CONTROLLERS = {"webster": "Webster (fixed)", "actuated": "Actuated (SUMO)",
               "awpf_cycle": "Per-cycle AW-PF", "awpf_stage": "Stage-wise AW-PF"}
DEFAULTS = {"pattern": "S3", "demand": 1.5, "seed": 11, "start_minute": 28.0, "speed": 10,
            "panels": [{"controller": "awpf_stage", "beta": 0.0}, {"controller": "awpf_stage", "beta": 1.0}]}


# ---------- demand levels the project did not run ----------

def use_custom_level(pattern, factor):
    """Put pattern x factor in the project's scenario table, scaled as config.py scales its own levels.

    It replaces any earlier custom level, so it always takes the same table position and, with it, the same
    random stream in demand.generate: a level and a seed always give the same cars.
    """
    from config import SCENARIOS
    name = f"{pattern}x{factor:g}"
    for old in [n for n in SCENARIOS if "x" in n]:
        del SCENARIOS[old]
    SCENARIOS[name] = [(start, {a: round(rate * factor) for a, rate in rates.items()})
                       for start, rates in SCENARIOS[pattern]]
    return name


def allow_over_capacity(run_sim):
    """Above capacity (flow ratio Y >= 1) Webster's cycle formula has no value and the project's code stops.

    The demo then keeps the longest allowed cycle, the value the formula is clipped to as Y nears 1; below
    capacity the plan is the project's own. All controllers take their cycle length from this plan.
    """
    from allocation import split_greens, webster_plan
    from config import CYCLE_MAX_S

    def plan(stage_flow_ratios):
        plan.flow_ratio = sum(stage_flow_ratios.values())
        if plan.flow_ratio < 1.0:
            return webster_plan(stage_flow_ratios)
        return CYCLE_MAX_S, split_greens(stage_flow_ratios, CYCLE_MAX_S)
    run_sim.webster_plan = plan


# ---------- one simulation, inside its own process ----------

class Cancelled(Exception):
    """A newer start was asked for while this one was still skipping ahead."""


class Panel:
    """One SUMO run with one controller, set up and stepped exactly as run_sim.run does it."""

    def __init__(self, spec, report=None):
        import pandas as pd
        import demand
        import run_sim
        from config import ACTUATED_FILE, HARD_STOP_S, MEASURE_END_S, MEASURE_START_S, NET_FILE, STEP_S
        from metrics import mean_wait, worst_movement_p95
        self.pd, self.run_sim, self.traci = pd, run_sim, run_sim.traci
        self.mean_wait, self.worst_movement_p95 = mean_wait, worst_movement_p95
        self.hard_stop_s, self.measure_end_s = HARD_STOP_S, MEASURE_END_S
        if spec["custom_factor"] is not None:
            use_custom_level(spec["pattern"], spec["custom_factor"])
        demand.DEMAND_DIR = Path(spec["demand_dir"])
        scenario, seed, controller = spec["scenario"], spec["seed"], spec["controller"]
        self.scenario = scenario
        traci = self.traci

        states = run_sim.load_signal_states()
        service_rates = run_sim.load_service_rates()
        self.states = states
        self.manifest = run_sim.load_manifest(scenario, seed)
        self.measured = {vid for vid, row in self.manifest.items()
                         if MEASURE_START_S <= float(row["depart_s"]) < MEASURE_END_S}
        cmd = [run_sim.SUMO_BINARY, "-n", str(NET_FILE), "-r", str(demand.route_file(scenario, seed)),
               "--step-length", str(STEP_S), "--time-to-teleport", "-1", "--collision.action", "warn",
               "--collision.check-junctions", "true", "--no-step-log", "true", "--duration-log.disable", "true",
               "--seed", "0", "--no-warnings", "true"]
        if controller == "actuated":
            cmd += ["-a", str(ACTUATED_FILE)]
        traci.start(cmd)
        try:
            cycle_s, webster_greens = run_sim.webster_for(scenario, service_rates)
            self.flow_ratio = run_sim.webster_plan.flow_ratio
            self.log = run_sim.VehicleLog(self.manifest)
            self.signal = None
            beta = spec["beta"]
            if controller == "actuated":
                traci.trafficlight.setProgram(run_sim.TLS_ID, "actuated")
            elif controller == "webster":
                self.signal = run_sim.CycleSignal(states, run_sim.whole_cycle(lambda now: dict(webster_greens)))
            elif controller == "awpf_stage":
                self.signal = run_sim.CycleSignal(states, run_sim.awpf_stagewise(self.log, beta, cycle_s,
                                                                                 service_rates))
            else:
                self.signal = run_sim.CycleSignal(states, run_sim.awpf_cycle(self.log, beta, cycle_s, service_rates))
            self.cycle_s = cycle_s
            self.centre = traci.junction.getPosition(run_sim.TLS_ID)
            self.now = traci.simulation.getTime()
            self.stats, self.stats_time = {}, -1e9
            self.advance_to(spec["start_s"], report)
        except BaseException:
            traci.close()
            raise

    def step(self):
        """One simulation step, in the same order as run_sim.run."""
        traci = self.traci
        if self.signal:
            self.signal.advance(self.now)
        traci.simulationStep()
        self.now = traci.simulation.getTime()
        self.log.update(self.now)
        # Also read position and heading of new cars, for drawing; this does not change the simulation.
        for vid in traci.simulation.getDepartedIDList():
            traci.vehicle.subscribe(vid, [traci.constants.VAR_SPEED, traci.constants.VAR_POSITION,
                                          traci.constants.VAR_ANGLE])

    def advance_to(self, t, report=None):
        last_report = time.monotonic()
        while self.now < t - 1e-9:
            self.step()
            if report and time.monotonic() - last_report >= PROGRESS_EVERY_S:
                report(self.now)
                last_report = time.monotonic()

    def finished(self):
        """The end rule of run_sim.run: every measured car has left, or the hard stop."""
        return self.now >= self.hard_stop_s or (self.now > self.measure_end_s
                                                and self.measured.issubset(self.log.arrival_s))

    def geometry(self):
        """Lane centre lines, junction outline and which signal character belongs to which lane."""
        traci, (cx, cy) = self.traci, self.centre

        def local(shape):
            return [[round(x - cx, 2), round(y - cy, 2)] for x, y in shape]

        lanes = [{"id": lid, "shape": local(traci.lane.getShape(lid)), "width": traci.lane.getWidth(lid)}
                 for lid in traci.lane.getIDList() if not lid.startswith(":")]
        links = [group[0][0] if group else None for group in traci.trafficlight.getControlledLinks(self.run_sim.TLS_ID)]
        return {"lanes": lanes, "junction": local(traci.junction.getShape(self.run_sim.TLS_ID)), "link_lanes": links,
                "view_half_m": VIEW_HALF_M, "cycle_s": self.cycle_s, "flow_ratio": self.flow_ratio}

    def hour_stats(self):
        """Mean wait and worst-movement p95 of the measured cars that have finished so far (project metrics)."""
        rows = [dict(approach=self.manifest[vid]["approach"], movement=self.manifest[vid]["movement"],
                     depart_s=float(self.manifest[vid]["depart_s"]), stopped_s=self.log.stopped_s[vid])
                for vid in self.measured if vid in self.log.arrival_s]
        if not rows:
            return {"finished": 0}
        cars = self.pd.DataFrame(rows)
        worst, group, _ = self.worst_movement_p95(cars, self.scenario)
        return {"finished": len(rows), "p95": worst, "p95_group": group, "mean": self.mean_wait(cars)}

    def frame(self):
        traci, (cx, cy) = self.traci, self.centre
        position, angle, speed = (traci.constants.VAR_POSITION, traci.constants.VAR_ANGLE,
                                  traci.constants.VAR_SPEED)
        cars, hidden, longest = [], {"N": 0, "E": 0, "S": 0, "W": 0}, 0.0
        for vid, values in traci.vehicle.getAllSubscriptionResults().items():
            if position not in values:
                continue
            x, y = values[position][0] - cx, values[position][1] - cy
            stopped = self.log.stopped_s[vid]
            longest = max(longest, stopped)
            if abs(x) <= VIEW_HALF_M + 6 and abs(y) <= VIEW_HALF_M + 6:
                cars.append([vid, round(x, 2), round(y, 2), round(values[angle], 1), round(stopped, 1)])
            elif values[speed] < QUEUE_SPEED_MPS and traci.vehicle.getRoadID(vid).endswith("_in"):
                hidden[self.manifest[vid]["approach"]] += 1
        done = self.finished()
        if done or self.now - self.stats_time >= STATS_EVERY_S:
            self.stats, self.stats_time = self.hour_stats(), self.now
        state = traci.trafficlight.getRedYellowGreenState(self.run_sim.TLS_ID)
        greens = {}
        if self.signal and self.signal.cycles:
            greens = {k: v for k, v in self.signal.cycles[-1].items() if k != "start_s"}
        return {"t": self.now, "cars": cars, "hidden": hidden, "longest": longest, "state": state,
                "stage": self.run_sim.stage_label(state, self.states), "greens": greens, "done": done, **self.stats}

    def close(self):
        self.traci.close()


def panel_process(project_dir, conn):
    """Serve one Panel: ('start', spec) -> geometry and frame, ('advance', t) -> frame.

    While a start skips ahead it sends {'progress': t} now and then, and gives up if the coordinator has sent
    anything meanwhile (a 'cancel'); a 'cancel' that comes after its start has finished is ignored.
    """
    signal.signal(signal.SIGINT, signal.SIG_IGN)  # Ctrl+C stops the server, which ends this process
    sys.path.insert(0, str(Path(project_dir) / "src"))
    import pandas  # noqa: F401  (loaded here so the first start does not wait for it)
    import run_sim
    allow_over_capacity(run_sim)
    conn.send({"ready": True})

    def report(now):
        if conn.poll():
            raise Cancelled
        conn.send({"progress": now})

    panel = None
    while True:
        message = conn.recv()
        try:
            if message[0] == "start":
                if panel:
                    panel, old = None, panel
                    old.close()
                panel = Panel(message[1], report)
                conn.send({"ok": True, "geometry": panel.geometry(), "frame": panel.frame()})
            elif message[0] == "advance":
                panel.advance_to(message[1])
                conn.send({"ok": True, "frame": panel.frame()})
        except Cancelled:
            conn.send({"ok": False, "cancelled": True})
        except Exception as error:  # report to the page instead of dying silently
            conn.send({"ok": False, "error": f"{type(error).__name__}: {error}"})


# ---------- the show: two panels in lockstep, sent to every open page ----------

class Inbox:
    """Messages waiting for one open page.

    Putting never blocks: each kind of message keeps only its newest copy, so a slow or hidden page skips
    frames instead of holding up the simulation.
    """

    def __init__(self):
        self.ready = threading.Condition()
        self.waiting = {}  # message type -> newest text, in order of arrival

    def put(self, kind, text):
        with self.ready:
            if kind == "setup":
                self.waiting.pop("frame", None)  # a frame of the previous run must not follow the new layout
            self.waiting.pop(kind, None)
            self.waiting[kind] = text
            self.ready.notify()

    def take(self, timeout):
        with self.ready:
            if not self.waiting:
                self.ready.wait(timeout)
            texts, self.waiting = list(self.waiting.values()), {}
        return texts


class StartCancelled(Exception):
    pass


class Show:
    def __init__(self, project_dir):
        sys.path.insert(0, str(Path(project_dir) / "src"))
        import demand
        from config import HARD_STOP_S, MEASURE_START_S, STEP_S
        self.demand = demand
        self.measure_start_s, self.step_s, self.hard_stop_s = MEASURE_START_S, STEP_S, HARD_STOP_S
        self.project_demand_dir = Path(project_dir) / "data" / "demand"
        self.extra_demand = tempfile.TemporaryDirectory(prefix="live_demand_")
        context = mp.get_context("spawn")
        self.pipes = []
        for _ in range(2):
            ours, theirs = context.Pipe()
            context.Process(target=panel_process, args=(project_dir, theirs), daemon=True).start()
            self.pipes.append(ours)
        self.send_lock = threading.Lock()     # the run thread and a cancel may send at the same time
        self.lock = threading.Lock()          # one exchange with the panels at a time
        self.clients, self.clients_lock = [], threading.Lock()
        self.settings = json.loads(json.dumps(DEFAULTS))
        self.speed, self.paused, self.running, self.starting = DEFAULTS["speed"], False, False, False
        self.sim_t, self.target_t = 0.0, 0.0
        self.setup_message = self.last_frame = self.status_message = None
        self.wanted, self.start_lock, self.request_lock = None, threading.Lock(), threading.Lock()
        self.loaded = False

    # sending to pages and panels

    def broadcast(self, message):
        text = json.dumps(message, separators=(",", ":"))
        with self.clients_lock:
            for inbox in self.clients:
                inbox.put(message["type"], text)

    def connect(self, inbox):
        """Add a page and give it the current layout, state, frame and status."""
        with self.clients_lock:
            self.clients.append(inbox)
            for message in (self.setup_message, self.state(), self.last_frame, self.status_message):
                if message:
                    inbox.put(message["type"], json.dumps(message, separators=(",", ":")))

    def disconnect(self, inbox):
        with self.clients_lock:
            self.clients.remove(inbox)

    def status(self, text, error=False):
        self.status_message = {"type": "status", "text": text, "error": error}
        self.broadcast(self.status_message)

    def send(self, pipe, message):
        with self.send_lock:
            pipe.send(message)

    def exchange(self, messages, on_progress=None):
        """Send one message to each panel process and wait for both replies (they compute in parallel)."""
        for pipe, message in zip(self.pipes, messages):
            self.send(pipe, message)
        replies, progress = [None, None], [None, None]
        while None in replies:
            for pipe in wait_for_pipes([p for p, r in zip(self.pipes, replies) if r is None]):
                index, message = self.pipes.index(pipe), pipe.recv()
                if "progress" in message:
                    progress[index] = message["progress"]
                    if on_progress and None not in progress:
                        on_progress(min(progress))
                else:
                    replies[index] = message
        if any(reply.get("cancelled") for reply in replies):
            raise StartCancelled
        errors = [reply["error"] for reply in replies if not reply["ok"]]
        if errors:
            raise RuntimeError("; ".join(dict.fromkeys(errors)))
        return replies

    # starting a run

    def demand_for(self, settings):
        """Scenario name and demand folder for the chosen pattern, level and seed.

        The project's own files are used where they exist (factors 1.0, 1.3 and 1.5); anything else is made
        now by the project's demand code into a temporary folder.
        """
        pattern, factor, seed = settings["pattern"], settings["demand"], settings["seed"]
        suffix = PROJECT_LEVELS.get(factor)
        scenario = pattern + suffix if suffix is not None else use_custom_level(pattern, factor)
        spec = {"scenario": scenario, "pattern": pattern, "custom_factor": None if suffix is not None else factor,
                "demand_dir": str(self.project_demand_dir)}
        file_name = self.demand.route_file(scenario, seed).name
        if not (self.project_demand_dir / file_name).exists():
            spec["demand_dir"] = self.extra_demand.name
            self.demand.DEMAND_DIR = Path(self.extra_demand.name)
            if not (self.demand.DEMAND_DIR / file_name).exists():
                self.demand.write_files(scenario, seed, self.demand.generate(scenario, seed))
        return spec

    def clean(self, settings):
        """Settings in their allowed ranges and types, as the page shows them back."""
        low, high = DEMAND_RANGE
        return {"pattern": settings["pattern"] if settings["pattern"] in ("S1", "S2", "S3") else "S3",
                "demand": round(min(max(float(settings["demand"]), low), high), 2),
                "seed": int(settings["seed"]) if int(settings["seed"]) in SEEDS else SEEDS[0],
                "start_minute": min(max(float(settings["start_minute"]), 0.0), 59.0),
                "panels": [{"controller": p["controller"] if p["controller"] in CONTROLLERS else "webster",
                            "beta": max(float(p["beta"] or 0), 0.0)} for p in settings["panels"]]}

    def request_run(self, settings):
        """Start these settings; a start still skipping ahead is given up, and requests made meanwhile replace
        each other, so only the newest settings run."""
        settings = self.clean(settings)
        with self.request_lock:
            self.wanted = settings
            if self.starting:
                for pipe in self.pipes:
                    self.send(pipe, ("cancel",))
        threading.Thread(target=self.run_wanted, daemon=True).start()

    def run_wanted(self):
        with self.start_lock:
            with self.request_lock:  # taking the settings and marking the start happen together
                settings, self.wanted = self.wanted, None
                if settings is None:
                    return
                self.starting = True
            try:
                self.run(settings)
            finally:
                with self.request_lock:
                    self.starting = False

    def run(self, settings):
        target_minute = settings["start_minute"]
        start_s = round((self.measure_start_s + 60.0 * target_minute) / self.step_s) * self.step_s

        def progress(t):
            minute = (t - self.measure_start_s) / 60.0
            where = "warm-up" if minute < 0 else f"minute {int(minute)}"
            self.status(f"Simulating unseen up to minute {target_minute:g}: at {where}")

        with self.lock:
            self.running = False
            if not self.loaded:
                self.status("Loading SUMO. The first start after installing takes 1 to 2 minutes, while macOS "
                            "checks the new files once; later starts take a few seconds.")
                for pipe in self.pipes:
                    pipe.recv()  # {"ready": True}
                self.loaded = True
            self.status("Preparing the cars…")
            try:
                spec = self.demand_for(settings)
                if self.wanted is not None:  # newer settings came in while the cars were being made
                    return
                replies = self.exchange([("start", dict(spec, seed=settings["seed"], controller=panel["controller"],
                                                        beta=panel["beta"], start_s=start_s))
                                         for panel in settings["panels"]], progress)
            except StartCancelled:
                return
            except Exception as error:
                self.status(f"Could not start: {error}", error=True)
                return
            self.settings = settings
            self.sim_t = self.target_t = replies[0]["frame"]["t"]
            flow_ratio = replies[0]["geometry"]["flow_ratio"]
            self.setup_message = {"type": "setup", "settings": settings, "scenario": spec["scenario"],
                                  "geometry": replies[0]["geometry"], "flow_ratio": flow_ratio,
                                  "measure_start_s": self.measure_start_s, "step_s": self.step_s}
            self.broadcast(self.setup_message)
            self.publish_frames([reply["frame"] for reply in replies])
            self.running, self.paused = True, False
            self.broadcast(self.state())
            if flow_ratio >= 1.0:
                self.status(f"Demand ×{settings['demand']:g} is above the junction's capacity (flow ratio "
                            f"{flow_ratio:.2f}): queues grow under every controller. No fixed plan exists, so "
                            f"the cycle stays at its {replies[0]['geometry']['cycle_s']:g} s maximum.")
            else:
                self.status("")

    # running

    def loop(self):
        """Advance both simulations at the chosen speed of real time and send each new step to the pages."""
        last = time.monotonic()
        while True:
            time.sleep(FRAME_INTERVAL_S)
            now = time.monotonic()
            elapsed, last = now - last, now
            with self.lock:
                if not self.running or self.paused:
                    continue
                self.target_t += min(elapsed, 0.25) * self.speed
                steps = int((self.target_t - self.sim_t) / self.step_s + 1e-9)
                if steps < 1:
                    continue
                self.sim_t += steps * self.step_s
                try:
                    replies = self.exchange([("advance", self.sim_t)] * 2)
                except Exception as error:
                    self.running = False
                    self.status(f"Simulation stopped: {error}", error=True)
                    continue
                frames = [reply["frame"] for reply in replies]
                self.publish_frames(frames)
                if all(frame["done"] for frame in frames):
                    self.running = False
                    self.status("End of the run: every car of the measured hour has left; the figures are final. "
                                "Restart to run again.")

    def publish_frames(self, frames):
        self.last_frame = {"type": "frame", "speed": self.speed, "frames": frames}
        self.broadcast(self.last_frame)

    def state(self):
        return {"type": "state", "speed": self.speed, "paused": self.paused}

    def control(self, request):
        action = request.get("action")
        if action == "run":
            self.request_run(request["settings"])
        elif action == "pause":
            self.paused = True
        elif action == "resume":
            self.paused = False
        elif action == "speed":
            self.speed = float(request["value"])
        self.broadcast(self.state())
        return {"ok": True}


def make_handler(show):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send_body(self, body, content_type):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.send_body((HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/options":
                body = {"seeds": SEEDS, "levels": {f"{k:g}": v for k, v in PROJECT_LEVELS.items()},
                        "demand_range": DEMAND_RANGE, "controllers": CONTROLLERS, "defaults": DEFAULTS}
                self.send_body(json.dumps(body).encode(), "application/json")
            elif self.path == "/events":
                self.stream_events()
            else:
                self.send_error(404)

        def stream_events(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            inbox = Inbox()
            show.connect(inbox)
            try:
                while True:
                    texts = inbox.take(KEEPALIVE_S)
                    chunk = "".join(f"data: {text}\n\n" for text in texts) or ": keepalive\n\n"
                    self.wfile.write(chunk.encode())
                    self.wfile.flush()
            except OSError:  # the page was closed
                pass
            finally:
                show.disconnect(inbox)

        def do_POST(self):
            if self.path != "/control":
                self.send_error(404)
                return
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.send_body(json.dumps(show.control(request)).encode(), "application/json")

    return Handler


def find_project():
    """The project folder around or next to this one, unpacked from its zip if only the zip is there."""
    if (HERE.parent / "src" / "run_sim.py").exists():  # this folder inside the project
        return HERE.parent
    for folder in (HERE, HERE.parent):
        if (folder / PROJECT_NAME / "src" / "run_sim.py").exists():
            return folder / PROJECT_NAME
    for folder in (HERE, HERE.parent):
        archive = folder / f"{PROJECT_NAME}.zip"
        if archive.exists():
            print(f"Unpacking {archive} into {HERE}")
            with zipfile.ZipFile(archive) as project_zip:
                project_zip.extractall(HERE)
            return HERE / PROJECT_NAME
    sys.exit(f"No {PROJECT_NAME} folder or zip found next to {HERE}; give its path: python server.py <folder>")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project", nargs="?", help=f"folder of {PROJECT_NAME} (with src/ and data/)")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    project = Path(args.project).resolve() if args.project else find_project()
    if not (project / "src" / "run_sim.py").exists():
        sys.exit(f"{project} is not the {PROJECT_NAME} folder (no src/run_sim.py)")
    try:  # take the port before starting SUMO, so a busy port ends here with a clear message
        server = ThreadingHTTPServer(("127.0.0.1", args.port), BaseHTTPRequestHandler)
    except OSError as error:
        if error.errno != errno.EADDRINUSE:
            raise
        sys.exit(f"Port {args.port} is already in use, most likely by a demo server that is still running or was "
                 f"paused with Ctrl+Z. Stop it: in its terminal run `fg`, then press Ctrl+C. "
                 f"Or start this one on another port: --port {args.port + 1}")
    show = Show(project)
    server.RequestHandlerClass = make_handler(show)
    server.daemon_threads = True
    threading.Thread(target=show.loop, daemon=True).start()
    show.request_run(show.settings)
    print(f"Live demo at http://localhost:{args.port}  (Ctrl+C to stop)")
    print("The first start after installing takes 1 to 2 minutes while macOS checks the new SUMO files once.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
