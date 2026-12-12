"""Run one group of SUMO simulations in parallel.

Groups (720 runs in total):
per_cycle         Round 1: Webster, actuated, AW-PF beta = 0, 1, 2 on S1-S3, seeds 0-9 (150 runs)
stagewise         Round 2: stage-wise AW-PF beta = 0, 1, 2 on S1-S3, seeds 0-9 (90 runs)
demand_x1.3       Round 3: Webster, actuated, stage-wise beta = 0, 1, 2 at 1.3x demand (150 runs)
demand_x1.5       Round 3: the same at 1.5x demand (150 runs)
replication_x1.5  Round 4: stage-wise beta = 0 and 1 at 1.5x demand on seeds 10-19 (60 runs)
cycle_120         Cycle-length control: stage-wise beta = 0 and 1 at 1.0x and 1.3x demand with a 120 s cycle,
                  the cycle that 1.5x demand gets (120 runs)
Usage: python run_all.py --group per_cycle --workers 2
"""
import argparse
import json
from multiprocessing import Pool

from config import (BASE_SCENARIOS, CONTROL_CYCLE_S, DEMAND_FACTORS, REPLICATION_SCENARIOS, REPLICATION_SEEDS,
                    RUNS_DIR, SEEDS, scenarios_at)

MAIN_METHODS = ("webster", "actuated", "awpf_beta0", "awpf_beta1")
SENSITIVITY_METHODS = ("awpf_beta2",)
STAGEWISE_METHODS = ("awpf_stage_beta0", "awpf_stage_beta1", "awpf_stage_beta2")
HIGH_DEMAND_METHODS = ("webster", "actuated") + STAGEWISE_METHODS
REPLICATION_GROUP = "replication_x1.5"
CYCLE_GROUP = "cycle_120"
# group -> (scenarios, methods, seeds)
GROUPS = {"per_cycle": (BASE_SCENARIOS, MAIN_METHODS + SENSITIVITY_METHODS, SEEDS),
          "stagewise": (BASE_SCENARIOS, STAGEWISE_METHODS, SEEDS),
          **{f"demand_x{factor}": (scenarios_at(suffix), HIGH_DEMAND_METHODS, SEEDS)
             for suffix, factor in DEMAND_FACTORS.items()},
          REPLICATION_GROUP: (REPLICATION_SCENARIOS, ("awpf_stage_beta0", "awpf_stage_beta1"), REPLICATION_SEEDS),
          CYCLE_GROUP: (BASE_SCENARIOS + scenarios_at("H"), ("awpf_stage_beta0", "awpf_stage_beta1"), SEEDS)}
GROUP_CYCLE_S = {CYCLE_GROUP: CONTROL_CYCLE_S}  # groups whose AW-PF runs replace the Webster cycle


def all_runs(group):
    """(scenario, method, seed, cycle_s) of every run in a group; cycle_s is None for the Webster cycle."""
    scenarios, methods, seeds = GROUPS[group]
    cycle_s = GROUP_CYCLE_S.get(group)
    return [(s, m, seed, cycle_s) for s in scenarios for m in methods for seed in seeds]


def run_one(task):
    from run_sim import run  # imported in the worker so each process holds its own SUMO instance
    scenario, method, seed, cycle_s = task
    return run(scenario, method, seed, cycle_s=cycle_s)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--group", choices=GROUPS, required=True)
    args = parser.parse_args()
    tasks = all_runs(args.group)
    with Pool(args.workers, maxtasksperchild=10) as pool:
        for i, name in enumerate(pool.imap_unordered(run_one, tasks), 1):
            print(f"[{i}/{len(tasks)}] {name}", flush=True)
    from run_sim import run_label
    problems = []
    for task in tasks:
        summary = json.loads((RUNS_DIR / run_label(*task) / "summary.json").read_text())
        if summary["collisions"] or summary["teleports"] or summary["measured_unserved"]:
            problems.append(summary["run"])
    print(f"done: {len(tasks)} runs; runs with collisions, teleports or unserved vehicles: {problems or 'none'}")


if __name__ == "__main__":
    main()
