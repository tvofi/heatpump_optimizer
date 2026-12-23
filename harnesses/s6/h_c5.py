#!/usr/bin/env python3
"""D5-s6 own C5 splitter: unit set from text_ledger, sentence rules here. usage: python3 out/h_c5.py TREE_ROOT
A sentence ends at . ! ? followed by space + non-lowercase; blank lines, list markers, command lines and lines
indented 4+ past the unit body (usage/tables) break it. A second figure also ends sentences at ';'."""
import sys, re, textwrap
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True
sys.path.insert(0, str(root/"tools/audit"))
import text_ledger as T
FILES = ["tools/audit/carry_audit.py","tools/audit/check_scopes.py","tools/audit/seat/plan_page.py","tools/audit/seat/plan_phases.py","tools/audit/seat/roster_lib.py","tools/ci/shards.py","tools/merge/ledger_merge.py"]
def sentences(text, semi):
    lines = [re.sub(r"^\s*#+:? ?", "", l) if l.lstrip().startswith("#") else l for l in text.strip().strip('"').splitlines()]
    body = textwrap.dedent("\n".join(lines[1:])).splitlines()
    paras, cur = [], []
    for l in lines[:1] + body:
        cmd = re.match(r"\s*(python3|bash|node) ", l)
        if not l.strip() or l.startswith("    ") or cmd or re.match(r"\s*([-*]|\d+\.) ", l):
            paras.append(cur); cur = []
        if l.strip() and not l.startswith("    ") and not cmd: cur.append(l.strip())
    paras.append(cur)
    end = r"(?<=[.!?;])\s+(?![a-z])" if semi else r"(?<=[.!?])\s+(?![a-z])"
    return [len(s.split()) for p in paras for s in re.split(end, " ".join(p)) if s]
tot = {False: 0, True: 0}
for f in FILES:
    r = {semi: sum(any(n > 40 for n in sentences(t, semi)) for *_, t in T.units_of(f, (root/f).read_text(), "D5")) for semi in (False, True)}
    for k in r: tot[k] += r[k]
    print(f, "over40", r[False], "with_semicolon_split", r[True])
print("TOTAL over40", tot[False], "with_semicolon_split", tot[True])
