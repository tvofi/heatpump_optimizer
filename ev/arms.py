#!/usr/bin/env python3
"""Arms for the plan review of revision 18: the layered combi store placed, stale edges put back.

    python3 -I arms.py <plan dir inside a checkout of main> <live roster commit> <start UTC>
Run from that checkout's root. Everything not named in an arm is nodefer_replay.py, unchanged.
"""
import copy, importlib.util, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here = Path(sys.argv[1]).resolve()
sp = importlib.util.spec_from_file_location("nd", here / "nodefer_replay.py")
nd = importlib.util.module_from_spec(sp); sp.loader.exec_module(nd)
sr, P = nd.sr, nd.P
LAY = "R12-OWNER-COMBI-LAYERED"
live = json.loads(subprocess.check_output(["git", "show", f"{sys.argv[2]}:{sr.ROSTER}"]))
start = sys.argv[3]
rows = {g["group"]: g for g in json.loads((here / "r11/wave-r12-groups.json").read_text())["groups"]}
src = next((copy.deepcopy(g) for g in live["groups"] if g["group"] == LAY), None) or \
    {**copy.deepcopy(rows[nd.COMBI]), "group": LAY, "size": "XL"}
src["resume"] = {**src["resume"], "stage": "not-started"}
rows[LAY] = src
live["groups"] = [g for g in live["groups"] if g["group"] != LAY]
base_table, D2 = nd.table, sr.D2
P89 = [P[8], P[18], P[9]]
FULL = set(nd.LEVERS)


def build(mode, extra=None, d2_late=0, design=10.0, put=None):
    """mode: None = as revision 18; else (first waits, land waits, engine waits for its handoff too)."""
    def table(on):
        t = base_table(on)
        if mode:
            first, land, eng = mode
            t[LAY] = (list(first), list(land))
            if eng:
                f, l = t[nd.ENG]
                t[nd.ENG] = (f + [LAY + "~"], l + [LAY])
        for k, (f, l) in (extra or {}).items():
            t[k] = (t[k][0] + f, t[k][1] + l)
        for k, (f, l) in (put or {}).items():
            t[k] = (f, l)
        return t
    nd.table = table
    nd.DESIGN[LAY] = design
    r = nd.arm(live, rows, FULL, {nd.COMBI} if mode else set(), d2_late)
    if mode:  # the engine's design reads the layered note
        for g in r["groups"]:
            if g["group"] == nd.ENG + "-DESIGN":
                g["after"] = [LAY + "-DESIGN"]
    nd.table = base_table
    return r


stale = {P[12]: ([], sr.D1), P[16]: ([], sr.D1), nd.ENG: ([], [P[8], P[9], P[18], P[10], nd.M6])}
arms = {
    "revision 18 as handed off": build(None),
    "layered: build on D2's head, engine free of it": build(([], D2, False)),
    "layered: build on D2's head, engine behind it": build(([], D2, True)),
    "layered: build at D2's merge, engine behind it": build((D2, D2, True)),
    "layered: build at D2's merge, engine free of it": build((D2, D2, False)),
    "layered: build on the handoffs of P08 and P09, engine behind it": build(([x + "~" for x in P89], D2 + P89, True)),
    "layered: at D2's merge, before P08 and P09, engine behind it":
        build((D2, D2, True), {P[8]: ([LAY + "~"], [LAY])}),
    "layered on D2's head, engine behind it and behind P08, P09, P10, M6": build(([], D2, True), stale),
    "layered at D2's merge, engine behind it, D2 a day late": build((D2, D2, True), d2_late=24),
    "layered at D2's merge, engine behind it, D2 two days late": build((D2, D2, True), d2_late=48),
    "layered at D2's merge, engine behind it, its design takes 24 h": build((D2, D2, True), design=24.0),
}
REC = ([P[8] + "~"] + D2, D2 + [P[8]], True)
arms["layered as asked: from D2's merge and P08's handoff, behind both, engine behind it"] = build(REC)
arms["as asked, D2 a day late"] = build(REC, d2_late=24)
arms["as asked, D2 two days late"] = build(REC, d2_late=48)
F = nd.F
arms["as asked; pump control 2 free of P04"] = build(REC, put={nd.FB2: ([], F)})
arms["as asked; P04 free of P03"] = build(REC, put={P[4]: ([], F)})
arms["as asked; emitter part 3 starts after pump control 2's handoff"] = build(REC, {nd.EM3: ([nd.FB2 + "~"], [])})
three = "layered at D2's merge, engine behind it, every join three rounds"
arms[three] = arms["layered: build at D2's merge, engine behind it"]
nd.DESIGN[LAY] = 10.0
nd.DESIGN["_"] = 24.0  # so that the 24 h design has a price
dur = {(s, j): nd.durations(s, j) for s in (1, 2) for j in (1, 3)}
jobs = [(n, c, s) for n in arms for c, s in ((3, 1), (2, 1), (3, 2))]
with ThreadPoolExecutor(4) as ex:
    res = dict(zip(jobs, ex.map(lambda j: sr.closure(arms[j[0]], dur[j[2], 3 if j[0] == three else 1], start, j[1], nd.SLOTS), jobs)))
print(f"live roster {sys.argv[2][:10]}, start {start}\narm | cap 3 | cap 2 | half speed, cap 3")
for n in arms:
    print(n, res[n, 3, 1][0], res[n, 2, 1][0], res[n, 3, 2][0], sep=" | ")
for n in list(arms)[:1] + ["layered as asked: from D2's merge and P08's handoff, behind both, engine behind it"] + ["layered: build at D2's merge, engine behind it", "layered: build on D2's head, engine behind it"]:
    g = res[n, 3, 1][1]
    print(f"\n{n}: critical path, cap 3\n  " + "\n  ".join(nd.chain(arms[n], g)))
    for k in (LAY + "-DESIGN", LAY + "~", LAY, nd.COMBI, nd.ENG + "-DESIGN", nd.ENG + "~", nd.ENG, *P89, P[10], nd.M6, *D2, P[12], P[16], sr.FLOW, sr.M4, P[14]):
        if k in g and g[k].get("finish"):
            print(f"  {k}: {g[k]['start']} to {g[k]['finish']}")
