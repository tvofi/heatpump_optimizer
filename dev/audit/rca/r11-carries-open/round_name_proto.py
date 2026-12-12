#!/usr/bin/env python3
"""PROTOTYPE (local, tooling freeze): the append-group refusal of a later
round's group id in round N's roster, with the owner-deferral exemption.

    python3 -I round_name_proto.py <roster ref>

Shadow run: every `roster_edit append-group <G>` commit on the round-11 roster
branch, judged by `round_name_why`. Prints REFUSED/ok per op and a TALLY."""
import re
import subprocess
import sys

sys.path.insert(0, "tools/audit/seat")
import roster_lib as rl  # noqa: E402

P = "dev/programme/rosters/wave-r11-groups.json"
#: An owner deferral the reason must cite: a dated owner ruling (RULINGS.md's form).
OWNER_DEFERRAL = re.compile(r"\btvofi 20\d\d-\d\d-\d\d\b.*\bdefer", re.I)


def round_name_why(gid, rel, reason=None):
    """Why `gid` may not be appended to the roster at `rel`, or None. A group
    named for a later round is invisible to this round's plan
    (roster_lib.next_round_groups), so naming it so defers its work; only an
    owner deferral may (no-deferral ruling; 2026-11-13 fold-in ruling)."""
    later, mine = rl.group_round(gid), rl.roster_round(rel)
    if later is None or later <= mine:
        return None
    if reason and OWNER_DEFERRAL.search(reason):
        return None
    return (f"{gid} names round {later} in round {mine}'s roster, which defers it out of "
            f"this round's plan; rename it R{mine}-{gid.split('-', 1)[1]}, or pass "
            "--reason citing the owner's dated deferral ruling")


subj = subprocess.run(["git", "log", "--format=%s", sys.argv[1], "--", P],
                      capture_output=True, text=True).stdout.splitlines()
ops = [s.split()[2] for s in subj if s.startswith("roster_edit append-group ")]
bad = 0
for gid in ops:
    why = round_name_why(gid, P)
    bad += why is not None
    print(("REFUSED " + why) if why else f"ok {gid}")
print("control: owner-cited reason passes:",
      round_name_why("R12-X", P, "tvofi 2026-11-18: the instrument-comment deferral to round 12") is None)
print(f"TALLY append-group ops={len(ops)} refused={bad}")
