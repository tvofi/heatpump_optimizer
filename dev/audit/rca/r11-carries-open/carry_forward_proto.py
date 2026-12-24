#!/usr/bin/env python3
"""PROTOTYPE (local, tooling freeze): what postmerge would do with a merged
group's pending carries, instead of leaving the group `carries-open` in silence.

    python3 -I carry_forward_proto.py <roster.json> <group> <body.md> <merge-sha>

Run from the repository root (it imports tools/audit/seat/roster_lib and
postmerge). Per pending carry (roster_lib.pending_carries), in order:
  1. a body DISPOSED line (postmerge.derive_marks, unchanged) -> its mark;
  2. else the one live receivable group (roster_lib.carry_receivable, not the
     producer) whose `files` hold a path the carry text cites -> `moved <G>`;
  3. else OWED -- printed, never silent.
Prints one line per carry: MARK|FORWARD|OWED, then a TOTAL line. Exit 1 when
any carry is OWED (postmerge's OWED contract), else 0."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "tools/audit/seat")
import roster_lib as rl  # noqa: E402
import postmerge as pm  # noqa: E402

PATH = re.compile(r"[\w./-]+\.(?:py|json|md|sh|mjs|yml|yaml|txt)\b")


def owners(roster, producer, text):
    cited = {p.lstrip("./`") for p in PATH.findall(text)}
    out = set()
    for g in roster["groups"]:
        if g["group"] == producer or not rl.carry_receivable(g):
            continue
        files = set(g.get("files") or [])
        if any(c in files or any(f.endswith("/" + c) for f in files) for c in cited):
            out.add(g["group"])
    return cited, sorted(out)


def plan(roster, group, body, sha):
    g = rl.groups_of(roster)[group]
    ops, owed = pm.derive_marks(body, roster, group, sha)
    keys = []
    for o in ops:
        m = re.search(r"--match ('([^']*)'|(\S+))", o)
        keys.append(m.group(2) if m.group(2) is not None else m.group(3))
    rows = []
    for i in rl.pending_carries(g, {}):
        c = g["carry"][i]
        if any(k and k in c for k in keys):
            rows.append(("MARK", i, "body disposition line"))
            continue
        cited, own = owners(roster, group, c)
        if len(own) == 1:
            rows.append(("FORWARD", i, f"mark-carry {group} {i} moved {own[0]}"))
        else:
            rows.append(("OWED", i, f"{len(own)} live owner(s) {own[:4]} for cited {sorted(cited)[:3]}"))
    return rows, owed


def main():
    roster = json.load(open(sys.argv[1]))
    rows, owed = plan(roster, sys.argv[2], Path(sys.argv[3]).read_text(), sys.argv[4])
    for k, i, why in rows:
        print(f"{k} {sys.argv[2]} carry[{i}]: {why}")
    for o in owed:
        print(f"OWED mark: {o}")
    n = {k: sum(r[0] == k for r in rows) for k in ("MARK", "FORWARD", "OWED")}
    print(f"TOTAL {sys.argv[2]} pending={len(rows)} mark={n['MARK']} "
          f"forward={n['FORWARD']} owed={n['OWED']}")
    return 1 if (n["OWED"] or owed) else 0


if __name__ == "__main__":
    sys.exit(main())
