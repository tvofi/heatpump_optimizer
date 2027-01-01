#!/usr/bin/env python3
"""V2 for D5-s2-67. Metric: text_ledger units of tests/features_actuation.py holding a sentence over 40 words, by the finder's own
splitter and limit, (raw) on the unit text as delivered and (stripped) with the comment markers `#` and the `noqa: XXXX` tags taken out.
Run from the tree root: python3 <this file>. Control: a planted 45-word comment and a 45-word one broken over `#` lines both count after stripping."""
import re, sys
from pathlib import Path
sys.path.insert(0, "tools/audit"); import text_ledger
SENT = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9`*\[(\"'])")
LOOSE = re.compile(r"(?<=[.!?])[\"')\]]*\s+")
strip = lambda t: " ".join(re.sub(r"(?:^|(?<=\s))#+:?(?=\s|$)", " ", re.sub(r"#?\s*noqa(?:: ?[A-Z]+\d+)?", " ", t)).split())
top = lambda t, rx: max((len(s.split()) for s in rx.split(t)), default=0)
units = [(u, n, k, " ".join(t.split())) for u, n, k, t in text_ledger.enumerate_units(Path("."), ["tests/features_actuation.py"], "D5")]
raw = [x for x in units if top(x[3], SENT) > 40]; left = [x for x in units if top(strip(x[3]), SENT) > 40]
for x in raw: print(x[1], "raw", top(x[3], SENT), "stripped", top(strip(x[3]), SENT), "hash tokens", x[3].split().count("#"))
print("still long:", [(n, top(strip(t), SENT)) for _, n, _, t in left])
for n, t in ((n, strip(t)) for _, n, _, t in left):
    for s in SENT.split(t):
        if len(s.split()) > 40: print("  ", n, len(s.split()), s[:600])
c = [strip("word " * 45 + "."), strip("# " + "word " * 20 + "# " + "word " * 25 + ".")]; print("control", [top(x, SENT) for x in c])
print(f"RESULT units={len(units)}\nRESULT raw={len(raw)} units\nRESULT stripped={len(left)} units\nRESULT stripped_loose={sum(top(strip(x[3]), LOOSE) > 40 for x in units)} units")
