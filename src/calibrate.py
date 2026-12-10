"""Saturation-discharge test: measure each lane type's service rate mu (veh/s) in SUMO.

For every approach lane, a standing queue is released on green and the stop-line headways of
vehicles 5 to QUEUE_LENGTH are averaged (the first four include start-up loss). mu = 1 / mean headway.
"""
import json
import os

import libsumo as traci
import numpy as np
import sumo

from config import (APPROACHES, CALIBRATION_SEED, LANE_NAMES, NET_DIR, NET_FILE, SERVICE_RATE_FILE,
                    SIGNAL_FILE, STAGE_LANES, STEP_S, THROUGH_ON_TR_SHARE, TURN_SHARES, TURN_TARGET,
                    VEHICLE_TYPE, approach_edge, exit_edge)

SUMO_BINARY = os.path.join(sumo.SUMO_HOME, "bin", "sumo")
QUEUE_LENGTH = 25
SKIPPED_START_VEHICLES = 4
INSERT_HEADWAY_S = 2.0
GREEN_START_S = 150.0
TEST_END_S = 400.0
LANE_MOVEMENT = {0: None, 1: "T", 2: "L"}  # lane 0 (TR) mixes through and right turns


def tr_right_share():
    through_on_tr = TURN_SHARES["T"] * THROUGH_ON_TR_SHARE
    return TURN_SHARES["R"] / (TURN_SHARES["R"] + through_on_tr)


def write_queue_routes(path, approach, lane, rng):
    vtype = " ".join(f'{k}="{v}"' for k, v in VEHICLE_TYPE.items())
    lines = ['<routes>', f'  <vType {vtype}/>']
    for k in range(QUEUE_LENGTH):
        movement = LANE_MOVEMENT[lane] or ("R" if rng.random() < tr_right_share() else "T")
        edges = f"{approach_edge(approach)} {exit_edge(TURN_TARGET[approach][movement])}"
        lines.append(f'  <vehicle id="q{k}" type="car" depart="{k * INSERT_HEADWAY_S}" departLane="{lane}" '
                     f'departSpeed="max"><route edges="{edges}"/></vehicle>')
    lines.append('</routes>')
    path.write_text("\n".join(lines) + "\n")


def stage_serving(approach, lane):
    return next(stage for stage, lanes in STAGE_LANES.items() if (approach, lane) in lanes)


def discharge_headways(approach, lane, rng):
    route_path = NET_DIR / "calibration.rou.xml"
    write_queue_routes(route_path, approach, lane, rng)
    states = json.loads(SIGNAL_FILE.read_text())["states"]
    traci.start([SUMO_BINARY, "-n", str(NET_FILE), "-r", str(route_path), "--step-length", str(STEP_S),
                 "--time-to-teleport", "-1", "--no-step-log", "true", "--duration-log.disable", "true",
                 "--no-warnings", "true"])
    traci.trafficlight.setRedYellowGreenState("C", states["all_red"])
    crossed = {}
    edge = approach_edge(approach)
    while traci.simulation.getTime() < TEST_END_S and len(crossed) < QUEUE_LENGTH:
        if abs(traci.simulation.getTime() - GREEN_START_S) < 1e-9:
            traci.trafficlight.setRedYellowGreenState("C", states[stage_serving(approach, lane)]["green"])
        traci.simulationStep()
        now = traci.simulation.getTime()
        for vid in traci.vehicle.getIDList():
            if vid not in crossed and traci.vehicle.getRoadID(vid) != edge:
                crossed[vid] = now
    traci.close()
    times = [crossed[f"q{k}"] for k in range(QUEUE_LENGTH)]
    return np.diff(times)[SKIPPED_START_VEHICLES:]


def main():
    rng = np.random.default_rng(CALIBRATION_SEED)
    per_lane, per_type = {}, {lane: [] for lane in LANE_NAMES}
    for approach in APPROACHES:
        for lane in LANE_NAMES:
            headways = discharge_headways(approach, lane, rng)
            per_lane[f"{approach}_{LANE_NAMES[lane]}"] = round(float(headways.mean()), 3)
            per_type[lane].extend(headways.tolist())
    mean_headway = {lane: float(np.mean(h)) for lane, h in per_type.items()}
    result = {
        "service_rate_veh_per_s": {lane: round(1.0 / h, 4) for lane, h in mean_headway.items()},
        "saturation_flow_veh_per_h": {LANE_NAMES[lane]: round(3600.0 / h) for lane, h in mean_headway.items()},
        "mean_headway_s_per_lane": per_lane,
        "method": f"queue of {QUEUE_LENGTH}, headways of vehicles {SKIPPED_START_VEHICLES + 1}-{QUEUE_LENGTH}, "
                  f"TR lane right-turn share {tr_right_share():.2f}, seed {CALIBRATION_SEED}",
    }
    SERVICE_RATE_FILE.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
