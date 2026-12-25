#!/usr/bin/env python3
"""Revision 16's replays: the removal groups of this plan's roster put on the live roster.

    python3 -I dev/audit/rounds/round12/plan/simplify_replay.py [--live <commit>] [--start <UTC>]

Run from the repository root; needs the live roster's commit fetched. Reads the R12-SIMPLIFY rows
of r11/wave-r12-groups.json and the live roster at --live, writes only to a temporary directory,
and prints one line per arm: closure at coordinator cap 2 and 3, and at half speed (every duration
in hours doubled). `built` prices a live group at stage `handoff` as in review: its head is built,
and the model otherwise prices it as if nothing were done.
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
S = "R12-SIMPLIFY-P"
AUDIT = "R12-OWNER-SPECIAL-CASE-AUDIT"
FLOW, SWITCH = "R12-NZONE-CONFIG-FLOW", "R12-OWNER-POWER-SWITCH-ON-STOP"
LAST = ("R12-TEXT-comments-production", "R12-CLASS-CLOSE-PRODUCT")
D1 = ["R12-SEAM-actuation-lifecycle", "R12-SEAM-actuation-release-F", "R12-SEAM-inputs-freshness-F",
      "R12-SEAM-config-flow-input", "R12-NZONE-LEARNER", "R12-SEAM-money-tariff-F",
      "R12-MOVE-M3-DUPLICATION"]
D2 = ["R12-SEAM-solver-objective", "R12-SEAM-solver-tank-credit", "R12-NZONE-SOLVER"]
MERGED = {2: D1, 5: D1, 8: D2, 9: D2, 11: D2, 14: [FLOW]}  # the merges a stacked seat need not wait for
HOURS = ("first_round_hours", "first_round_by_class_hours", "round_hours", "carry_hours",
         "carry_part_hours", "sizes_hours")


def p(n: int) -> str:
    return f"{S}{n:02d}"


def arm(live: dict, rows: dict, use: set[int], built: bool, unstack: set[int] = frozenset()) -> dict:
    out = copy.deepcopy(live)
    by = {g["group"]: g for g in out["groups"]}
    if built:
        for g in out["groups"]:
            if (g.get("resume") or {}).get("stage") == "handoff":
                g["resume"]["stage"] = "review"
    if not use:
        return out
    by[AUDIT]["resume"]["stage"] = "done"
    for n in sorted(use):
        g = copy.deepcopy(rows[p(n)])
        g["resume"]["stage"] = "in-progress" if g["resume"]["stage"] == "in-progress" else "not-started"
        if "R12-SEAM-structure-counters-F" in g["after"]:
            g["after"].append(SWITCH)
        g["after"] += [a for a in MERGED.get(n, []) if n in unstack]
        out["groups"].append(g)
    for t in LAST:
        by[t]["after"] = by[t]["after"] + [p(n) for n in sorted(use)]
    if 2 in use:
        by[FLOW]["after"] = by[FLOW]["after"] + [p(2)]
    return out


def closure(roster: dict, durations: dict, start: str, cap: int) -> tuple[str, dict]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "wave-r12-groups.json").write_text(json.dumps(roster))
        (t / "d.json").write_text(json.dumps(durations))
        subprocess.run([sys.executable, "-I", "tools/plan/replan.py", "--repo", ".", "--roster-file",
                        str(t / "wave-r12-groups.json"), "--durations", str(t / "d.json"), "--start",
                        start, "--coordinator-cap", str(cap), "--out", str(t / "o.json")],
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
    every = set(range(1, 18))
    plan = every - {13}
    arms = {
        "before, stages as written": (set(), False, set()),
        "plan, stages as written": (plan, False, set()),
        "before": (set(), True, set()),
        "plan (P13 to round 13)": (plan, True, set()),
        "plan with P13": (every, True, set()),
        "plan less P11 and P14": (plan - {11, 14}, True, set()),
        "P11 waits for the merge of D2": (plan, True, {11}),
        "P14 waits for the merge of the flow": (plan, True, {14}),
        "P08 and P09 wait for the merge of D2": (plan, True, {8, 9}),
        "P02 and P05 wait for the merge of D1": (plan, True, {2, 5}),
        "every seat waits for the merges": (every, True, set(MERGED)),
    }
    jobs = [(n, c, d) for n in arms for c in (2, 3) for d in ("full", "half")]
    with ThreadPoolExecutor(4) as pool:
        res = dict(zip(jobs, pool.map(lambda j: closure(
            arm(live, rows, *arms[j[0]]), full if j[2] == "full" else half, a.start, j[1]), jobs)))
    print("arm | cap 2 | cap 3 | half speed, cap 2 | half speed, cap 3")
    for n in arms:
        print(n, *(res[n, c, d][0] for d in ("full", "half") for c in (2, 3)), sep=" | ")
    for c in (2, 3):
        g = res["plan (P13 to round 13)", c, "full"][1]
        print(f"merges at cap {c}:", ", ".join(f"P{n:02d} {g[p(n)]['finish']}" for n in sorted(plan)))
        print("  texts start", g[LAST[0]]["start"], "class close starts", g[LAST[1]]["start"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
