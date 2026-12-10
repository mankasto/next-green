"""Run one group of SUMO simulations in parallel.

Groups (600 runs in total):
preregistered     Round 1: Webster, actuated, AW-PF beta = 0, 1, 2 on S1-S3, seeds 0-9 (150 runs)
stagewise         Round 2: stage-wise AW-PF beta = 0, 1, 2 on S1-S3, seeds 0-9 (90 runs)
demand_x1.3       Round 3: Webster, actuated, stage-wise beta = 0, 1, 2 at 1.3x demand (150 runs)
demand_x1.5       Round 3: the same at 1.5x demand (150 runs)
replication_x1.5  Round 4: stage-wise beta = 0 and 1 at 1.5x demand on fresh seeds 10-19 (60 runs)
Usage: python run_all.py --group preregistered --workers 2
"""
import argparse
import json
from multiprocessing import Pool

from config import (BASE_SCENARIOS, DEMAND_FACTORS, REPLICATION_SCENARIOS, REPLICATION_SEEDS, RUNS_DIR, SEEDS,
                    scenarios_at)

MAIN_METHODS = ("webster", "actuated", "awpf_beta0", "awpf_beta1")
SENSITIVITY_METHODS = ("awpf_beta2",)
STAGEWISE_METHODS = ("awpf_stage_beta0", "awpf_stage_beta1", "awpf_stage_beta2")
HIGH_DEMAND_METHODS = ("webster", "actuated") + STAGEWISE_METHODS
REPLICATION_GROUP = "replication_x1.5"
# group -> (scenarios, methods, seeds)
GROUPS = {"preregistered": (BASE_SCENARIOS, MAIN_METHODS + SENSITIVITY_METHODS, SEEDS),
          "stagewise": (BASE_SCENARIOS, STAGEWISE_METHODS, SEEDS),
          **{f"demand_x{factor}": (scenarios_at(suffix), HIGH_DEMAND_METHODS, SEEDS)
             for suffix, factor in DEMAND_FACTORS.items()},
          REPLICATION_GROUP: (REPLICATION_SCENARIOS, ("awpf_stage_beta0", "awpf_stage_beta1"), REPLICATION_SEEDS)}


def all_runs(group):
    scenarios, methods, seeds = GROUPS[group]
    return [(s, m, seed) for s in scenarios for m in methods for seed in seeds]


def run_one(task):
    from run_sim import run  # imported in the worker so each process holds its own SUMO instance
    return run(*task)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--group", choices=GROUPS, required=True)
    args = parser.parse_args()
    tasks = all_runs(args.group)
    with Pool(args.workers, maxtasksperchild=10) as pool:
        for i, name in enumerate(pool.imap_unordered(run_one, tasks), 1):
            print(f"[{i}/{len(tasks)}] {name}", flush=True)
    problems = []
    for s, m, seed in tasks:
        summary = json.loads((RUNS_DIR / f"{s}_{m}_seed{seed}" / "summary.json").read_text())
        if summary["collisions"] or summary["teleports"] or summary["measured_unserved"]:
            problems.append(summary["run"])
    print(f"done: {len(tasks)} runs; runs with collisions, teleports or unserved vehicles: {problems or 'none'}")


if __name__ == "__main__":
    main()
