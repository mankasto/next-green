"""Shared settings for the Project 4 experiment: one isolated four-leg signalized intersection."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NET_DIR = ROOT / "data" / "network"
DEMAND_DIR = ROOT / "data" / "demand"
RESULTS_DIR = ROOT / "results"  # tables, figures and report written by the notebook
RUNS_DIR = RESULTS_DIR / "runs"  # raw output folder of every SUMO run (regenerated, not shipped)
LOG_DIR = ROOT / "logs"  # raw CSV logs collected from RUNS_DIR; the notebook reads only these
NET_FILE = NET_DIR / "intersection.net.xml"
SIGNAL_FILE = NET_DIR / "signal.json"
ACTUATED_FILE = NET_DIR / "actuated.add.xml"
SERVICE_RATE_FILE = NET_DIR / "service_rates.json"

# Geometry (right-hand traffic). Lane index 0 is the rightmost lane of an edge.
APPROACHES = ("N", "E", "S", "W")
# Queues stay inside the network except at 1.5x demand: under Webster in S3HH,
# and briefly under actuated control in S2HH (one seed).
APPROACH_LENGTH_M = 1000.0
EXIT_LENGTH_M = 200.0
SPEED_LIMIT_MPS = 13.89  # 50 km/h
LANE_TR, LANE_T, LANE_L = 0, 1, 2
LANE_NAMES = {LANE_TR: "TR", LANE_T: "T", LANE_L: "L"}
NODE_POSITION = {"N": (0.0, 1.0), "E": (1.0, 0.0), "S": (0.0, -1.0), "W": (-1.0, 0.0)}

# Exit approach reached by each movement, e.g. a vehicle from N turning left leaves towards E.
TURN_TARGET = {
    "N": {"L": "E", "T": "S", "R": "W"},
    "E": {"L": "S", "T": "W", "R": "N"},
    "S": {"L": "W", "T": "N", "R": "E"},
    "W": {"L": "N", "T": "E", "R": "S"},
}

# Signal: four stages in a fixed order, each followed by yellow and all-red.
STAGES = ("P1", "P2", "P3", "P4")
STAGE_LANES = {
    "P1": [("N", LANE_L), ("S", LANE_L)],
    "P2": [("N", LANE_T), ("N", LANE_TR), ("S", LANE_T), ("S", LANE_TR)],
    "P3": [("E", LANE_L), ("W", LANE_L)],
    "P4": [("E", LANE_T), ("E", LANE_TR), ("W", LANE_T), ("W", LANE_TR)],
}
GREEN_MIN_S = {"P1": 8.0, "P2": 12.0, "P3": 8.0, "P4": 12.0}
GREEN_MAX_S = {"P1": 40.0, "P2": 60.0, "P3": 40.0, "P4": 60.0}
YELLOW_S = 3.0
ALL_RED_S = 2.0
LOST_TIME_PER_CYCLE_S = len(STAGES) * (YELLOW_S + ALL_RED_S)  # 20 s
CYCLE_MIN_S, CYCLE_MAX_S = 80.0, 120.0
GREEN_GRID_S = 0.5

# Simulation
STEP_S = 0.5
STOPPED_SPEED_MPS = 0.1  # a vehicle slower than this counts as stopped
WARMUP_S = 600.0
MEASURE_S = 3600.0
MEASURE_START_S = WARMUP_S
MEASURE_END_S = WARMUP_S + MEASURE_S
COOLDOWN_DEMAND_S = 1800.0  # arrivals continue after the window so the last measured vehicles see normal traffic
HARD_STOP_S = MEASURE_END_S + 3600.0
S3_REVERSAL_S = MEASURE_START_S + 1800.0

# Demand: vehicles per hour per approach, as (start time, rates) segments.
TURN_SHARES = {"L": 0.20, "T": 0.70, "R": 0.10}
THROUGH_ON_TR_SHARE = 3.0 / 7.0  # puts 40 % of approach flow on both the T and the TR lane
_LOW, _HIGH = 600, 1200
SCENARIOS = {
    "S1": [(0.0, {"N": 900, "S": 900, "E": 900, "W": 900})],
    "S2": [(0.0, {"N": _LOW, "S": _LOW, "E": _HIGH, "W": _HIGH})],
    "S3": [(0.0, {"N": _LOW, "S": _LOW, "E": _HIGH, "W": _HIGH}),
           (S3_REVERSAL_S, {"N": _HIGH, "S": _HIGH, "E": _LOW, "W": _LOW})],
}
BASE_SCENARIOS = tuple(SCENARIOS)
# The same three patterns at higher demand, so that queues no longer always clear in one green.
# Name suffix -> multiplier of every arrival rate. New sets are appended after the existing ones, so earlier
# demand files (seeded by scenario index) stay unchanged.
DEMAND_FACTORS = {"H": 1.3, "HH": 1.5}
for _suffix, _factor in DEMAND_FACTORS.items():
    SCENARIOS.update({f"{name}{_suffix}": [(start, {a: round(rate * _factor) for a, rate in rates.items()})
                                           for start, rates in SCENARIOS[name]]
                      for name in BASE_SCENARIOS})


def scenarios_at(suffix):
    """The three base patterns at the demand level named by suffix."""
    return tuple(f"{name}{suffix}" for name in BASE_SCENARIOS)


SEEDS = tuple(range(10))
# Replication of the 1.5x result on seeds 10-19.
REPLICATION_SEEDS = tuple(range(10, 20))
REPLICATION_SCENARIOS = scenarios_at("HH")
# Cycle-length control: x1.0 and x1.3 demand run with the 120 s cycle that x1.5 demand gets from the Webster rule.
CONTROL_CYCLE_S = CYCLE_MAX_S
CALIBRATION_SEED = 100  # seeds 0-19 are reserved for the experiment

# Waiting-aware allocation (AW-PF)
WAIT_REF_S = 60.0
ARRIVAL_WINDOW_S = 120.0
BETAS = (0, 1, 2)

# Analysis
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 2026
P95_RATIO_TARGET = 0.90
MEAN_RATIO_TARGET = 1.10

# Deterministic driver (Krauss with no random dawdling, no lane changes after insertion).
VEHICLE_TYPE = dict(
    id="car", length="5", minGap="2.5", accel="2.6", decel="4.5", sigma="0", tau="1.0",
    speedFactor="1", speedDev="0", lcStrategic="-1", lcCooperative="0", lcSpeedGain="0", lcKeepRight="0",
)


def approach_edge(approach):
    return f"{approach}_in"


def exit_edge(approach):
    return f"{approach}_out"


def lane_id(approach, lane_index):
    return f"{approach}_in_{lane_index}"
