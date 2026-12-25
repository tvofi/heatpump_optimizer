#!/usr/bin/env python3
"""Revision 20's replays: round 12 with nothing deferred, before and after the plan was optimized.

    python3 -I dev/audit/rounds/round12/plan/nodefer_replay.py [--live <commit>] [--start <UTC>]

Run from the root of a checkout of main that holds this directory; needs the live roster's commit
fetched. Writes only to a temporary directory. The rows and their sizes are read from
r11/wave-r12-groups.json; the order of each arm is the table in `arm`.

A row is two steps here. `first` is the work up to the handoff (replan.py's first round); `land` is
the review rounds and the merge. A row that starts on a built head waits with `first` for that head
and with `land` for its merge. A row that waits for a merge waits with both. A design is a step of
its own: DESIGN hours, measured from the first commit of design/<group> to its approving verdict
(17 approved designs of the round: median 2.0 h; the hard owner designs 7.6 to 10.2 h).

A live group at stage `handoff` is priced as in review, and so are batch D2's two solver groups, as
in simplify_replay.py.
"""
from __future__ import annotations

import argparse
import copy
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import importlib.util

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("simplify_replay", HERE / "simplify_replay.py")
sr = importlib.util.module_from_spec(_s)
_s.loader.exec_module(sr)

LIVE = "df365ea65112fd02d3bfdbefb3b9cf8e6aefa4be"
SLOTS = 20
TARGET = "2027-01-04T05:19:00Z"
P = {n: sr.p(n) for n in range(1, 19)}
EM1, EM2, EM3, EM4 = ("R12-OWNER-EMITTER-CONDUCTANCE", "R12-OWNER-EMITTER-P2", "R12-OWNER-EMITTER-P3",
                      "R12-OWNER-EMITTER-P4")
CPU, ENG = "R12-ONE-ENGINE-CPU", "R12-ONE-ENGINE"
FB1, FB2 = "R12-SEAM-actuation-feedback", "R12-SEAM-actuation-feedback-P2"
M7, M8 = "R12-MOVE-M7-STORE-SCHEMA", "R12-MOVE-M8-LEARNER-STATE"
LAY, PART0, VLATE = "R12-OWNER-COMBI-LAYERED", "R12-OWNER-COMBI-LAYERED-P0", "R12-TEXT-verify-late"
CIRC, SLOW, WHY = ("R12-OWNER-CIRCULATION-PLANNING", "R12-OWNER-SLOW-DEVICE-FALLBACK",
                   "R12-OUTSIDE-REPORT-LEARN-WHY")
DISINF = "R12-OWNER-DISINFECTION-CYCLE"
M6 = "R12-MOVE-M6-SOLVE-FRAME"
DESIGN = {EM2: 2.0, EM3: 2.0, EM4: 2.0, CPU: 2.0, ENG: 10.0, FB2: 10.0, M7: 2.0, M8: 10.0, LAY: 10.0,
          PART0: 2.0}  # part 0: the first question of the layered note
F = ["R12-MOVE-M2-SOLVE-PIPELINE", FB1, "R12-SEAM-structure-counters-F", "R12-MOVE-M5-CARD-SPLIT",
     sr.SWITCH]
TEXTS = ["R12-TEXT-product-strings", "R12-TEXT-docs-setup", "R12-TEXT-docs-mechanics", "R12-TEXT-card",
         "R12-TEXT-comments-production", "R12-TEXT-comments-tests"]
VERIFY = ["R12-TEXT-verify-strings", "R12-TEXT-verify-docs", "R12-TEXT-verify-card",
          "R12-TEXT-verify-comments"]
CLOSE = "R12-CLASS-CLOSE-PRODUCT"
CARRY: dict[str, float] = {}  # hours of a closing row's carries, as replan.py prices them
LATE = [EM2, EM3, EM4, ENG, FB2, M8]
PICTURES = (72, 80, 87, 96)  # hours from the start to the answer on P17's pictures; 87 is 12-29T11:00Z
LEVERS = ("handoff", "order", "heads", "batch", "closing", "join")
GOV = "R12-CLASS-CLOSE-GOV"
METHODS, BOOK, CLEAN = "R12-OWNER-MERGE-METHODS", "R12-OWNER-ROUND-PLAYBOOK", "R12-CLOSEOUT-CLEANUP"
STATE, STATE1 = "R12-OWNER-STATELESS-DOCS", "R12-OWNER-STATELESS-DOCS-P1"
SURV = "R12-LEDGERED-SURVIVORS"
CIRC2 = CIRC + "-R2-LATE"  # one more fix and its review: the verdict at 0d93479e41 blocks the head the live stage prices
NAMED = ["R12-TEXT-verify-dev", SLOW, CIRC, METHODS, DISINF, "R12-OWNER-BATCH-BUILDER", WHY, STATE1, STATE, LAY]
D2_ALL = sr.D2 + ["R12-NZONE-CYCLE-SURFACE"]
# reviewed with a merge verdict at their head, and what each lands behind (live roster, notes of 25 December)
REVIEWED = {**{x: [] for x in sr.D1}, "R12-SEAM-solver-tank-credit": ["R12-SEAM-solver-objective"],
            "R12-NZONE-SOLVER": ["R12-SEAM-solver-objective"], "R12-NZONE-CYCLE-SURFACE": ["R12-SEAM-solver-objective"],
            sr.FLOW: D2_ALL, sr.M4: [sr.FLOW], M6: D2_ALL, "R12-NZONE-CARD-DOCS": ["R12-MOVE-M5-CARD-SPLIT"],
            "R12-OWNER-CARD-MODULES": ["R12-NZONE-CARD-DOCS"]}


def table(on: set[str]) -> dict[str, tuple[list, list]]:
    """row -> (what `first` waits for, what `land` waits for besides it). `X~` is X's handoff."""
    h = (lambda x: x + "~") if "handoff" in on else (lambda x: x)
    D1, D2 = sr.D1, sr.D2
    t = {}
    if "heads" in on:  # a start on a batch's published head, the merge behind the batch
        t |= {P[2]: ([], D1), P[5]: ([], D1), P[6]: ([P[7] + "~"], D1 + [P[7]]), P[8]: ([], D2),
              P[3]: ([], D1 + F), P[4]: ([P[3] + "~"], D1 + F + [P[3]]), P[12]: ([], F), P[16]: ([], F),
              P[17]: ([P[16] + "~"], [P[16]]), P[13]: ([], D1 + F), P[10]: ([], D2), P[11]: ([], D2),
              P[18]: ([P[8] + "~"], [P[8]]), P[9]: ([P[8] + "~"], [P[8]]), P[14]: ([], [sr.FLOW, sr.M4]),
              LAY: (D2 + [P[8] + "~"], D2 + [P[8], PART0]), PART0: ([], []), M7: ([P[5] + "~"], [P[5]])}
    else:  # revision 17's starts, and its rule for the rows it had deferred
        t |= {P[2]: ([], D1), P[5]: ([], D1), P[6]: (D1 + [P[7]], []), P[8]: ([], D2),
              P[3]: (D1 + F, []), P[4]: (D1 + F + [P[3]], []), P[12]: (D1 + F, []), P[16]: (D1 + F, []),
              P[17]: ([P[16]], []), P[13]: (D1 + F + [P[4], P[6]], []), P[10]: (D2, []), P[11]: ([], D2),
              P[18]: ([P[8]], []), P[9]: ([P[8]], []), P[14]: ([sr.FLOW, sr.M4], []),
              LAY: (D2 + [P[8], PART0], []), PART0: ([], []), M7: ([P[5]], [])}
    t |= {P[1]: ([], []), P[7]: ([], []), P[15]: ([], [])}
    if "order" in on:
        t |= {EM2: ([h(EM1)], [EM1] + D2), EM4: ([h(EM1)], [EM1]), M8: ([h(P[6])], D1 + [P[6]]),
              EM3: ([h(EM2), h(M8)], [EM2, M8]), CPU: ([], D2), FB2: ([h(P[4])], F + [P[4]]),
              ENG: ([h(EM2), h(CPU), h(P[11]), h(LAY)], [EM3, CPU, P[11], LAY, sr.FLOW, CIRC])}
    else:  # one behind the other: the emitters, the engine, the learners' step
        t |= {EM2: ([h(EM1)], [EM1] + D2), EM3: ([h(EM2)], [EM2]), EM4: ([h(EM3)], [EM3]),
              CPU: ([h(P[11])], D2 + [P[11], sr.FLOW]), ENG: ([h(CPU), h(EM4), h(LAY)], [CPU, EM4, LAY, CIRC]),
              M8: ([h(ENG), h(P[6])], [ENG, P[6]]), FB2: ([h(P[4])], F + [P[4]])}
    return t


def arm(live: dict, rows: dict, on: set[str], drop: set[str] = frozenset(),
        d2_late: int = 0, more: dict = {}) -> dict:
    """`more`: row -> extra waits of its first step and its merge; `Xn` is a wait of n hours from the start."""
    out = copy.deepcopy(live)
    out["groups"] = [g for g in out["groups"] if g["group"] not in (LAY, PART0, BOOK, CLEAN)]  # the plan's rows replace them
    by = {g["group"]: g for g in out["groups"]}
    for g in out["groups"]:
        if (g.get("resume") or {}).get("stage") == "handoff" or g["group"] in sr.D2:
            g["resume"]["stage"] = "review"
    by[sr.AUDIT]["resume"]["stage"] = "done"
    # the live roster prices the four parts as one XL row; the row is part 1 now
    split_em1 = {"size": "L"}
    rows = dict(rows)
    rows[EM4] = {**rows[EM3], "size": "M"}  # part 4 on its own, as the arms without "join" have it
    rows[P[13]] = {**rows[P[13]], "resume": {**rows[P[13]]["resume"], "stage": "not-started"}}
    if "join" in on:  # P13 inside P04 (size M then), emitter part 4 inside part 3
        drop = drop | {P[13], EM4}
    else:
        rows[P[4]] = {**rows[P[4]], "size": "S"}
    t = {k: v for k, v in table(on).items() if k not in drop}
    for k, (f, l) in more.items():
        if k in (BOOK, STATE):
            continue
        t[k] = (t[k][0] + f, t[k][1] + l)
    design = {k: v for k, v in DESIGN.items() if k in t}

    def add(name, size, after, stage="not-started", like=None):
        g = copy.deepcopy(like or by[CLOSE])
        g |= {"group": name, "size": size, "after": sorted(set(after)), "carry": []}
        g["resume"] = {**g["resume"], "stage": stage, "note": ""}
        if name.endswith(("-DESIGN", "+", "-LATE")):  # these steps edit no file and take no coordinator slot
            g["files"], g["hot_files"] = [], []
        out["groups"].append(g)
    fix = lambda w: [x for x in w if x.rstrip("~") not in drop]
    for n, (first, land) in t.items():
        src = rows[n]
        if n in design:
            # the engine's design reads the layered note
            add(n + "-DESIGN", f"D{design[n]:g}", [LAY + "-DESIGN"] if n == ENG and LAY in t else [], like=src)
        running = src["resume"]["stage"] == "in-progress"
        add(n + "~", "H-" + src["size"], fix(first) + ([n + "-DESIGN"] if n in design else []),
            "in-progress" if running else "not-started", src)
        # a wait for a merge written as `first` binds the merge too, through `first` itself
        if "batch" in on and land:  # reviewed on the stacked head; one round when what it stands on has merged
            add(n + "^", src["size"], [n + "~"], "review", src)
            add(n, "J", [n + "^"] + fix(land), "in-progress", src)
        else:
            add(n, src["size"], [n + "~"] + fix(land), "review", src)
    for x in sorted({a for f, l in more.values() for a in f + l if a[0] == "X" and a[1:].isdigit()}):
        add(x, x, [], like=by[sr.M4])
        out["groups"][-1] |= {"files": [], "hot_files": []}
    by[CLOSE]["carry"] = by[CLOSE].get("carry", []) + ["the judge's unproven rows"]
    # part 1 of the emitters: its handoff is its first round, its merge the rest
    e = by[EM1]
    e |= split_em1
    add(EM1 + "~", "H-L", [], like=e)
    e["after"], e["resume"]["stage"] = [EM1 + "~"], "review"
    new = list(t)
    late = [x for x in LATE if x in t]
    owner = [EM1, CIRC, SLOW, WHY, DISINF]
    for x in TEXTS:
        waits = [n for n in new if "texts" not in on or n not in late] + owner
        by[x]["after"] = sorted(set(by[x]["after"] + waits) - {sr.AUDIT})
    by[CLOSE]["after"] = sorted(set(by[CLOSE]["after"] + new + owner))
    by["R12-TEXT-docs-mechanics"]["after"] = [a for a in by["R12-TEXT-docs-mechanics"]["after"] if a != sr.AUDIT]
    by[sr.FLOW]["after"] = by[sr.FLOW]["after"] + [P[2]]
    if BOOK not in drop:
        add(BOOK, "M", [METHODS, GOV], like=rows[BOOK])
        by[BOOK] = out["groups"][-1]
    if STATE in drop:
        out["groups"] = [g for g in out["groups"] if g["group"] != STATE]
        del by[STATE]
    else:  # part 1, the Cursor copy: written now on the tools batch, merges behind it with the survivors' part 2
        add(STATE1 + "~", "H-S", [], like=by[STATE])
        add(STATE1, "S", [STATE1 + "~", SURV], "review", by[STATE])
        by[STATE]["after"] = by[STATE]["after"] + [STATE1]
    if CIRC2 not in drop:
        add(CIRC2, "R", [CIRC], like=by[CIRC])
        for g in out["groups"]:
            if CIRC in g["after"] and g["group"] != CIRC2:
                g["after"] = g["after"] + [CIRC2]
    if "texts" in on and late:
        add(VLATE, "S", VERIFY + late, like=by["R12-TEXT-verify-docs"])
    if "batch" in on:
        for n, w in REVIEWED.items():
            by[n] |= {"size": "J", "carry": [], "after": w + (sr.D1 if n in D2_ALL else [])
                      + ([P[2]] if n == sr.FLOW else [])}
            by[n]["resume"]["stage"] = "in-progress"
    if "closing" in on:
        # texts, final checks and the two closing groups: the seat starts at the handoffs it waits for,
        # and merges, after one round that re-reads what moved, when all of them have merged
        names = {g["group"] for g in out["groups"]}
        tail = TEXTS + VERIFY + ["R12-TEXT-verify-dev", CLOSE, GOV] + [x for x in (BOOK, STATE) if x in by]
        d = json.loads(Path("tools/plan/durations.json").read_text())
        for x in tail:
            g = by[x]
            size, waits = g["size"], g["after"]
            soon = [a + "~" if a in tail or a + "~" in names else a for a in waits if a != x]
            soon += more.get(x, ([], []))[0]
            extra = max(0, len(g.get("carry") or []) - d["carry_baseline"][size]) * d["carry_hours"]
            CARRY[x] = extra
            add(x + "~", "H-" + size, soon + ([x + "+"] if extra else []), like=g)
            if extra:
                add(x + "+", "C-" + x, soon, like=g)
            add(x + "^", size, [x + "~"], "review", g)
            g |= {"size": "J", "carry": [], "after": [x + "^"] + waits}
            g["resume"]["stage"] = "in-progress"
    if d2_late:
        add("D2-LATE", f"X{d2_late}", ["R12-SEAM-solver-objective"], like=by[sr.M4])
        for n in ("R12-SEAM-solver-tank-credit", "R12-NZONE-SOLVER"):
            by[n]["after"] = by[n]["after"] + ["D2-LATE"]
    if CLEAN not in drop:  # the last group: it starts when every other group has merged, never at a handoff
        add(CLEAN, "M", [g["group"] for g in out["groups"] if g["group"].startswith("R12-") and not g["group"].startswith("R12-RESERVE")
                         and g["resume"]["stage"] not in ("done", "absorbed")], like=rows[CLEAN])
    for g in out["groups"]:  # one owner group per id: the carries of a split row stay priced once
        g["after"] = [a for a in g["after"] if a != g["group"]]
    return out


def durations(speed: int, joins: int = 1) -> dict:
    d = json.loads(Path("tools/plan/durations.json").read_text())
    for s in "SML":
        d["sizes_hours"]["H-" + s] = d["first_round_by_class_hours"][s]["production"]
    d["sizes_hours"]["H-XL"] = d["first_round_hours"]["XL"]
    # a built head is running work: it takes no new coordinator slot, and replan.py prices a running
    # row at live_remaining_fraction of its size
    d["sizes_hours"] |= {"J": joins * d["round_hours"] / d["live_remaining_fraction"], "R": d["round_hours"], "X24": 24, "X48": 48,
                         **{f"X{h}": h for h in PICTURES}}
    d["sizes_hours"] |= {"C-" + k: v for k, v in CARRY.items() if v}
    for h in set(DESIGN.values()):
        d["sizes_hours"][f"D{h:g}"] = h

    def times(x):
        return {k: times(v) for k, v in x.items()} if isinstance(x, dict) else x * speed \
            if isinstance(x, (int, float)) else x
    return {k: times(v) if k in sr.HOURS else v for k, v in d.items()}


def chain(roster: dict, g: dict) -> list[str]:
    after = {r["group"]: r["after"] for r in roster["groups"]}
    n = max((k for k in g if g[k].get("finish")), key=lambda k: g[k]["finish"])
    out = []
    while n:
        out.append(f"{n} {g[n]['start'][5:16]} to {g[n]['finish'][5:16]}")
        n = max((a for a in after[n] if a in g and g[a].get("finish")), key=lambda k: g[k]["finish"], default=None)
    return out[::-1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live", default=LIVE)
    ap.add_argument("--start", default="2026-12-25T20:00:00Z")
    ap.add_argument("--slots", type=int, default=SLOTS)
    ap.add_argument("--detail", action="store_true", help="every group's dates in the plan's arm")
    a = ap.parse_args()
    live = json.loads(subprocess.check_output(["git", "show", f"{a.live}:{sr.ROSTER}"]))
    rows = {g["group"]: g for g in json.loads((HERE / "r11/wave-r12-groups.json").read_text())["groups"]}
    full = set(LEVERS)
    arms = {"before: nothing deferred, not optimized": (set(), set())}
    arms |= {f"before + {x}": ({x}, set()) for x in LEVERS}
    arms |= {"plan: all": (full, set())}
    arms |= {f"plan less {x}": (full - {x}, set()) for x in LEVERS}
    arms |= {f"plan without {n}": (full, {n}) for n in (ENG, FB2, M8, M7, P[17], P[14], LAY, PART0)}
    arms |= {"plan, D2 one day later": (full, set(), 24), "plan, D2 two days later": (full, set(), 48)}
    arms |= {"plan + texts split, a late check behind": (full | {"texts"}, set())}
    arms |= {"plan without the engine and its CPU row": (full, {ENG, CPU}),
             "plan without emitter parts 2 to 4": (full, {EM2, EM3, EM4})}
    arms |= {"plan without the playbook": (full, {BOOK}), "plan without the cleanup": (full, {CLEAN}),
             "plan without the stateless documents": (full, {STATE}),
             "plan without the three groups at the end": (full, {BOOK, STATE, CLEAN}),
             "plan, circulation planning without its extra round": (full, {CIRC2}),
             "plan, the stateless documents start at the merge of GOV": (full, set(), 0, {STATE: ([GOV], [])}),
             "plan, the playbook starts at the merge of GOV": (full, set(), 0, {BOOK: ([GOV], [])})}
    arms |= {"plan, part 0 behind D2": (full, set(), 0, {PART0: (sr.D2, sr.D2)})}
    arms |= {f"plan, P17's pictures answered {h} h from the start": (full, set(), 0, {P[17]: ([f"X{h}"], [])})
             for h in PICTURES}
    built = {n: arm(live, rows, *v) for n, v in arms.items()}
    slow = "plan, every join takes three rounds"
    built[slow] = built["plan: all"]
    arms[slow] = arms["plan: all"]
    jobs = [(n, c, s) for n in arms for c in (2, 3) for s in (1, 2)]
    d = {(s, j): durations(s, j) for s in (1, 2) for j in (1, 3)}
    with ThreadPoolExecutor(4) as pool:
        res = dict(zip(jobs, pool.map(lambda j: sr.closure(built[j[0]], d[j[2], 3 if j[0] == slow else 1], a.start, j[1], a.slots), jobs)))
    print("arm | cap 3 | cap 2 | half speed, cap 3")
    for n in arms:
        print(n, res[n, 3, 1][0], res[n, 2, 1][0], res[n, 3, 2][0], sep=" | ")
    for n in ("before: nothing deferred, not optimized", "plan: all"):
        g = res[n, 3, 1][1]
        print(f"\n{n}: critical path at cap 3")
        print("  " + "\n  ".join(chain(built[n], g)))
        ev = sorted([(v["start"], 1) for v in g.values() if v.get("start")]
                    + [(v["finish"], -1) for v in g.values() if v.get("start")])
        top = cur = 0
        for _, x in ev:
            cur += x
            top = max(top, cur)
        print(f"  most rows open at once: {top}")
    g = res["plan: all", 3, 1][1]
    for k in (PART0, LAY + "-DESIGN", LAY + "~", LAY, ENG + "-DESIGN", ENG + "~", ENG, sr.FLOW, sr.M4, P[8], P[17] + "~", GOV, METHODS, BOOK + "~", BOOK, STATE + "~", STATE, CLEAN):
        print(f"  {k}: {g[k]['start']} to {g[k]['finish']}")
    print("the groups named in this revision, at cap 3 and cap 2")
    for k in NAMED + [CIRC2]:
        print(f"  {k}: " + " | ".join(res["plan: all", c, 1][1][k]["finish"] for c in (3, 2)))
    if a.detail:
        g = res["plan: all", 3, 1][1]
        for k in sorted((k for k in g if g[k].get("finish")), key=lambda k: g[k]["finish"]):
            print(k, g[k]["start"], g[k]["finish"], sep=" | ")
    print(f"target {TARGET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
