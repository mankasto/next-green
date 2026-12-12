"""Collect the raw output of every SUMO run (results/runs/) into the CSV logs in logs/.

The notebook reads only these logs, so every table and figure can be rebuilt without running SUMO.

vehicles_<group>.csv  one row per vehicle that entered in the measured hour; every controller of the group sees the
                      same vehicles, so each controller adds two columns: <method>_stopped_s, <method>_depart_delay_s
signal.csv            every change of the signal state in every run
cycles.csv            the green given to each stage in every cycle (all controllers except actuated)
runs.csv              one row per run: cycle length, safety checks and the maximum queue of each lane
"""
import json

import pandas as pd

from config import LOG_DIR, MEASURE_END_S, MEASURE_START_S, RUNS_DIR
from demand import manifest_file
from run_all import GROUPS, all_runs
from run_sim import run_label

RUN_KEYS = ["scenario", "method", "seed"]
VEHICLE_KEYS = ["scenario", "seed", "vehicle_id", "approach", "movement", "lane", "depart_s"]
WAIT_COLUMNS = ["stopped_s", "depart_delay_s"]  # the per-controller values
VEHICLE_COLUMNS = RUN_KEYS + VEHICLE_KEYS[2:] + WAIT_COLUMNS[::-1]


def run_dir(scenario, method, seed, cycle_s=None):
    return RUNS_DIR / run_label(scenario, method, seed, cycle_s)


def measured_vehicles(scenario, method, seed, cycle_s=None):
    """Logged waits of the vehicles that entered in the measured hour, joined with their demand record."""
    demand = pd.read_csv(manifest_file(scenario, seed))  # vehicle_id, approach, movement, lane, depart_s
    logged = pd.read_csv(run_dir(scenario, method, seed, cycle_s) / "vehicles.csv",
                         usecols=["vehicle_id", "depart_delay_s", "stopped_s"])
    vehicles = logged.merge(demand, on="vehicle_id")
    in_hour = (vehicles.depart_s >= MEASURE_START_S) & (vehicles.depart_s < MEASURE_END_S)
    return vehicles[in_hour].assign(scenario=scenario, method=method, seed=seed)[VEHICLE_COLUMNS]


def wide_vehicle_table(vehicles, methods):
    """One row per vehicle, with each controller's waits side by side (the controllers see the same vehicles)."""
    table = vehicles.pivot(index=VEHICLE_KEYS, columns="method", values=WAIT_COLUMNS)
    assert not table.isna().any().any(), "a vehicle is missing from some run"
    table.columns = [f"{method}_{value}" for value, method in table.columns]
    order = [f"{method}_{value}" for value in WAIT_COLUMNS for method in methods]
    return table[order].reset_index().sort_values(["scenario", "seed", "depart_s", "vehicle_id"])


def run_record(group, scenario, method, seed, cycle_s=None):
    summary = json.loads((run_dir(scenario, method, seed, cycle_s) / "summary.json").read_text())
    record = dict(group=group, scenario=scenario, method=method, seed=seed, cycle_s=summary["cycle_s"],
                  end_s=summary["end_s"], measured_vehicles=summary["measured_vehicles"],
                  unserved=summary["measured_unserved"], collisions=summary["collisions"],
                  teleports=summary["teleports"])
    record.update({f"max_queue_{lane}": queue for lane, queue in summary["max_queue"].items()})
    return record


def export_group(group):
    """Write vehicles_<group>.csv; return this group's run records, signal changes and cycle greens."""
    runs, signals, cycles, vehicles = [], [], [], []
    for scenario, method, seed, cycle_s in all_runs(group):
        folder = run_dir(scenario, method, seed, cycle_s)
        keys = dict(group=group, scenario=scenario, method=method, seed=seed)
        runs.append(run_record(group, scenario, method, seed, cycle_s))
        signals.append(pd.read_csv(folder / "signal.csv").assign(**keys))
        if (folder / "cycles.csv").exists():  # actuated control has no cycle plan
            cycles.append(pd.read_csv(folder / "cycles.csv").assign(**keys))
        vehicles.append(measured_vehicles(scenario, method, seed, cycle_s))
    table = wide_vehicle_table(pd.concat(vehicles), methods=GROUPS[group][1])
    table.to_csv(LOG_DIR / f"vehicles_{group}.csv", index=False)
    print(f"{group}: {len(runs)} runs, {len(table)} vehicles")
    return runs, signals, cycles


def main():
    LOG_DIR.mkdir(exist_ok=True)
    runs, signals, cycles = [], [], []
    for group in GROUPS:
        group_runs, group_signals, group_cycles = export_group(group)
        runs += group_runs
        signals += group_signals
        cycles += group_cycles
    keys = ["group", *RUN_KEYS]
    pd.DataFrame(runs).to_csv(LOG_DIR / "runs.csv", index=False)
    signal = pd.concat(signals)
    signal[keys + ["start_s", "label"]].to_csv(LOG_DIR / "signal.csv", index=False)
    cycle = pd.concat(cycles)
    cycle[keys + [c for c in cycle.columns if c not in keys]].to_csv(LOG_DIR / "cycles.csv", index=False)
    print(f"logs written to {LOG_DIR}: {len(runs)} runs")


if __name__ == "__main__":
    main()
