#!/usr/bin/env python3
"""A07 (D5, C4): comment/docstring units in tests/features.py lines 1-26775 whose
sentences are mostly history (who measured, which round, what the code used to do).

Run from the repo root: python3 <this> --root .
Key: a sentence is history when it matches HIST (past-tense recounting markers:
"used to", "was/were ... (before|until|at the merge base)", "round N", "fix review",
"at the merge base", "measured", "originally", "first version", "PR #", "this branch")
and carries no reason marker (because/so/must/cannot/never/only/:). A unit counts when
it has >= 3 sentences and history sentences are more than half of them.
RESULT history_dominated_units=<count>  RESULT units=<count>
"""
import argparse, re, sys
from pathlib import Path

HIST = re.compile(r"\b(used to|originally|first version|at the merge base|merge base|fix review|round[- ]\d|"
                  r"R\d+-|measured|this branch|was labelled|were (?:green|red)|went red|survived|"
                  r"PR #\d+|merged|landed|re-recorded|before (?:#|this|the fix|v\d))", re.I)
REASON = re.compile(r"\b(because|so that|so |must|cannot|never|only|otherwise|or the|or a|which is why)\b", re.I)
ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
ap.add_argument("--last-line", type=int, default=26775)
ap.add_argument("--show", type=int, default=0)
a = ap.parse_args()
root = Path(a.root)
sys.path.insert(0, str(root / "tools/audit"))
import text_ledger as tl  # noqa: E402

units = [u for u in tl.units_of("tests/features.py", (root / "tests/features.py").read_text(), "D5")
         if 0 < u[1] <= a.last_line]
hits = []
for uid, line, kind, body in units:
    t = " ".join(re.sub(r"^\s*#:?\s?", "", l) for l in body.split("\n"))
    t = re.sub(r"[-=]{3,}", " ", t)
    sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(`\"'])", " ".join(t.split())) if len(s.split()) > 2]
    if len(sents) < 3:
        continue
    h = [s for s in sents if HIST.search(s) and not REASON.search(s)]
    if len(h) * 2 > len(sents):
        hits.append((line, len(h), len(sents)))
for x in hits[: a.show]:
    print("  L%d history %d of %d sentences" % x)
print(f"RESULT units={len(units)}")
print(f"RESULT history_dominated_units={len(hits)}")
