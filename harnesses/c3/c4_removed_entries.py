#!/usr/bin/env python3
"""D5 C4 harness (c3): tests/closure.py comment units that recount entries no longer on the list they sit in.

usage: python3 c4_removed_entries.py <tree-root> [--list]
A unit counts when (1) its first sentence says a file "was here" / "were listed
here" / "sat here" (history of a former INERT entry), and (2) every file it names
with a recognised extension (yml/yaml/py/md/mjs) that it says left the list is,
executed against closure.is_inert(), NOT inert at the baseline -- so the unit
documents an absent entry and carries no constraint on the entries around it.
Count key: one per such unit. Prints RESULT history_units=<n>.
"""
import re, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / "tools" / "audit"))
sys.path.insert(0, str(root / "tests"))
import text_ledger as T  # noqa: E402
import closure  # noqa: E402
hits = []
for uid, line, kind, t in T.units_of("tests/closure.py", T.read(root, "tests/closure.py"), "D5"):
    if kind != "comment":
        continue
    s = " ".join(t.replace("#", " ").split())
    first = re.split(r"(?<=[.!?])\s+", s)[0]
    if not re.search(r"\b(was here|were listed here|sat here)\b", first):
        continue
    names = re.findall(r"(?:\.github/workflows/|tests/|dev/[\w/]*)?[\w.-]+\.(?:ya?ml|py|md|mjs)\b", first)
    paths = []
    for nm in names:
        if "/" not in nm and nm.endswith((".yml", ".yaml")):
            nm = ".github/workflows/" + nm
        paths.append(nm)
    if paths and not any(closure.is_inert(p) for p in paths):
        hits.append((line, ", ".join(paths), first[:80]))
if "--list" in sys.argv:
    for h in hits: print("L%s\t%s\t%s" % h)
print(f"RESULT history_units={len(hits)}")
