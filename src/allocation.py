"""Green allocation rules shared by Webster and AW-PF: one proportional split with bounds."""
import math

from config import (CYCLE_MAX_S, CYCLE_MIN_S, GREEN_GRID_S, GREEN_MAX_S, GREEN_MIN_S, LOST_TIME_PER_CYCLE_S,
                    STAGES, WAIT_REF_S)

BISECTION_STEPS = 200


def proportional_split(weights, budget, lower, upper, grid=GREEN_GRID_S):
    """Solve max sum_p w_p log g_p s.t. sum g_p = budget, lower <= g <= upper.

    The solution is g_p = clip(w_p / nu, lower_p, upper_p); nu is found by bisection on a log scale.
    Greens are then put on the grid without changing their sum (largest remainder first).
    """
    stages = list(weights)
    if sum(lower[s] for s in stages) > budget + 1e-9 or sum(upper[s] for s in stages) < budget - 1e-9:
        raise ValueError("green budget outside the bounds")
    if all(weights[s] <= 0 for s in stages):
        weights = {s: 1.0 for s in stages}

    def greens(nu):
        return {s: min(max(weights[s] / nu, lower[s]), upper[s]) for s in stages}

    lo, hi = 1e-9, 1e9  # total green falls as nu grows
    for _ in range(BISECTION_STEPS):
        mid = math.sqrt(lo * hi)
        if sum(greens(mid).values()) > budget:
            lo = mid
        else:
            hi = mid
    exact = greens(math.sqrt(lo * hi))
    return round_to_grid(exact, budget, upper, grid)


def round_to_grid(exact, budget, upper, grid):
    rounded = {s: math.floor(exact[s] / grid + 1e-9) * grid for s in exact}
    missing_steps = round((budget - sum(rounded.values())) / grid)
    by_remainder = sorted(exact, key=lambda s: exact[s] - rounded[s], reverse=True)
    for s in by_remainder:
        if missing_steps <= 0:
            break
        if rounded[s] + grid <= upper[s] + 1e-9:
            rounded[s] += grid
            missing_steps -= 1
    return rounded


def green_budget(cycle_s):
    return cycle_s - LOST_TIME_PER_CYCLE_S


def split_greens(stage_weights, cycle_s):
    return proportional_split(stage_weights, green_budget(cycle_s), GREEN_MIN_S, GREEN_MAX_S)


def webster_plan(stage_flow_ratios):
    """Constrained Webster: C = (1.5 L + 5) / (1 - Y) clipped to the cycle bounds, greens split by y_p."""
    total_ratio = sum(stage_flow_ratios.values())
    if total_ratio >= 1.0:
        raise ValueError(f"Webster infeasible: Y = {total_ratio:.3f}")
    cycle = (1.5 * LOST_TIME_PER_CYCLE_S + 5.0) / (1.0 - total_ratio)
    cycle = float(round(min(max(cycle, CYCLE_MIN_S), CYCLE_MAX_S)))
    return cycle, split_greens(stage_flow_ratios, cycle)


def lane_workload_s(queue, arrival_rate, summed_stop_s, service_rate, cycle_s, beta):
    """b_l = (q_l + lambda_l C + beta A_l / w_ref) / mu_l, in seconds of green."""
    return (queue + arrival_rate * cycle_s + beta * summed_stop_s / WAIT_REF_S) / service_rate


def stage_weights(lane_workloads, stage_lanes):
    """B_p = the largest workload among the lanes the stage serves."""
    return {p: max(lane_workloads[lane] for lane in stage_lanes[p]) for p in STAGES}
