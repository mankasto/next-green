"""Run one simulation (scenario x controller x seed) and log every vehicle's stopped time.

Controllers: webster (fixed-time), actuated (SUMO gap-actuated), awpf_beta0/1/2 (waiting-aware allocation).
AW-PF uses the Webster cycle of the scenario unless --cycle gives another one.
Usage: python run_sim.py S2 awpf_beta1 0 [--cycle 120]
"""
import argparse
import csv
import json
import os
import sys
import time
from collections import defaultdict, deque

import libsumo as traci  # in-process SUMO; same API as the TraCI socket client, much faster
import sumo

from allocation import (green_budget, lane_workload_s, proportional_split, split_greens, stage_weights,
                        webster_plan)
from config import (ACTUATED_FILE, ALL_RED_S, APPROACHES, ARRIVAL_WINDOW_S, GREEN_MAX_S, GREEN_MIN_S,
                    HARD_STOP_S, LANE_NAMES, MEASURE_END_S, MEASURE_START_S, NET_FILE, RUNS_DIR, SERVICE_RATE_FILE, SIGNAL_FILE,
                    STAGE_LANES, STAGES, STEP_S, STOPPED_SPEED_MPS, YELLOW_S, lane_id)
from demand import lane_shares, manifest_file, mean_hourly_flow, route_file

SUMO_BINARY = os.path.join(sumo.SUMO_HOME, "bin", "sumo")
TLS_ID = "C"
METHODS = ("webster", "actuated", "awpf_beta0", "awpf_beta1", "awpf_beta2",
           "awpf_stage_beta0", "awpf_stage_beta1", "awpf_stage_beta2")
ALL_LANES = [(a, i) for a in APPROACHES for i in LANE_NAMES]
SPEED = traci.constants.VAR_SPEED


def load_signal_states():
    return json.loads(SIGNAL_FILE.read_text())["states"]


def load_service_rates():
    """Calibrated saturation service rate (veh/s) per lane type."""
    rates = json.loads(SERVICE_RATE_FILE.read_text())["service_rate_veh_per_s"]
    return {int(k): v for k, v in rates.items()}


def load_manifest(scenario, seed):
    with open(manifest_file(scenario, seed)) as f:
        return {row["vehicle_id"]: row for row in csv.DictReader(f)}


def webster_for(scenario, service_rates):
    """Fixed plan from the scenario's hourly-average lane flows over the measured window."""
    shares = lane_shares()
    lane_ratio = {}
    for approach, lane in ALL_LANES:
        flow = mean_hourly_flow(scenario, approach, MEASURE_START_S, MEASURE_END_S) / 3600.0 * shares[lane]
        lane_ratio[(approach, lane)] = flow / service_rates[lane]
    return webster_plan(stage_weights(lane_ratio, STAGE_LANES))


class VehicleLog:
    """Per-vehicle stopped time (speed < 0.1 m/s), insertion times and per-lane arrivals."""

    def __init__(self, manifest):
        self.manifest = manifest
        self.depart_s, self.depart_delay_s, self.arrival_s = {}, {}, {}
        self.stopped_s = defaultdict(float)
        self.speed = {}
        self.lane_arrivals = {lane: deque() for lane in ALL_LANES}

    def update(self, now):
        for vid in traci.simulation.getDepartedIDList():
            traci.vehicle.subscribe(vid, [SPEED])
            self.depart_s[vid] = traci.vehicle.getDeparture(vid)
            self.depart_delay_s[vid] = traci.vehicle.getDepartDelay(vid)
            row = self.manifest[vid]
            self.lane_arrivals[(row["approach"], int(row["lane"]))].append(now)
        for vid in traci.simulation.getArrivedIDList():
            self.arrival_s[vid] = now
        self.speed = {vid: values[SPEED] for vid, values in traci.vehicle.getAllSubscriptionResults().items()}
        for vid, speed in self.speed.items():
            if speed < STOPPED_SPEED_MPS:
                self.stopped_s[vid] += STEP_S

    def recent_arrival_rate(self, lane, now):
        arrivals = self.lane_arrivals[lane]
        while arrivals and arrivals[0] < now - ARRIVAL_WINDOW_S:
            arrivals.popleft()
        return len(arrivals) / ARRIVAL_WINDOW_S


class CycleSignal:
    """Plays green, yellow and all-red for P1..P4; asks green_for(now, stage, used_s) as each stage starts.

    used_s is the green already given in the current cycle, so the cycle length stays fixed.
    """

    def __init__(self, states, green_for):
        self.states = states
        self.green_for = green_for
        self.stage_index = -1
        self.used_s = 0.0
        self.pending = []
        self.time_left = 0.0
        self.cycles = []

    def advance(self, now):
        if self.time_left <= 1e-9:
            if not self.pending:
                self.stage_index = (self.stage_index + 1) % len(STAGES)
                stage = STAGES[self.stage_index]
                if self.stage_index == 0:
                    self.cycles.append({"start_s": now})
                    self.used_s = 0.0
                green = self.green_for(now, stage, self.used_s)
                self.cycles[-1][stage] = green
                self.used_s += green
                self.pending = [(self.states[stage]["green"], green), (self.states[stage]["yellow"], YELLOW_S),
                                (self.states["all_red"], ALL_RED_S)]
            state, self.time_left = self.pending.pop(0)
            traci.trafficlight.setRedYellowGreenState(TLS_ID, state)
        self.time_left -= STEP_S


def whole_cycle(plan_cycle):
    """Turn a plan made once at the start of P1 into per-stage greens."""
    plan = {}

    def green_for(now, stage, used_s):
        if stage == STAGES[0]:
            plan.update(plan_cycle(now))
        return plan[stage]
    return green_for


def stage_weights_now(log, now, beta, cycle_s, service_rates):
    """B_p for every stage from the current queues, stopped times and recent arrivals."""
    workloads = {}
    for approach, lane in ALL_LANES:
        vehicles = traci.lane.getLastStepVehicleIDs(lane_id(approach, lane))
        halting = [v for v in vehicles if log.speed.get(v, 1.0) < STOPPED_SPEED_MPS]
        summed_stop = sum(log.stopped_s[v] for v in halting)
        workloads[(approach, lane)] = lane_workload_s(
            len(halting), log.recent_arrival_rate((approach, lane), now), summed_stop,
            service_rates[lane], cycle_s, beta)
    return stage_weights(workloads, STAGE_LANES)


def awpf_cycle(log, beta, cycle_s, service_rates):
    """Per-cycle AW-PF: one allocation of the four greens at the start of each cycle."""
    return whole_cycle(lambda now: split_greens(stage_weights_now(log, now, beta, cycle_s, service_rates), cycle_s))


def awpf_stagewise(log, beta, cycle_s, service_rates):
    """Stage-wise AW-PF: each stage's green is decided when that stage starts.

    A stage's weight is measured just before its own green, so all four weights are taken at the same point
    of their red time. The current stage gets its proportional share of the green left in this cycle; the
    stages still to come enter the split with their last weight measured the same way.
    """
    last_weight = {}

    def green_for(now, stage, used_s):
        current = stage_weights_now(log, now, beta, cycle_s, service_rates)
        last_weight[stage] = current[stage]
        remaining = STAGES[STAGES.index(stage):]
        weights = {p: last_weight.get(p, current[p]) for p in remaining}
        return proportional_split(weights, green_budget(cycle_s) - used_s, GREEN_MIN_S, GREEN_MAX_S)[stage]
    return green_for


def stage_label(state, states):
    for stage in STAGES:
        if state == states[stage]["green"]:
            return stage
    return "yellow" if "y" in state else "all_red"


def run_label(scenario, method, seed, cycle_s=None):
    """Name of a run's output folder; a cycle other than the Webster one is part of the name."""
    cycle = f"_C{cycle_s:.0f}" if cycle_s else ""
    return f"{scenario}_{method}{cycle}_seed{seed}"


def run(scenario, method, seed, out_root=RUNS_DIR, tripinfo=False, cycle_s=None):
    """One run; cycle_s replaces the Webster cycle for AW-PF (None keeps the Webster cycle)."""
    if cycle_s and not method.startswith("awpf"):
        raise ValueError("only AW-PF takes another cycle; Webster and actuated keep their own timing")
    run_name = run_label(scenario, method, seed, cycle_s)
    out_dir = out_root / run_name
    out_dir.mkdir(parents=True, exist_ok=True)
    states = load_signal_states()
    service_rates = load_service_rates()
    manifest = load_manifest(scenario, seed)
    measured = {vid for vid, row in manifest.items() if MEASURE_START_S <= float(row["depart_s"]) < MEASURE_END_S}

    cmd = [SUMO_BINARY, "-n", str(NET_FILE), "-r", str(route_file(scenario, seed)), "--step-length", str(STEP_S),
           "--time-to-teleport", "-1", "--collision.action", "warn", "--collision.check-junctions", "true",
           "--no-step-log", "true", "--duration-log.disable", "true", "--seed", "0",
           "--log", str(out_dir / "sumo.log")]
    if method == "actuated":
        cmd += ["-a", str(ACTUATED_FILE)]
    if tripinfo:
        cmd += ["--tripinfo-output", str(out_dir / "tripinfo.xml")]
    traci.start(cmd)

    webster_cycle_s, webster_greens = webster_for(scenario, service_rates)
    cycle_s = cycle_s or webster_cycle_s
    log = VehicleLog(manifest)
    signal = None
    if method == "actuated":
        traci.trafficlight.setProgram(TLS_ID, "actuated")
    elif method == "webster":
        signal = CycleSignal(states, whole_cycle(lambda now: dict(webster_greens)))
    elif method.startswith("awpf_stage_beta"):
        beta = float(method.removeprefix("awpf_stage_beta"))
        signal = CycleSignal(states, awpf_stagewise(log, beta, cycle_s, service_rates))
    else:
        beta = float(method.removeprefix("awpf_beta"))
        signal = CycleSignal(states, awpf_cycle(log, beta, cycle_s, service_rates))

    lanes = {lane: lane_id(*lane) for lane in ALL_LANES}
    max_queue = {lane: 0 for lane in ALL_LANES}
    signal_changes, last_state = [], None
    collisions = teleports = 0
    wall_start = time.time()
    now = traci.simulation.getTime()
    while now < HARD_STOP_S:
        if signal:
            signal.advance(now)
        state = traci.trafficlight.getRedYellowGreenState(TLS_ID)
        if state != last_state:
            signal_changes.append((now, stage_label(state, states)))
            last_state = state
        traci.simulationStep()
        now = traci.simulation.getTime()
        log.update(now)
        collisions += traci.simulation.getCollidingVehiclesNumber()
        teleports += traci.simulation.getStartingTeleportNumber()
        if now >= MEASURE_START_S:
            for lane, lid in lanes.items():
                max_queue[lane] = max(max_queue[lane], traci.lane.getLastStepHaltingNumber(lid))
        if now > MEASURE_END_S and measured.issubset(log.arrival_s):
            break
    traci.close()

    write_outputs(out_dir, log, signal, signal_changes, max_queue, dict(
        run=run_name, scenario=scenario, method=method, seed=seed, cycle_s=cycle_s, webster_greens=webster_greens,
        end_s=now, measured_vehicles=len(measured), measured_unserved=len(measured - set(log.arrival_s)),
        collisions=collisions, teleports=teleports, wall_s=round(time.time() - wall_start, 1)))
    return run_name


def write_outputs(out_dir, log, signal, signal_changes, max_queue, summary):
    with open(out_dir / "vehicles.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["vehicle_id", "depart_s", "depart_delay_s", "arrival_s", "stopped_s"])
        for vid in log.depart_s:
            writer.writerow([vid, log.depart_s[vid], round(log.depart_delay_s[vid], 2),
                             log.arrival_s.get(vid, ""), log.stopped_s[vid]])
    with open(out_dir / "signal.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["start_s", "label"])
        writer.writerows(signal_changes)
    if signal:
        with open(out_dir / "cycles.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["start_s", *STAGES])
            writer.writeheader()
            writer.writerows(signal.cycles)
    summary["max_queue"] = {f"{a}_{LANE_NAMES[i]}": q for (a, i), q in max_queue.items()}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario")
    parser.add_argument("method", choices=METHODS)
    parser.add_argument("seed", type=int)
    parser.add_argument("--tripinfo", action="store_true", help="also write SUMO tripinfo for cross-checks")
    parser.add_argument("--cycle", type=float, help="AW-PF cycle length (s) instead of the Webster cycle")
    args = parser.parse_args()
    print(run(args.scenario, args.method, args.seed, tripinfo=args.tripinfo, cycle_s=args.cycle), file=sys.stderr)


if __name__ == "__main__":
    main()
