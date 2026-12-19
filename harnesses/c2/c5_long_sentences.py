#!/usr/bin/env python3
"""D5 C5 harness (finder c2): comment units holding a sentence over 40 words.

Usage: python3 c5_long_sentences.py <tree-root> [--list]
Universe: the D5 comment units of the files in files.txt beside this script
(chunk2: 197 files under dev/audit/harnesses/, docs/img/ and tests/).
Measure: the tree's own C5 instrument, tests/comment_ratchet.py `long_units`
(text_ledger units, markers stripped, paragraphs split at blank/rule/list
lines, a unit is long when a sentence has more than 40 words). Key: one count
per long unit. `in_scope` is the ratchet's own SCOPE test; the split says how
many long units sit where the ratchet never looks.
Prints per-file counts, then
  RESULT units_over_40=<n>  RESULT units_over_40_outside_ratchet=<n>
  RESULT files_over_40=<n>
"""
import sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "tests"))
sys.argv = sys.argv[:1] + [a for a in sys.argv[2:]]
import comment_ratchet as CR  # noqa: E402
files = [l.strip() for l in open(Path(__file__).with_name("files.txt")) if l.strip()]
units = outside = hit = 0
for f in files:
    text = (root / f).read_text(encoding="utf-8")
    rows = CR.long_units(f, text)
    if not rows:
        continue
    hit += 1
    units += len(rows)
    if not CR.in_scope(f):
        outside += len(rows)
    print(f"FILE {f} long_units={len(rows)} in_ratchet_scope={int(CR.in_scope(f))}")
    if "--list" in sys.argv:
        for line, words in rows:
            print(f"   line {line}: {words} ...")
print(f"RESULT units_over_40={units}")
print(f"RESULT units_over_40_outside_ratchet={outside}")
print(f"RESULT files_over_40={hit}")
