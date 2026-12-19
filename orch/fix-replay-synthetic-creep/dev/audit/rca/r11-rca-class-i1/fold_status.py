#!/usr/bin/env python3
"""Each D3 wave survivor's mutation-ledger state at one tree.

    git show e8aefbb452:dev/audit/rounds/round11/PLAN/D3-FOLD.json > fold.json
    python3 dev/audit/rca/r11-rca-class-i1/fold_status.py fold.json TREE [ROWS_OUT.json]

TREE is a checkout (the wave baseline 92d38ecb64, or origin/main). Its own
tests/mutation_table.py builds the deterministic inventory and reads its
ledger; a fold row matches an inventory site by (file basename, stripped old
text, stripped mutant text), narrowed to the row's enclosing function when
the anchor names it. Each row is then `unpinned`, `killed_by:<script>`,
`triage:<verdict>`, `ambiguous` (two matching sites disagree) or
`not-generated` (no operator generates that mutant at TREE: the line is gone
or changed). Prints the counts, and the unpinned stock at TREE.
"""
from __future__ import annotations

import collections
import json
import os
import sys


def main() -> int:
    fold = json.load(open(sys.argv[1]))
    tree = os.path.abspath(sys.argv[2])
    out = sys.argv[3] if len(sys.argv) > 3 else None
    sys.path.insert(0, os.path.join(tree, "tests"))
    os.chdir(tree)
    import mutation_table as m  # the tree's own copy

    inv = m.inventory()
    disp = m.dispositions(m.load_budgets())

    def scope(anchor: str) -> str:
        return anchor.split(":", 1)[1].rsplit(" ", 2)[0]

    by = collections.defaultdict(list)
    for s in inv:
        by[(s["file"].split("/")[-1], s["old"].strip(), s["new"].strip())].append(s)
    stock = m.unpinned_sites(m.load_budgets(), inv)
    print(f"TREE inventory={len(inv)} unpinned={len(stock)}")
    counts = collections.Counter()
    rows = []
    for group, g in fold["groups"].items():
        for f in g["findings"]:
            old, _, new = f["patch"].partition(" -> ")
            cands = by.get((f["file"], old.strip(), new.strip()), [])
            cands = [s for s in cands if scope(s["anchor"]) == f["fn"]] or cands
            if not cands:
                st = "not-generated"
            else:
                states = set()
                for s in cands:
                    e = disp.get(s["anchor"])
                    if not m.disposition_matches(e, s):
                        states.add("unpinned")
                    elif "killed_by" in e:
                        states.add(f"killed_by:{e['killed_by']}")
                    else:
                        states.add(f"triage:{e['verdict']}")
                st = states.pop() if len(states) == 1 else "ambiguous"
            counts[st] += 1
            rows.append(dict(id=f["id"], g=group, kind=f["gap_kind"],
                             file=f["file"], fn=f["fn"], patch=f["patch"], st=st))
    for k, v in sorted(counts.items()):
        print(f"FOLD {k}={v}")
    print(f"FOLD total={sum(counts.values())}")
    if out:
        json.dump(rows, open(out, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
