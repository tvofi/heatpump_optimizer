#!/usr/bin/env python3
"""D5 C1 harness (c3): two comments in tests/card_drift.mjs that the card and its history contradict.

usage: python3 c1_card_drift.py <tree-root> [--list]     (<tree-root> must be a git checkout)
 A. "The shared-step pattern ids count up per render, process-wide." (the
    comment on resetSide's `s.Card._sharedPatternSeq = 0`): true only if the
    shipped card keeps a process-wide counter named _sharedPatternSeq. Checked
    on the card source: false when it has no _sharedPatternSeq and resets an
    instance `this._patternSeq = 0` (per card, per render).
 B. "`layoutEditor` since v<X>": the release that introduced the name is the
    first after VERSION at the parent of the oldest commit whose card source
    contains `this.layoutEditor` (git log -S, --reverse). False when X is not
    newer than that parent's VERSION.
Count key: one per contradicted statement. Prints RESULT false_statements=<n>.
"""
import re, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1])
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
drift = (root / "tests/card_drift.mjs").read_text()
card = (root / CARD).read_text()
bad = []
if re.search(r"pattern ids count up per render, process-wide", drift):
    if "_sharedPatternSeq" not in card and re.search(r"this\._patternSeq = 0", card):
        bad.append(("A", "card has no _sharedPatternSeq; this._patternSeq resets per instance per render"))
m = re.search(r"`layoutEditor` since v(\d+)\.(\d+)\.(\d+)", drift)
if m:
    claimed = tuple(map(int, m.groups()))
    shas = subprocess.run(["git", "-C", str(root), "log", "--reverse", "--format=%H",
                           "-S", "this.layoutEditor", "--", CARD],
                          capture_output=True, text=True, check=True).stdout.split()
    if shas:
        v = subprocess.run(["git", "-C", str(root), "show", f"{shas[0]}~1:VERSION"],
                           capture_output=True, text=True, check=True).stdout.strip()
        before = tuple(map(int, v.split(".")))
        if claimed <= before:
            bad.append(("B", f"claims v{'.'.join(m.groups())}; name introduced by {shas[0][:10]}, VERSION at its parent {v}"))
if "--list" in sys.argv:
    for b in bad: print("\t".join(b))
print(f"RESULT false_statements={len(bad)}")
