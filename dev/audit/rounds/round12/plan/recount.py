#!/usr/bin/env python3
"""Round-12 plan completeness: every open issue not round 11's sits in exactly one R12 group.

    gh issue list -R tvofi/heatpump_optimizer --state open --limit 2000 \\
        --json number,title,labels,milestone > open.json
    python3 -I dev/audit/rounds/round12/plan/recount.py --open open.json \\
        [--r11-roster-ref origin/handoff/audit-r11-roster] [--intake-ref origin/handoff/r12-finder-cut]

Reads, never writes: the open-issue list (`--open`, gh's JSON), round 11's roster at
`--r11-roster-ref`, the r12 intake register at `--intake-ref`, and this directory's
PLAN.json (its `groups[].issues` and `triage`). Round 11's own issues are the open issues a
live round-11 group other than R11-POSTCLOSE-HANDOFF holds and R11-POSTCLOSE-HANDOFF does not
(that group hands its issues to round 12; see its `architect_note`). An issue held by both is
printed AMBIGUOUS and counted as round 12's, as the hand-off says. STANDING lists open issues
held by no group of either round (the delivery-status coordination issue). Exit 1 when a
round-12 issue sits in no R12 group or in more than one.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FINISHED = ("done", "rca-done", "absorbed", "refused")
HANDOFF = "R11-POSTCLOSE-HANDOFF"


def show(ref: str, path: str):
    out = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--open", required=True)
    ap.add_argument("--r11-roster-ref", default="origin/handoff/audit-r11-roster")
    ap.add_argument("--intake-ref", default="origin/handoff/r12-finder-cut")
    ap.add_argument("--plan", default=str(HERE / "PLAN.json"))
    a = ap.parse_args()
    opened = {x["number"] for x in json.loads(Path(a.open).read_text())}
    r11 = show(a.r11_roster_ref, "dev/programme/rosters/wave-r11-groups.json")["groups"]
    intake = show(a.intake_ref, "dev/audit/rounds/round12/finder-cut/INTAKE.json")
    intake_n = {f["issue"] for f in intake["findings"]} | {r["issue"] for r in intake["rollups"]}
    handed, held = set(), {}
    for g in r11:
        nums = set(g.get("issues") or []) | set(g.get("fixes") or [])
        if g["group"] == HANDOFF:
            handed |= nums
        elif g["resume"]["stage"] not in FINISHED:
            for n in nums:
                held.setdefault(n, []).append(g["group"])
    r11_own = (set(held) - handed) & opened
    ambiguous = set(held) & handed & opened
    r12 = opened - r11_own - (opened - handed - set(held))
    standing = opened - handed - set(held)
    plan = json.loads(Path(a.plan).read_text())
    owner = {}
    for g in plan["groups"]:
        for n in g.get("issues") or []:
            owner.setdefault(n, []).append(g["group"])
    decided = {t["issue"] for t in plan.get("triage") or [] if t.get("verdict") == "decided"}
    print(f"open issues: {len(opened)}")
    print(f"round 11's own (live R11 group, not handed): {len(r11_own)} {sorted(r11_own)}")
    print(f"standing (no group in either round): {len(standing)} {sorted(standing)}")
    print(f"round 12's (open - round 11's own - standing): {len(r12)}")
    print(f"  of which the r12 intake (365 findings + 44 roll-ups): {len(r12 & intake_n)} of {len(intake_n)}")
    print(f"  of which handed and not intake: {len(r12 - intake_n)} {sorted(r12 - intake_n)}")
    print(f"AMBIGUOUS (held by a live R11 group and handed to round 12): {len(ambiguous)} {sorted(ambiguous)}")
    none = sorted(n for n in r12 if n not in owner and n not in decided)
    many = sorted(n for n in r12 if len(owner.get(n, [])) > 1)
    print(f"round-12 issues in no R12 group (decided issues excepted): {len(none)} {none}")
    print(f"round-12 issues in more than one R12 group: {len(many)} {many}")
    print(f"decided, closed with a recorded reason: {sorted(decided & r12)}")
    print(f"R12 group issues that are not open: {sorted(set(owner) - opened)}")
    return 1 if none or many else 0


if __name__ == "__main__":
    sys.exit(main())
