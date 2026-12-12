"""Python queue check: the hand calculation and a point-queue model of the same intersection.

1. Hand calculation: two stages share 40 s, equal service rates; A has 6 new vehicles,
   B has 2 vehicles stopped 60 s. Expected split 30/10 s for beta = 0 and 24/16 s for beta = 1.
2. Point-queue model: vehicles from the same demand files join a FIFO queue at the stop line and leave
   at the calibrated service rate while their stage is green. Checks vehicle conservation every step
   and gives the theory-level metrics for Webster and AW-PF (no car-following, no start-up loss).
3. Replay (--replay, after the SUMO runs): the same point-queue model plays, cycle by cycle, the greens that
   per-cycle AW-PF gave in SUMO (logs/cycles.csv). If its beta ratio then matches SUMO, the gap between
   step 2 and SUMO comes from the greens the controller chose, not from how the queues discharge.
"""
import argparse
import json
from collections import deque

import pandas as pd

from allocation import lane_workload_s, proportional_split, split_greens, stage_weights
from config import (ALL_RED_S, APPROACH_LENGTH_M, HARD_STOP_S, LANE_NAMES, MEASURE_END_S, MEASURE_START_S,
                    LOG_DIR, BASE_SCENARIOS, SEEDS, SPEED_LIMIT_MPS, STAGE_LANES, STAGES, STEP_S, YELLOW_S,
                    ARRIVAL_WINDOW_S)
from metrics import mean_wait, worst_movement_p95
from run_sim import ALL_LANES, load_manifest, load_service_rates, webster_for

FREE_TRAVEL_S = APPROACH_LENGTH_M / SPEED_LIMIT_MPS
POINT_QUEUE_METHODS = ("webster", "awpf_beta0", "awpf_beta1", "awpf_beta2")
REPLAY_GROUP, REPLAY_METHODS = "per_cycle", ("awpf_beta0", "awpf_beta1", "awpf_beta2")  # per-cycle AW-PF


def check_hand_calculation():
    expected = {0: {"A": 30.0, "B": 10.0}, 1: {"A": 24.0, "B": 16.0}}
    bounds_low, bounds_high = {"A": 0.0, "B": 0.0}, {"A": 40.0, "B": 40.0}
    for beta, split in expected.items():
        weights = {"A": lane_workload_s(6, 0.0, 0.0, 1.0, 0.0, beta),
                   "B": lane_workload_s(2, 0.0, 2 * 60.0, 1.0, 0.0, beta)}
        got = proportional_split(weights, 40.0, bounds_low, bounds_high)
        assert got == split, (beta, got)
        print(f"hand calculation beta={beta}: weights {weights['A']:.0f}:{weights['B']:.0f} -> "
              f"A {got['A']:.0f} s, B {got['B']:.0f} s  (matches)")


def point_queue_run(scenario, method, seed, service_rates, replay_greens=None):
    """One point-queue run. replay_greens: per-cycle greens to play instead of the method's own rule; after the
    last of them the method's own rule takes over until every measured vehicle has left."""
    manifest = load_manifest(scenario, seed)
    arrivals = sorted((float(r["depart_s"]) + FREE_TRAVEL_S, vid, (r["approach"], int(r["lane"])))
                      for vid, r in manifest.items())
    cycle_s, webster_greens = webster_for(scenario, service_rates)
    beta = None if method == "webster" else float(method.removeprefix("awpf_beta"))
    queues = {lane: deque() for lane in ALL_LANES}
    recent = {lane: deque() for lane in ALL_LANES}
    credit = {lane: 0.0 for lane in ALL_LANES}
    departures, max_queue = {}, {lane: 0 for lane in ALL_LANES}
    pending, time_left, active_stage = [], 0.0, None
    next_arrival, served, cycle_index, played = 0, 0, 0, []
    measured = {vid for vid, r in manifest.items() if MEASURE_START_S <= float(r["depart_s"]) < MEASURE_END_S}
    t = 0.0
    while t < HARD_STOP_S:
        if time_left <= 1e-9:
            if not pending:
                if replay_greens and cycle_index < len(replay_greens):
                    greens = replay_greens[cycle_index]
                elif beta is None:
                    greens = dict(webster_greens)
                else:
                    workloads = {lane: lane_workload_s(len(queues[lane]), len(recent[lane]) / ARRIVAL_WINDOW_S,
                                                       sum(t - a for a, _ in queues[lane]),
                                                       service_rates[lane[1]], cycle_s, beta)
                                 for lane in ALL_LANES}
                    greens = split_greens(stage_weights(workloads, STAGE_LANES), cycle_s)
                cycle_index += 1
                if MEASURE_START_S <= t < MEASURE_END_S:
                    played.append(greens)
                for stage in STAGES:
                    pending += [(stage, greens[stage]), (None, YELLOW_S), (None, ALL_RED_S)]
            active_stage, time_left = pending.pop(0)
        while next_arrival < len(arrivals) and arrivals[next_arrival][0] <= t:
            arrival_s, vid, lane = arrivals[next_arrival]
            queues[lane].append((arrival_s, vid))
            recent[lane].append(arrival_s)
            next_arrival += 1
        for lane in ALL_LANES:
            while recent[lane] and recent[lane][0] < t - ARRIVAL_WINDOW_S:
                recent[lane].popleft()
        if active_stage:
            for lane in STAGE_LANES[active_stage]:
                credit[lane] += service_rates[lane[1]] * STEP_S
                while credit[lane] >= 1.0 and queues[lane]:
                    _, vid = queues[lane].popleft()
                    departures[vid] = t
                    credit[lane] -= 1.0
                    served += 1
                if not queues[lane]:
                    credit[lane] = 0.0  # unused green is not banked
        queued = sum(len(q) for q in queues.values())
        assert next_arrival == served + queued, "vehicle conservation violated"
        if t >= MEASURE_START_S:
            for lane in ALL_LANES:
                max_queue[lane] = max(max_queue[lane], len(queues[lane]))
        time_left -= STEP_S
        t += STEP_S
        if t > MEASURE_END_S and measured.issubset(departures):
            break
    rows = [dict(approach=manifest[v]["approach"], movement=manifest[v]["movement"],
                 depart_s=float(manifest[v]["depart_s"]),
                 stopped_s=departures[v] - (float(manifest[v]["depart_s"]) + FREE_TRAVEL_S))
            for v in sorted(measured)]  # fixed order: set order changes between processes
    vehicles = pd.DataFrame(rows)
    worst, group, _ = worst_movement_p95(vehicles, scenario)
    return dict(scenario=scenario, method=method, seed=seed, mean_wait_s=mean_wait(vehicles),
                worst_p95_s=worst, worst_group=group, max_queue=max(max_queue.values()),
                unserved=len(measured - set(departures)),
                **{f"green_{p}_s": sum(g[p] for g in played) / len(played) for p in STAGES})  # mean per cycle


def sumo_greens(cycles, scenario, method, seed):
    """The complete cycles of one Round 1 SUMO run, in order (a run usually ends in the middle of a cycle)."""
    run = cycles[(cycles.group == REPLAY_GROUP) & (cycles.scenario == scenario) & (cycles.method == method)
                 & (cycles.seed == seed)].sort_values("start_s")
    return run[list(STAGES)].dropna().to_dict("records")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=len(SEEDS))
    parser.add_argument("--replay", action="store_true", help="play the greens of the Round 1 SUMO runs "
                                                              "(needs logs/cycles.csv)")
    args = parser.parse_args()
    service_rates = load_service_rates()
    seeds = SEEDS[:args.seeds]
    if args.replay:
        cycles = pd.read_csv(LOG_DIR / "cycles.csv")
        rows = [point_queue_run(s, m, seed, service_rates, sumo_greens(cycles, s, m, seed))
                for s in BASE_SCENARIOS for m in REPLAY_METHODS for seed in seeds]
        out = LOG_DIR / "point_queue_replay.csv"
    else:
        check_hand_calculation()
        rows = [point_queue_run(s, m, seed, service_rates)
                for s in BASE_SCENARIOS for m in POINT_QUEUE_METHODS for seed in seeds]
        out = LOG_DIR / "point_queue.csv"
    table = pd.DataFrame(rows)
    out.parent.mkdir(exist_ok=True)
    table.to_csv(out, index=False)
    print("conservation held at every step of", len(rows), "point-queue runs")
    print(table.groupby(["scenario", "method"])[["mean_wait_s", "worst_p95_s", "max_queue"]].mean().round(1))


if __name__ == "__main__":
    main()
