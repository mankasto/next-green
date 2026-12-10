"""The three pre-registered metrics, computed from per-vehicle waits of the measured vehicles."""
import numpy as np

from config import S3_REVERSAL_S

P95 = 95


def movement_groups(vehicles, scenario):
    """12 groups (approach x L/T/R); S3 is split into the arrival windows before and after the reversal."""
    keys = vehicles["approach"] + "_" + vehicles["movement"]
    if scenario.startswith("S3"):
        keys = keys + np.where(vehicles["depart_s"] < S3_REVERSAL_S, "_first", "_second")
    return keys


def worst_movement_p95(vehicles, scenario, wait_column="stopped_s"):
    """Return (worst p95 wait, name of the worst group, p95 of every group)."""
    p95_by_group = vehicles.groupby(movement_groups(vehicles, scenario))[wait_column].quantile(P95 / 100)
    return float(p95_by_group.max()), str(p95_by_group.idxmax()), p95_by_group


def mean_wait(vehicles, wait_column="stopped_s"):
    return float(vehicles[wait_column].mean())
