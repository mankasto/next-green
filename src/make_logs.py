"""Rebuild every raw log from scratch: network, demand, calibration, Python queue check, all SUMO runs.

Steps (each is also a script of its own):
1. build_network.py         intersection network, signal conflict check, signal and actuated programs
2. demand.py                paired Poisson demand files (data/demand/)
3. calibrate.py             saturation-discharge test -> data/network/service_rates.json
4. check_queue.py           hand calculation and point-queue model -> logs/point_queue.csv
5. run_all.py               the 720 SUMO runs, group by group -> results/runs/
6. export_logs.py           raw CSV logs -> logs/
7. check_queue.py --replay  point-queue model playing the Round 1 SUMO greens -> logs/point_queue_replay.csv

Takes about 35 min with 2 workers (each SUMO run takes 4-6 s).
Usage: python src/make_logs.py --workers 2
"""
import argparse
import subprocess
import sys
import time

from config import ROOT
from run_all import GROUPS


def step(script, *args):
    """Run one pipeline script with this Python; stop the pipeline if it fails."""
    start = time.time()
    print(f"\n== {script} {' '.join(args)}", flush=True)
    subprocess.run([sys.executable, str(ROOT / "src" / script), *args], cwd=ROOT, check=True)
    print(f"== {script} done in {time.time() - start:.0f} s", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=2, help="parallel SUMO runs")
    args = parser.parse_args()
    step("build_network.py")
    step("demand.py")
    step("calibrate.py")
    step("check_queue.py")
    for group in GROUPS:
        step("run_all.py", "--group", group, "--workers", str(args.workers))
    step("export_logs.py")
    step("check_queue.py", "--replay")


if __name__ == "__main__":
    main()
