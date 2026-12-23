# C5, lenient-to-the-text splitter: also ends a sentence at ':' ';', a blank comment line and a list item (lower bound).
import sys, re
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root/"tools/audit")); import text_ledger as T
for f in ("tests/entities.py", "tests/nightly_ha.py", "tests/plants.py"):
    n = 0
    for uid, line, kind, t in T.units_of(f, (root/f).read_text(), "D5"):
        t = re.sub(r"(?m)^[ \t]*#:?[ \t]?", "", t)
        parts = re.split(r"(?<=[.!?:;])[\"')\]`]*\s+|\n\s*\n|\n\s*(?=[-*] |\d+[.)] |===)|\s--\s", t)
        n += any(len([w for w in s.split() if re.search(r"\w", w)]) > 40 for s in parts)
    print(f, "units with a >40-word sentence (also split at dashes):", n)
