#!/usr/bin/env python3
"""Revision 17's replays: the removal groups of this plan's roster put on the live roster.

    python3 -I dev/audit/rounds/round12/plan/simplify_replay.py [--live <commit>] [--start <UTC>]

Run from the root of a checkout of main that holds this directory; needs the live roster's commit
fetched. Reads the R12-SIMPLIFY rows of r11/wave-r12-groups.json and the live roster at --live, writes
only to a temporary directory, and prints one line per arm: closure at coordinator cap 2 and 3, and
at half speed (every duration in hours doubled).

`built` prices a live group at stage `handoff` as in review: its head is built, and the model
otherwise prices it as if nothing were done. The two solver groups inside batch D2's head are priced
the same way, whatever their stage says, unless an arm says otherwise.

A seat stacked on a batch's head cannot merge before the batch. replan.py has no such limit, so a
stacked group is two rows here: its work (`-WORK`, no wait for the batch) and its landing (a built
group that waits for the batch). It has merged when the later of the two has, and the groups behind
it wait for both.
"""
from __future__ import annotations

import argparse
import copy
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE = "9a5ad787026500f527d70812b48c47bc56f665e2"
ROSTER = "dev/programme/rosters/wave-r12-groups.json"
S, WORK = "R12-SIMPLIFY-P", "-WORK"
AUDIT = "R12-OWNER-SPECIAL-CASE-AUDIT"
FLOW, SWITCH = "R12-NZONE-CONFIG-FLOW", "R12-OWNER-POWER-SWITCH-ON-STOP"
M4 = "R12-MOVE-M4-OPTIONS-SCHEMA"
LAST = ("R12-TEXT-comments-production", "R12-CLASS-CLOSE-PRODUCT")
D1 = ["R12-SEAM-actuation-lifecycle", "R12-SEAM-actuation-release-F", "R12-SEAM-inputs-freshness-F",
      "R12-SEAM-config-flow-input", "R12-NZONE-LEARNER", "R12-SEAM-money-tariff-F",
      "R12-MOVE-M3-DUPLICATION"]
D2 = ["R12-SEAM-solver-objective", "R12-SEAM-solver-tank-credit", "R12-NZONE-SOLVER"]
SHORT = 18  # the shortfall reading, R12-SIMPLIFY-P09-SHORTFALL
STACKED = {2: D1, 5: D1, 8: D2, 9: D2, SHORT: D2, 11: D2}  # the batch each stacked seat lands behind
YARDSTICK = "2027-01-03T05:00:00Z"
HOURS = ("first_round_hours", "first_round_by_class_hours", "round_hours", "carry_hours",
         "carry_part_hours", "sizes_hours")


def p(n: int) -> str:
    return f"{S}09-SHORTFALL" if n == SHORT else f"{S}{n:02d}"


def arm(live: dict, rows: dict, use: set[int], built: bool = True, d2: bool = True,
        late: set[int] = frozenset()) -> dict:
    """The live roster with the groups `use`; `late`: stacked seats that start only at the batch's merge."""
    out = copy.deepcopy(live)
    by = {g["group"]: g for g in out["groups"]}
    if built:
        for g in out["groups"]:
            if (g.get("resume") or {}).get("stage") == "handoff" or (d2 and g["group"] in D2):
                g["resume"]["stage"] = "review"
    if not use:
        return out
    by[AUDIT]["resume"]["stage"] = "done"
    ends = []
    for n in sorted(use):
        g = copy.deepcopy(rows[p(n)])
        g["resume"]["stage"] = "in-progress" if g["resume"]["stage"] == "in-progress" else "not-started"
        if "R12-SEAM-structure-counters-F" in g["after"]:
            g["after"].append(SWITCH)
        ends.append(p(n))
        if n in STACKED:
            work = copy.deepcopy(g)
            work["group"] += WORK
            work["after"] = [a + WORK for a in g["after"]] + (STACKED[n] if n in late else [])
            g["resume"]["stage"] = "review"
            g["after"] = g["after"] + STACKED[n]
            out["groups"].append(work)
            ends.append(p(n) + WORK)
        out["groups"].append(g)
    for t in LAST:
        by[t]["after"] = by[t]["after"] + ends
    if 2 in use:
        by[FLOW]["after"] = by[FLOW]["after"] + [p(2), p(2) + WORK]
    return out


def merged(groups: dict, n: int) -> str:
    return max(groups[k]["finish"] for k in (p(n), p(n) + WORK) if k in groups)


def closure(roster: dict, durations: dict, start: str, cap: int, slots: int = 20) -> tuple[str, dict]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "wave-r12-groups.json").write_text(json.dumps(roster))
        (t / "d.json").write_text(json.dumps(durations))
        subprocess.run([sys.executable, "-I", "tools/plan/replan.py", "--repo", ".", "--roster-file",
                        str(t / "wave-r12-groups.json"), "--durations", str(t / "d.json"), "--start",
                        start, "--coordinator-cap", str(cap), "--slots", str(slots), "--seats", str(slots), "--out", str(t / "o.json")],
                       check=True, stdout=subprocess.DEVNULL)
        plan = json.loads((t / "o.json").read_text())
    return plan["summary"]["closure"], plan["groups"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live", default=LIVE)
    ap.add_argument("--start", default="2026-12-25T18:00:00Z")
    a = ap.parse_args()
    live = json.loads(subprocess.check_output(["git", "show", f"{a.live}:{ROSTER}"]))
    rows = {g["group"]: g for g in json.loads((HERE / "r11/wave-r12-groups.json").read_text())["groups"]
            if g["group"].startswith(S)}
    full = json.loads(Path("tools/plan/durations.json").read_text())

    def twice(x):
        return {k: twice(v) for k, v in x.items()} if isinstance(x, dict) else x * 2 \
            if isinstance(x, (int, float)) else x
    half = {k: twice(v) if k in HOURS else v for k, v in full.items()}
    plan = set(range(1, 19)) - {13, 14}
    arms = {
        "before, stages as written": dict(use=set(), built=False, d2=False),
        "plan, stages as written": dict(use=plan, built=False, d2=False),
        "before": dict(use=set()),
        "plan": dict(use=plan),
        "plan less P17": dict(use=plan - {17}),
        "plan less P09": dict(use=plan - {9}),
        "plan less P11": dict(use=plan - {11}),
        "plan less P09, P11 and P17": dict(use=plan - {9, 11, 17}),
        "plan, P08 and those behind it start at D2's merge": dict(use=plan, late={8}),
        "plan, P11 starts at D2's merge": dict(use=plan, late={11}),
        "plan, every stacked seat starts at its batch's merge": dict(use=plan, late=set(STACKED)),
        "plan with P13": dict(use=plan | {13}),
        "before, D2's two solver groups as in progress": dict(use=set(), d2=False),
        "plan, D2's two solver groups as in progress": dict(use=plan, d2=False),
    }
    jobs = [(n, c, d) for n in arms for c in (2, 3) for d in ("full", "half")]
    with ThreadPoolExecutor(4) as pool:
        res = dict(zip(jobs, pool.map(lambda j: closure(
            arm(live, rows, **arms[j[0]]), full if j[2] == "full" else half, a.start, j[1]), jobs)))
    print("arm | cap 2 | cap 3 | half speed, cap 2 | half speed, cap 3")
    for n in arms:
        print(n, *(res[n, c, d][0] for d in ("full", "half") for c in (2, 3)), sep=" | ")
    for n in ("before", "plan", "plan less P17"):
        for c in (2, 3):
            g = res[n, c, "full"][1]
            print(f"{n}, cap {c}: D1 {max(g[k]['finish'] for k in D1 if k in g)}, D2 "
                  f"{max(g[k]['finish'] for k in D2)}, flow {g[FLOW]['finish']}, M4 {g[M4]['finish']}, texts start "
                  f"{g[LAST[0]]['start']}, class close starts {g[LAST[1]]['start']}")
            print("  merges:", ", ".join(f"{p(i)[len(S) - 1:]} {merged(g, i)}" for i in sorted(arms[n]["use"])))
            if arms[n]["use"]:
                print("  work alone:", ", ".join(f"{p(i)[len(S) - 1:]} {g[p(i) + WORK]['start']} to "
                                                 f"{g[p(i) + WORK]['finish']}" for i in sorted(STACKED)))
    late = [n for n in arms if arms[n]["use"] and arms[n].get("built", True)
            and max(res[n, c, "full"][0] for c in (2, 3)) > YARDSTICK]
    print(f"past the yardstick {YARDSTICK}:", ", ".join(late) or "no arm with the built stages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
