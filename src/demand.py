"""Generate paired Poisson demand: one route file and one vehicle manifest per scenario and seed.

Every controller loads the same files, so all of them see identical vehicles, turns and lanes.
"""
import csv

import numpy as np

from config import (APPROACHES, COOLDOWN_DEMAND_S, DEMAND_DIR, LANE_L, LANE_T, LANE_TR, MEASURE_END_S,
                    REPLICATION_SCENARIOS, REPLICATION_SEEDS, SCENARIOS, SEEDS, THROUGH_ON_TR_SHARE, TURN_SHARES, TURN_TARGET, VEHICLE_TYPE,
                    approach_edge, exit_edge)

DEMAND_END_S = MEASURE_END_S + COOLDOWN_DEMAND_S
MOVEMENTS = tuple(TURN_SHARES)


def route_file(scenario, seed):
    return DEMAND_DIR / f"{scenario}_seed{seed}.rou.xml"


def manifest_file(scenario, seed):
    return DEMAND_DIR / f"{scenario}_seed{seed}.vehicles.csv"


def rate_segments(scenario, approach):
    """[(start_s, end_s, vehicles per second)] for one approach."""
    segments = SCENARIOS[scenario]
    bounds = [start for start, _ in segments] + [DEMAND_END_S]
    return [(bounds[i], bounds[i + 1], rates[approach] / 3600.0) for i, (_, rates) in enumerate(segments)]


def poisson_arrivals(rng, segments):
    times = []
    for start, end, rate in segments:
        t = start + rng.exponential(1.0 / rate)
        while t < end:
            times.append(t)
            t += rng.exponential(1.0 / rate)
    return times


def lane_shares():
    """Expected share of an approach's flow on each lane, implied by choose_lane()."""
    through = TURN_SHARES["T"]
    return {LANE_L: TURN_SHARES["L"], LANE_T: through * (1 - THROUGH_ON_TR_SHARE),
            LANE_TR: TURN_SHARES["R"] + through * THROUGH_ON_TR_SHARE}


def mean_hourly_flow(scenario, approach, start_s, end_s):
    """Time-averaged demand (veh/h) of one approach over [start_s, end_s)."""
    covered = 0.0
    for seg_start, seg_end, rate in rate_segments(scenario, approach):
        overlap = max(0.0, min(seg_end, end_s) - max(seg_start, start_s))
        covered += overlap * rate
    return covered / (end_s - start_s) * 3600.0


def choose_lane(rng, movement):
    if movement == "L":
        return LANE_L
    if movement == "R":
        return LANE_TR
    return LANE_TR if rng.random() < THROUGH_ON_TR_SHARE else LANE_T


def generate(scenario, seed):
    rng = np.random.default_rng([seed, list(SCENARIOS).index(scenario)])
    vehicles = []
    for approach in APPROACHES:
        for k, t in enumerate(poisson_arrivals(rng, rate_segments(scenario, approach))):
            movement = rng.choice(MOVEMENTS, p=[TURN_SHARES[m] for m in MOVEMENTS])
            vehicles.append(dict(vehicle_id=f"{approach}{k}", approach=approach, movement=str(movement),
                                 lane=choose_lane(rng, movement), depart_s=round(t, 2)))
    vehicles.sort(key=lambda v: v["depart_s"])
    return vehicles


def write_files(scenario, seed, vehicles):
    vtype = " ".join(f'{k}="{v}"' for k, v in VEHICLE_TYPE.items())
    lines = ['<routes>', f'  <vType {vtype}/>']
    for a in APPROACHES:
        for m in MOVEMENTS:
            lines.append(f'  <route id="{a}_{m}" edges="{approach_edge(a)} {exit_edge(TURN_TARGET[a][m])}"/>')
    for v in vehicles:
        lines.append(f'  <vehicle id="{v["vehicle_id"]}" type="car" route="{v["approach"]}_{v["movement"]}" '
                     f'depart="{v["depart_s"]:.2f}" departLane="{v["lane"]}" departSpeed="max"/>')
    lines.append('</routes>')
    route_file(scenario, seed).write_text("\n".join(lines) + "\n")
    with open(manifest_file(scenario, seed), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(vehicles[0]))
        writer.writeheader()
        writer.writerows(vehicles)


def main():
    DEMAND_DIR.mkdir(exist_ok=True)
    for scenario in SCENARIOS:
        seeds = SEEDS + (REPLICATION_SEEDS if scenario in REPLICATION_SCENARIOS else ())
        for seed in seeds:
            vehicles = generate(scenario, seed)
            write_files(scenario, seed, vehicles)
        print(f"{scenario}: {len(seeds)} seeds, last seed {len(vehicles)} vehicles")


if __name__ == "__main__":
    main()
