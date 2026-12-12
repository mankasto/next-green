# Project 4: Who Gets the Next Green? (code and data)

KAIST MO.50000 Introduction to Mobility Systems, fall 2026, Team 5 (Linkun Liu, Kailang Ma, Benwang Chen).
Repository: https://github.com/mankasto/next-green (MIT license).

Waiting-aware green allocation (AW-PF) at one isolated signalized intersection, simulated in SUMO 1.29 and
controlled from Python (libsumo, the in-process TraCI API). The notebook `project4.ipynb` rebuilds every table
and figure of the report from the raw CSV logs in `logs/`; the code in `src/` regenerates those logs from scratch.

## Contents

```
MO50000_T5_Code/
├── project4.ipynb      notebook: every report figure and table, from the raw logs (under a minute)
├── README.md
├── LICENSE             MIT license
├── requirements.txt    pinned package versions
├── logs/               raw CSV logs: all 720 SUMO runs and the Python point-queue model
├── results/
│   ├── figures/        the 17 figures written by the notebook (PNG)
│   ├── tables/         parameters.csv, hypothesis_test.csv, theory_vs_sumo.csv, run_metrics.csv,
│   │                   summary.csv, ratios.csv, replication_ratios.csv, cycle_control_ratios.csv
│   └── report.md       every verdict and table as text
├── src/                simulation code: network, demand, calibration, controllers, runs, log export
├── data/network/       SUMO network, signal programs and measured service rates
└── demo/               live browser demo shown in the talk (optional, see demo/README.md)
```

## Requirements

Python 3.12 or newer; tested with Python 3.14.7 and 3.12.13 on macOS (Apple silicon). Packages, pinned in
`requirements.txt`:

| Package | Version | Used for |
|---|---|---|
| eclipse-sumo, libsumo, sumolib, traci | 1.29.0 | traffic simulation (needed only to rerun the simulations) |
| numpy | 2.5.5 | arrays, bootstrap |
| pandas | 3.1.2 | logs and tables |
| matplotlib | 3.11.2 | figures |
| notebook, ipykernel | 7.6.6, 7.4.0 | Jupyter |

## How to run (5 steps)

1. Unzip `MO50000_T5_Code.zip` (or clone the repository) and open a terminal in that folder.
2. Create an environment: `python3 -m venv .venv`
3. Install the packages: `.venv/bin/python -m pip install -r requirements.txt`
   (Windows: `.venv\Scripts\python -m pip install -r requirements.txt`)
4. Open the notebook: `.venv/bin/jupyter notebook project4.ipynb` (Windows: `.venv\Scripts\jupyter notebook project4.ipynb`)
5. In Jupyter choose Kernel → Restart Kernel and Run All Cells. It finishes in under a minute and rewrites `results/`.

To regenerate the raw logs with SUMO as well, set `RERUN_SIMULATIONS = True` in Section 0 before step 5
(about 35 minutes with 2 parallel runs), or run `.venv/bin/python src/make_logs.py --workers 2` in the terminal.

## Report figure → notebook cell

Every report figure and table is made by one notebook cell; `In [n]` is the cell label after Restart & Run All.

| Figure (`results/figures/`) | What it shows | Notebook section | Cell |
|---|---|---|---|
| `fig_setup.png` | The intersection, its four stages and the three demand patterns | 1. Experiment setup | In [4] |
| `fig_metrics.png` | Three metrics of the Round 1 controllers in S1-S3 | 7. Round 1: hypothesis test | In [16] |
| `fig_hypothesis_test.png` | The hypothesis test, beta = 1 / beta = 0 with the targets | 7. Round 1: hypothesis test | In [17] |
| `fig_stage_greens_S1.png` | Mean green per stage in S1 | 7. Round 1: hypothesis test | In [18] |
| `fig_stage_greens_S2.png` | Mean green per stage in S2 | 7. Round 1: hypothesis test | In [20] |
| `fig_s3_greens.png` | S3 through/right greens around the demand reversal | 7. Round 1: hypothesis test | In [21] |
| `fig_stagewise_metrics.png` | Stage-wise AW-PF next to Webster, actuated and per-cycle beta = 0 | 8. Round 2: stage-wise AW-PF | In [24] |
| `fig_stagewise_ratio.png` | Stage-wise beta = 1 / beta = 0 against the hypothesis targets | 8. Round 2: stage-wise AW-PF | In [25] |
| `fig_stagewise_greens_S1.png` | S1 green split, per-cycle vs stage-wise AW-PF | 8. Round 2: stage-wise AW-PF | In [26] |
| `fig_stagewise_s3_greens.png` | S3 through/right greens, per-cycle vs stage-wise beta = 1 | 8. Round 2: stage-wise AW-PF | In [27] |
| `fig_beta_tradeoff.png` | Mean wait against worst-movement p95 wait as beta goes 0 -> 1 -> 2 | 9. Sensitivity: the waiting weight beta | In [28] |
| `fig_demand_x1.3_metrics.png` | Three metrics at 1.3x demand | 10. Round 3: higher demand | In [30] |
| `fig_demand_x1.5_metrics.png` | Three metrics at 1.5x demand | 10. Round 3: higher demand | In [31] |
| `fig_demand_ratio.png` | Stage-wise beta = 1 / beta = 0 at demand x1.0, x1.3 and x1.5 | 10. Round 3: higher demand | In [32] |
| `fig_cycle_control.png` | Stage-wise beta = 1 / beta = 0 p95 ratio by demand, Webster cycle vs 120 s cycle | 10. Round 3: higher demand | In [34] |
| `fig_replication_x1.5.png` | S1HH-S3HH ratios on seeds 0-9, seeds 10-19 and all 20 seeds | 11. Round 4: replication on seeds 10-19 | In [36] |
| `fig_s3hh_transition.png` | East-west left turns around the reversal, stage-wise beta = 0 vs beta = 1 | 12. Mechanism after the demand reversal at x1.5 | In [37] |

| Table (`results/tables/`) | What it holds | Notebook section | Cell |
|---|---|---|---|
| `parameters.csv` | Model parameters with value, unit and source | 2. Raw logs and run checks | In [8] |
| `hypothesis_test.csv` | The hypothesis thresholds against the Round 1 results in S2 and S3 | 7. Round 1: hypothesis test | In [15] |
| `theory_vs_sumo.csv` | Beta = 1 / beta = 0 ratios of per-cycle AW-PF: point-queue model and SUMO | 7. Round 1: hypothesis test | In [22] |

## Raw logs (`logs/`)

The notebook reads only these files. Times are in seconds of simulation time; the measured hour is
600-4200 s (after a 10-minute warm-up).

| File | Size (MB) | Rows | One row per | Columns |
|---|---|---|---|---|
| `cycles.csv` | 1.6 | 27,953 | signal cycle (not for actuated control) | group, scenario, method, seed, start_s, P1-P4 (green, s) |
| `point_queue.csv` | <0.1 | 120 | point-queue model run (S1-S3, seeds 0-9) | scenario, method, seed, mean_wait_s, worst_p95_s, worst_group, max_queue, unserved, green_P1_s-green_P4_s (mean green per cycle) |
| `point_queue_replay.csv` | <0.1 | 90 | point-queue run playing the greens of one Round 1 SUMO run | same columns as point_queue.csv |
| `runs.csv` | <0.1 | 720 | SUMO run | group, scenario, method, seed, cycle_s, end_s, measured_vehicles, unserved, collisions, teleports, max_queue_<approach>_<lane> (veh) |
| `signal.csv` | 16.1 | 367,218 | signal state change | group, scenario, method, seed, start_s, label (P1-P4, yellow, all_red) |
| `vehicles_cycle_120.csv` | 10.9 | 248,803 | measured vehicle (same vehicles under every controller) | scenario, seed, vehicle_id, approach, movement, lane, depart_s (scheduled entry), then per controller `<method>_stopped_s` (stopped wait) and `<method>_depart_delay_s` (insertion delay) |
| `vehicles_demand_x1.3.csv` | 10.3 | 140,478 | measured vehicle (same vehicles under every controller) | scenario, seed, vehicle_id, approach, movement, lane, depart_s (scheduled entry), then per controller `<method>_stopped_s` (stopped wait) and `<method>_depart_delay_s` (insertion delay) |
| `vehicles_demand_x1.5.csv` | 12.2 | 161,122 | measured vehicle (same vehicles under every controller) | scenario, seed, vehicle_id, approach, movement, lane, depart_s (scheduled entry), then per controller `<method>_stopped_s` (stopped wait) and `<method>_depart_delay_s` (insertion delay) |
| `vehicles_per_cycle.csv` | 7.8 | 108,325 | measured vehicle (same vehicles under every controller) | scenario, seed, vehicle_id, approach, movement, lane, depart_s (scheduled entry), then per controller `<method>_stopped_s` (stopped wait) and `<method>_depart_delay_s` (insertion delay) |
| `vehicles_replication_x1.5.csv` | 7.6 | 161,732 | measured vehicle (same vehicles under every controller) | scenario, seed, vehicle_id, approach, movement, lane, depart_s (scheduled entry), then per controller `<method>_stopped_s` (stopped wait) and `<method>_depart_delay_s` (insertion delay) |
| `vehicles_stagewise.csv` | 5.7 | 108,325 | measured vehicle (same vehicles under every controller) | scenario, seed, vehicle_id, approach, movement, lane, depart_s (scheduled entry), then per controller `<method>_stopped_s` (stopped wait) and `<method>_depart_delay_s` (insertion delay) |

`lane` is 0 = TR (through and right), 1 = T (through), 2 = L (left). `group` is the run group: `per_cycle`
(Round 1), `stagewise` (Round 2), `demand_x1.3` and `demand_x1.5` (Round 3), `replication_x1.5` (Round 4),
`cycle_120` (cycle-length control: stage-wise AW-PF at x1.0 and x1.3 demand with a 120 s cycle; its run folders
carry `_C120` in the name).

## Code (`src/`)

| File | Content |
|---|---|
| `config.py` | every fixed setting: paths, geometry, stages and green bounds, demand, seeds, targets |
| `allocation.py` | proportional split with bounds (used by Webster and AW-PF), lane workload, stage weight |
| `build_network.py` | network with netconvert, signal conflict check, signal and actuated programs |
| `demand.py` | paired Poisson demand: one route file and one vehicle manifest per scenario and seed |
| `calibrate.py` | saturation-discharge test that measures each lane type's service rate |
| `check_queue.py` | hand calculation, Python point-queue model and its replay of the SUMO greens (`--replay`) |
| `run_sim.py` | one simulation: controllers, per-vehicle stopped-time logger, cycle executor |
| `run_all.py` | the six run groups, run in parallel |
| `metrics.py` | the three metrics |
| `export_logs.py` | collects the per-run outputs into the CSV logs |
| `make_logs.py` | the whole pipeline: network, demand, calibration, point-queue model, 720 runs, logs, replay |

One run on its own: `.venv/bin/python src/run_sim.py S2 awpf_beta1 0` (needs the demand files from
`src/demand.py`).

## Main results

Round 1 tests the hypothesis; Rounds 2 to 4 and the two checks vary update timing, demand, seeds and cycle length. Ratios compare AW-PF
with waiting weight beta = 1 against beta = 0 (below 1.00 means beta = 1 is better); brackets are 95 % paired
bootstrap intervals over seeds. Full tables: `results/report.md`.

- **Round 1, hypothesis test.** With one decision at the start of each cycle, beta = 1 raises the
  worst-movement p95 wait: ratio 1.183 [1.111, 1.275] in S2 and 1.218 [1.127, 1.326] in S3 (target <= 0.90).
  The mean-wait ratio is 1.156 in S2 and 1.129 in S3 (target <= 1.10). The hypothesis is not supported.
- **Round 2, stage-wise AW-PF.** Deciding each green when its stage starts removes the penalty, but beta then
  has almost no effect: p95 ratio 0.998 in S2 and 0.987 in S3.
- **Rounds 3 and 4, higher demand and replication.** At 1.5x demand with a reversal (S3HH), beta = 1 lowers
  the p95 wait: ratio 0.904 on seeds 0-9, 0.891 [0.820, 0.962] on seeds 10-19 (replicated: p95 interval
  below 1.00, mean ratio <= 1.10), and 0.898 [0.859, 0.936] on all 20 seeds, with a mean-wait ratio of 1.024.
- **Theory against simulation.** The point-queue model with its own greens gives p95 ratios 1.045, 1.066
  and 1.029 (S1-S3), against 1.242, 1.183 and 1.218 in SUMO. Replaying SUMO's greens in the same model gives
  1.196, 1.226 and 1.146, so the gap comes from the greens the controller picks, not from the queue model.
- **Cycle-length control.** With the cycle fixed at 120 s at every demand level, the S3 stage-wise p95 ratio
  is 1.012 at x1.0, 0.976 at x1.3 and 0.904 at x1.5: the gain at x1.5 follows demand, not cycle length.

## Other settings

- Approach length 1000 m, exit length 200 m, speed limit 50 km/h, lane width SUMO default.
- Driver: Krauss with `sigma = 0` (deterministic), no lane changes after insertion; vehicles enter on their
  final lane (left on L; right on TR; through on TR with probability 3/7, else T, which loads T and TR equally).
- Demand continues for 1800 s after the measured hour so the last measured vehicles meet normal traffic;
  each run stops once every measured vehicle has left (cap 7800 s). Teleporting is switched off.
- Webster for S3 uses the hourly-average flows of the measured window (a fixed plan cannot follow the reversal).
- Stopped wait is counted by our logger every 0.5 s step; it equals SUMO's `waitingTime` for every vehicle
  (checked on S2, AW-PF beta = 1, seed 0, 4282 trips).
- Ratios are ratios of seed means; intervals come from one shared paired bootstrap over seeds
  (10,000 resamples, seed 2026).
- Fixed seeds: demand 0-9 (Rounds 1-3) and 10-19 (Round 4), calibration 100,
  SUMO `--seed 0`, bootstrap 2026.

## Known issues and failed runs

- **No failed runs.** All 720 SUMO runs finished with no collisions, no teleports and every measured vehicle
  served (`logs/runs.csv`, notebook Section 2). The point-queue model kept vehicle conservation at every step.
- **Reproducibility.** A full rerun of Rounds 1-4 with `src/make_logs.py` reproduced every table value
  (differences below 1e-15, from the order of floating-point sums); single runs repeated with
  the final code give identical output files. Running the notebook in a fresh environment (Python 3.14
  and 3.12) reproduces the shipped tables and figures byte for byte. On a rerun, only the date line in the
  header of `data/network/intersection.net.xml` changes.
- **Rerun cost.** About 35 minutes with 2 parallel runs; it writes about 230 MB of demand files and run folders
  (`data/demand/`, `results/runs/`, not shipped). On macOS the first SUMO start after installing can take one to
  two minutes while the system checks the new files.
- **Memory.** The notebook loads one vehicle log at a time; it peaked at about 0.6 GB of RAM.
- **Fonts.** Figures use Arial; where Arial is missing (many Linux machines) they fall back to DejaVu Sans, so
  text widths can differ slightly from the shipped figures.
- **Windows** was not tested; the commands above give the Windows form of each step.
