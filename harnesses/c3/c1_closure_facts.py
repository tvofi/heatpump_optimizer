#!/usr/bin/env python3
"""D5 C1 harness (c3): comments in tests/closure.py that the baseline tree contradicts.

usage: python3 c1_closure_facts.py <tree-root> [--list]
Four executed checks, each keyed on code or on the committed table, never on
another comment:
 A. module docstring "card's JavaScript reaches <word>": the number of
    tests/closures.json closures listing the card source must equal <word>.
 B. module docstring "optimizer reaches <a> of <b>": closures listing
    optimizer.py must equal <a>, and the closure count <b>.
 C. each comment unit naming `_is_header_corpus` with a part count
    "(five)"/"five parts": the count must equal the len(parts) == N literal in
    _is_header_corpus's body.
 D. each comment unit saying a file is kept INERT by "the `tools/audit/`
    prefix" while it names a dora_cfr.py/codeowners_gap.py whose INERT_EXCEPT
    entry is not under tools/audit/ (and "artifact is under the `.claude/`
    prefix" for cfr_exclusions.json, likewise).
Count key: one per contradicted statement. Prints RESULT false_statements=<n>.
"""
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / "tools" / "audit"))
import text_ledger as T  # noqa: E402
src = (root / "tests/closure.py").read_text()
units = T.units_of("tests/closure.py", src, "D5")
cl = json.loads((root / "tests/closures.json").read_text())["closures"]
W = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
def num(s):
    return int(s) if s.isdigit() else W.get(s.lower(), -1)
bad = []
doc = units[0][3] if units and units[0][2] == "docstring" else ""
d1 = " ".join(doc.split())
m = re.search(r"card's JavaScript reaches (\w+)", d1)
card = sum(1 for v in cl.values() if "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js" in v)
if m and num(m.group(1)) != card:
    bad.append(("A", f"claims {m.group(1)}, closures.json reads {card}"))
m = re.search(r"optimizer reaches (\w+) of (\w+)", d1)
opt = sum(1 for v in cl.values() if "custom_components/heatpump_optimizer/optimizer.py" in v)
if m and (num(m.group(1)) != opt or num(m.group(2)) != len(cl)):
    bad.append(("B", f"claims {m.group(1)} of {m.group(2)}, closures.json reads {opt} of {len(cl)}"))
body = re.search(r"def _is_header_corpus\(.*?\n(?=\ndef |\n\n\n)", src, re.S).group(0)
parts_n = int(re.search(r"len\(parts\) == (\d+)", body).group(1))
inert_except = re.search(r"\nINERT_EXCEPT = \((.*?)\n\)", src, re.S).group(1)
entries = re.findall(r'"([^"]+)"', inert_except)
for uid, line, kind, t in units:
    if kind != "comment":
        continue
    s = " ".join(t.replace("#", " ").split())
    for mm in re.finditer(r"`?_is_header_corpus`? \((\w+)(?: parts)?\)", s):
        if num(mm.group(1)) not in (-1, parts_n):
            bad.append(("C", f"L{line}: says {mm.group(1)}, code has len(parts) == {parts_n}"))
    if re.search(r"`?tools/audit/`? prefix (still keeps|kept) it INERT", s):
        for name in ("dora_cfr.py", "codeowners_gap.py"):
            if name in s:
                e = [x for x in entries if x.endswith("/" + name)]
                if e and not e[0].startswith("tools/audit/"):
                    bad.append(("D", f"L{line}: {name} is {e[0]}, not under tools/audit/"))
    if "artifact is under the `.claude/` prefix" in s:
        e = [x for x in entries if x.endswith("cfr_exclusions.json")]
        if e and not e[0].startswith(".claude/"):
            bad.append(("D", f"L{line}: cfr_exclusions.json is {e[0]}, not under .claude/"))
if "--list" in sys.argv:
    for b in bad: print("\t".join(b))
print(f"RESULT false_statements={len(bad)}")
