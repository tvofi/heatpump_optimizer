#!/usr/bin/env python3
"""D5 C1 harness (c3): comments that enumerate a shared test library's importers and omit one.

usage: python3 c1_importer_lists.py <tree-root> [--list]
Rule (enumerating the seams): a comment unit that names the importers of a
shared tests/ library -- tests/card_rig.mjs's header ("tests/X.mjs" names),
tests/closure.py's NOT_A_TEST note on "dom_stub.mjs", "card_rig.mjs" (the
"Node harnesses (...)" list) and its note on the throwaway-repository helper
("<a>.py, <b>.py and <c>.py import it, so an edit to it selects them").
Truth, executed against the tree:
  card_rig.mjs importers = tests/*.mjs whose source has `from "./card_rig.mjs"`;
  throwaway_git.py importers that an edit selects = tests/closures.json
  closures listing tests/throwaway_git.py.
Count key: one per (comment, importer) pair where the importer is not named.
Prints RESULT unnamed_importers=<n>.
"""
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / "tools" / "audit"))
import text_ledger as T  # noqa: E402
miss = []
rig_importers = sorted(p.name for p in (root / "tests").glob("*.mjs")
                       if 'from "./card_rig.mjs"' in p.read_text())
rig = T.units_of("tests/card_rig.mjs", T.read(root, "tests/card_rig.mjs"), "D5")[0][3]
head = rig.split("\n\n")[0] if "\n\n" in rig else rig
head = " ".join(head.replace("//", " ").split()).split("Issue #")[0]
named = set(re.findall(r"tests/([\w-]+\.mjs)", head))
miss += [("tests/card_rig.mjs:1", m) for m in rig_importers if m not in named]
for uid, line, kind, t in T.units_of("tests/closure.py", T.read(root, "tests/closure.py"), "D5"):
    s = " ".join(t.replace("#", " ").split())
    m = re.search(r"Node harnesses \(([^)]*)\)", s)
    if m:
        named = set(re.findall(r"[\w-]+\.mjs", m.group(1)))
        miss += [(f"tests/closure.py:{line}", x) for x in rig_importers if x not in named]
    m = re.search(r"((?:[\w-]+\.py,? )+(?:and [\w-]+\.py )?)import it, so an edit to it selects them", s)
    if m and "throwaway" in s:
        named = set(re.findall(r"[\w-]+\.py", m.group(1)))
        cl = json.loads((root / "tests/closures.json").read_text())["closures"]
        sel = sorted(Path(k).name for k, v in cl.items() if "tests/throwaway_git.py" in v)
        miss += [(f"tests/closure.py:{line}", x) for x in sel if x not in named]
if "--list" in sys.argv:
    for a, b in miss: print(f"{a}\tomits {b}")
print(f"RESULT unnamed_importers={len(miss)}")
