"""Build the intersection with netconvert, check signal conflicts and write the signal files.

Outputs in data/network: intersection.net.xml, signal.json (link index map and phase states),
actuated.add.xml (SUMO gap-actuated program with the same stages and bounds).
"""
import json
import os
import subprocess
import xml.etree.ElementTree as ET

import sumo

from config import (ACTUATED_FILE, ALL_RED_S, APPROACHES, APPROACH_LENGTH_M, EXIT_LENGTH_M, GREEN_MAX_S,
                    GREEN_MIN_S, LANE_L, LANE_T, LANE_TR, NET_DIR, NET_FILE, NODE_POSITION, SIGNAL_FILE,
                    SPEED_LIMIT_MPS, STAGE_LANES, STAGES, TURN_TARGET, YELLOW_S, approach_edge, exit_edge)

NETCONVERT = os.path.join(sumo.SUMO_HOME, "bin", "netconvert")


def write_plain_files():
    nodes = ['<nodes>', '  <node id="C" x="0" y="0" type="traffic_light"/>']
    for a in APPROACHES:
        dx, dy = NODE_POSITION[a]
        nodes.append(f'  <node id="{a}a" x="{dx * APPROACH_LENGTH_M}" y="{dy * APPROACH_LENGTH_M}" type="priority"/>')
        nodes.append(f'  <node id="{a}x" x="{dx * EXIT_LENGTH_M}" y="{dy * EXIT_LENGTH_M}" type="priority"/>')
    nodes.append('</nodes>')

    edges = ['<edges>']
    for a in APPROACHES:
        edges.append(f'  <edge id="{approach_edge(a)}" from="{a}a" to="C" numLanes="3" speed="{SPEED_LIMIT_MPS}"/>')
        edges.append(f'  <edge id="{exit_edge(a)}" from="C" to="{a}x" numLanes="3" speed="{SPEED_LIMIT_MPS}"/>')
    edges.append('</edges>')

    # L lane turns left only, T lane goes straight only, TR lane goes straight or right.
    connections = ['<connections>']
    for a in APPROACHES:
        targets = TURN_TARGET[a]
        connections += [
            f'  <connection from="{approach_edge(a)}" to="{exit_edge(targets["L"])}" fromLane="{LANE_L}" toLane="2"/>',
            f'  <connection from="{approach_edge(a)}" to="{exit_edge(targets["T"])}" fromLane="{LANE_T}" toLane="1"/>',
            f'  <connection from="{approach_edge(a)}" to="{exit_edge(targets["T"])}" fromLane="{LANE_TR}" toLane="0"/>',
            f'  <connection from="{approach_edge(a)}" to="{exit_edge(targets["R"])}" fromLane="{LANE_TR}" toLane="0"/>',
        ]
    connections.append('</connections>')

    for name, lines in (("nodes.nod.xml", nodes), ("edges.edg.xml", edges), ("connections.con.xml", connections)):
        (NET_DIR / name).write_text("\n".join(lines) + "\n")


def run_netconvert():
    # Relative file names keep local absolute paths out of the header of the generated network.
    subprocess.run([NETCONVERT, "-n", "nodes.nod.xml", "-e", "edges.edg.xml", "-x", "connections.con.xml",
                    "-o", NET_FILE.name, "--no-turnarounds", "true", "--tls.default-type", "static"],
                   cwd=NET_DIR, check=True)


def read_signal_links():
    """Return {link index: (approach, lane index)} and the junction's foe matrix."""
    root = ET.parse(NET_FILE).getroot()
    links = {}
    for conn in root.iter("connection"):
        if conn.get("tl") == "C":
            approach = conn.get("from").split("_")[0]
            links[int(conn.get("linkIndex"))] = (approach, int(conn.get("fromLane")))
    junction = next(j for j in root.iter("junction") if j.get("id") == "C")
    foes = {}
    for req in junction.iter("request"):
        bits = req.get("foes")[::-1]  # bit j (from the right) marks link j as a foe
        foes[int(req.get("index"))] = {j for j, b in enumerate(bits) if b == "1"}
    return links, foes


def phase_states(links):
    count = len(links)
    states = {}
    for stage in STAGES:
        served = set(STAGE_LANES[stage])
        green = "".join("G" if links[i] in served else "r" for i in range(count))
        states[stage] = {"green": green, "yellow": green.replace("G", "y")}
    states["all_red"] = "r" * count
    return states


def check_no_conflicts(links, foes):
    """Every pair of links that is green in the same stage must not be foes."""
    for stage in STAGES:
        served = [i for i, lane in links.items() if lane in STAGE_LANES[stage]]
        for i in served:
            clash = foes[i] & set(served)
            if clash:
                raise RuntimeError(f"{stage}: link {i} conflicts with {sorted(clash)}")
    every_lane_served = {lane for lanes in STAGE_LANES.values() for lane in lanes}
    assert set(links.values()) == every_lane_served, "a lane with a signal link is not in any stage"


def write_actuated_program(states):
    lines = ['<additional>', '  <tlLogic id="C" type="actuated" programID="actuated" offset="0">']
    for stage in STAGES:
        lines.append(f'    <phase duration="{GREEN_MIN_S[stage]}" minDur="{GREEN_MIN_S[stage]}" '
                     f'maxDur="{GREEN_MAX_S[stage]}" state="{states[stage]["green"]}"/>')
        lines.append(f'    <phase duration="{YELLOW_S}" state="{states[stage]["yellow"]}"/>')
        lines.append(f'    <phase duration="{ALL_RED_S}" state="{states["all_red"]}"/>')
    lines += ['  </tlLogic>', '</additional>']
    ACTUATED_FILE.write_text("\n".join(lines) + "\n")


def main():
    NET_DIR.mkdir(exist_ok=True)
    write_plain_files()
    run_netconvert()
    links, foes = read_signal_links()
    check_no_conflicts(links, foes)
    states = phase_states(links)
    SIGNAL_FILE.write_text(json.dumps({"links": {i: list(v) for i, v in sorted(links.items())},
                                       "states": states}, indent=2))
    write_actuated_program(states)
    print(f"{len(links)} signal links, no conflicting greens; wrote {NET_FILE.name}, {SIGNAL_FILE.name}, "
          f"{ACTUATED_FILE.name}")


if __name__ == "__main__":
    main()
