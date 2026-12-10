# Live demo: SUMO in the browser

Two signal controllers run side by side on exactly the same arriving cars. Each panel is a live SUMO
simulation driven by the project's own controller code (`src/run_sim.py`), computed while you watch.
Nothing is loaded from earlier runs.

On the page you can change:

| Setting | Choices |
|---|---|
| Demand pattern | S1 balanced, S2 unbalanced, S3 reverses at minute 30 |
| Demand × | any factor from 0.1 to 3 (multiplies every arrival rate) |
| Traffic sample | seeds 0 to 19 |
| Start at minute | the simulation runs unseen up to this minute, then plays |
| Controller, per panel | Webster (fixed), Actuated (SUMO), Per-cycle AW-PF, Stage-wise AW-PF |
| β, per panel | any value from 0 to 10, e.g. 5 |
| Speed | 1×, 5×, 10×, 20×, 30× real time |

A changed setting restarts both panels from the start minute; the status line shows how far the unseen part has
got (about 5 to 8 s to reach minute 28 at ×1.5, about 30 s at ×2.5, where queues are long). A further change
during that time replaces the start in progress. Speed and pause act at once. The run stops when every car of
the measured hour has left, as in `run_sim.py`.

Under each panel: the longest current wait, and the worst-movement p95 and mean stopped wait of the measured
hour so far, computed with the project's `metrics.py`.

Demand ×1.0, ×1.3 and ×1.5 use the project's own demand files where they exist. Any other factor, and any
seed without a file, is generated when it is chosen, by the project's `demand.py` code into a temporary
folder, with each rate scaled as `config.py` scales its own levels. Above about ×1.98 the demand exceeds the
junction's capacity (Webster's flow ratio Y reaches 1): the project's code has no fixed plan there, so the demo
keeps the longest allowed cycle, 120 s, and says so on the page.

## Run

Keep this folder inside the project folder, as shipped; the server finds the project code there. With the
project's environment from the main README, start it from this folder with `../.venv/bin/python server.py`.
Or make a separate environment, in a terminal:

```bash
cd <this folder>
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python server.py
```

The first start after installing takes 1 to 2 minutes: macOS checks the newly installed SUMO and pandas files
once (about 80 s on our Mac), and the page says so. Later starts take about 5 s, so start the server once before
the talk. If only the zip is found, the first start unpacks it into this folder. Open
http://localhost:8000 (use `--port` for another port) and stop with Ctrl+C (Ctrl+Z only pauses it and keeps
the port busy; `fg` then Ctrl+C ends a paused one). Another copy of the project can be
given as `server.py <folder>`. Demand files made earlier with `src/demand.py` are used if present; without them
the demo generates the same cars itself.

## Check

With the same scenario, controller, β and seed, a panel gives every measured car exactly the stopped time
of `run_sim.py` (checked for stage-wise β = 1 and actuated control on S3 ×1.5, seed 11: 5502 of 5502 cars).
