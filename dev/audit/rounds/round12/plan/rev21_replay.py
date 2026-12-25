#!/usr/bin/env python3
"""Revision 21's replays: revision 20 plus the last corrections, each priced alone and together.

    python3 -I dev/audit/rounds/round12/plan/rev21_replay.py [--live <commit>] [--start <UTC>]

Run from the root of a checkout of main that holds this directory; needs the live roster's commit
fetched. The model, its steps and its prices are nodefer_replay.py's, whose code is not changed.
This file changes the table of starts and merges. Control: at --live df365ea651 the arm with every
change off gives revision 20's three dates to the minute; nodefer_replay.py alone reads the changed
rows and does not.

`CHANGES` are the switches; an arm names those that are off. The rows, files and sizes are read from
r11/wave-r12-groups.json. A design step ends at its approving verdict, as in nodefer_replay.py.
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("nodefer_replay", HERE / "nodefer_replay.py")
nr = importlib.util.module_from_spec(_s)
_s.loader.exec_module(nr)
sr, P = nr.sr, nr.P

LIVE = "56d447324a34222c4f2c6d31945a79a954b79e52"
LEARN, NIGHT, GUIDE = "R12-OWNER-LEARNED-EDITS", "R12-OWNER-NIGHT-MINIMUM", "R12-OWNER-ASSISTANT-GUIDE"
GUIDE2 = GUIDE + "-PARTS-2-3"  # a step of the same row: part 1 is built alone and first
SCORE, ADVICE = "R12-OWNER-ARCHSCORE-RECALIBRATION", nr.PART0 + "-TEXT"
CHANGES = {"learned": "learned settings as a row", "part0": "the design's part 0, after its approval",
           "rest": "the rest of the layered store takes a coordinator slot", "flow": "setup flow behind part 0",
           "picture": "the picture in P17", "cpu": "the CPU row starts at P08's handoff", "score": "#4921 as a row",
           "night": "the night minimum", "guide": "the assistant guide"}
CO, OLD_P0 = "coordinator.py", ["pump_arbiter.py"]
C = "custom_components/heatpump_optimizer/"
TABLE, DESIGN = nr.table, dict(nr.DESIGN)


def arm(live: dict, rows: dict, off: set[str] = frozenset(), slot: set[str] = frozenset(),
        d2: bool = False, guide_parts: int = 2, sizes: dict = {}, running: tuple = ()) -> dict:
    """`off`: changes left out; `slot`: rows that take a coordinator slot against their row; `d2`: part 0 behind D2;
    `running`: rows whose design seat already runs, so that its design step waits for no slot."""
    on = set(CHANGES) - set(off)
    live, rows = copy.deepcopy(live), copy.deepcopy(rows)
    live["groups"] = [g for g in live["groups"] if g["group"] not in (NIGHT, GUIDE)]  # the plan's rows replace them
    for g in live["groups"]:
        g["after"] = [x for x in g["after"] if x not in (NIGHT, GUIDE)]
    model = next(g for g in live["groups"] if g["group"] == nr.CLOSE)
    if "score" in on:  # built and reviewed: what is left is its last round
        live["groups"].append({**copy.deepcopy(rows[SCORE]), "carry": []})
    if "part0" in on:  # the advice text of the next release, being written on main
        live["groups"].append({**copy.deepcopy(model), "group": ADVICE, "size": "S", "after": [], "carry": [], "files": [],
                               "hot_files": [], "resume": {**model["resume"], "stage": "in-progress", "note": ""}})
    else:
        rows[nr.PART0] |= {"hot_files": OLD_P0, "files": [C + x for x in OLD_P0]}
    if "rest" not in on:
        rows[nr.LAY] |= {k: [x for x in rows[nr.LAY][k] if not x.endswith(CO)] for k in ("files", "hot_files")}
    for x in slot:
        rows[x] |= {"files": rows[x]["files"] + [C + CO], "hot_files": rows[x]["hot_files"] + [CO]}
    for x, z in sizes.items():
        rows[x]["size"] = z
    rows[GUIDE2] = {**copy.deepcopy(rows[GUIDE]), "group": GUIDE2}
    nr.DESIGN = dict(DESIGN)
    add = {}
    if "learned" in on:
        add[LEARN] = ([nr.EM1 + "~", nr.M8 + "~"], [nr.EM1, nr.M8])
    if "night" in on:
        add[NIGHT] = ([], sr.D2)
    if "guide" in on:  # it starts on the built head of M4, which holds the setup flow
        add[GUIDE] = ([], [sr.FLOW, sr.M4])
        nr.DESIGN[GUIDE] = 10.0
        if guide_parts == 2:
            add[GUIDE2] = ([GUIDE + "~"], [GUIDE])
    if "cpu" in on:
        add[nr.CPU] = ([P[8] + "~"], sr.D2 + [P[8]])
    if "picture" in on:
        add[P[17]] = ([P[16] + "~", nr.PART0 + "~"], [P[16], nr.PART0])
    if "part0" in on:
        nr.DESIGN.pop(nr.PART0)
        add[nr.PART0] = ([nr.LAY + "-DESIGN"], [ADVICE] + (sr.D2 if d2 else []))
    nr.table = lambda levers: TABLE(levers) | add
    try:
        out = nr.arm(live, rows, set(nr.LEVERS))
    finally:
        nr.table = TABLE
    for g in out["groups"]:
        if g["group"] in {x + "-DESIGN" for x in running}:
            g["resume"]["stage"] = "in-progress"
    if "flow" in on:
        next(g for g in out["groups"] if g["group"] == sr.FLOW)["after"] += [nr.PART0]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live", default=LIVE)
    ap.add_argument("--start", default="2026-12-25T20:00:00Z")
    a = ap.parse_args()
    live = json.loads(subprocess.check_output(["git", "show", f"{a.live}:{sr.ROSTER}"]))
    rows = {g["group"]: g for g in json.loads((HERE / "r11/wave-r12-groups.json").read_text())["groups"]}
    every = set(CHANGES)
    owner = {"night", "guide"}
    arms = {"revision 20 on this roster": dict(off=every), "revision 21": {}}
    arms |= {f"revision 20 + {t}": dict(off=every - {k}) for k, t in CHANGES.items()}
    arms |= {f"revision 21 without {t}": dict(off={k}) for k, t in CHANGES.items()}
    arms |= {"revision 21 without both new owner groups": dict(off=owner),
             "revision 21, learned settings take a coordinator slot": dict(slot={LEARN}),
             "revision 21, the guide takes a coordinator slot": dict(slot={GUIDE}),
             "revision 21, the guide as one pull request": dict(guide_parts=1),
             "revision 21, the night minimum at size M": dict(sizes={NIGHT: "M"}),
             "revision 21, part 0 at size L": dict(sizes={nr.PART0: "L"}),
             "revision 21, part 0 behind D2": dict(d2=True),
             "revision 21, the layered store's and M8's design seats already running": dict(running=(nr.LAY, nr.M8))}
    built = {n: arm(live, rows, **v) for n, v in arms.items()}
    nr.DESIGN = DESIGN | {GUIDE: 10.0}
    d = {s: nr.durations(s) for s in (1, 2)}
    jobs = [(n, c, s) for n in arms for c, s in ((3, 1), (2, 1), (3, 2))]
    with ThreadPoolExecutor(4) as pool:
        res = dict(zip(jobs, pool.map(lambda j: sr.closure(built[j[0]], d[j[2]], a.start, j[1], nr.SLOTS), jobs)))
    print("arm | cap 3 | cap 2 | half speed, cap 3")
    for n in arms:
        print(n, res[n, 3, 1][0], res[n, 2, 1][0], res[n, 3, 2][0], sep=" | ")
    g, g2 = res["revision 21", 3, 1][1], res["revision 21", 2, 1][1]
    print("\nrevision 21: critical path at cap 3\n  " + "\n  ".join(nr.chain(built["revision 21"], g)))
    print("rows, cap 3: start of the seat, merge | merge at cap 2")
    for k in (ADVICE, nr.LAY + "-DESIGN", nr.PART0, sr.FLOW, sr.M4, P[14], P[8], P[16], P[17], nr.LAY, nr.CPU, nr.ENG, nr.EM1, nr.EM2,
              nr.EM3, nr.M8, nr.M7, LEARN, NIGHT, GUIDE, GUIDE2, SCORE, nr.SLOW, P[4], nr.FB2, *nr.TEXTS, *nr.VERIFY, nr.CLOSE,
              nr.GOV, nr.BOOK, nr.STATE, nr.CLEAN):
        print(f"  {k}: {g.get(k + '~', g[k])['start']} | {g[k]['finish']} | {g2[k]['finish']}")
    print(f"target {nr.TARGET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
