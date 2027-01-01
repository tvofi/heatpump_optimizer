#!/usr/bin/env python3
"""`file.py:NNN` citations in a seat's comment units that the cited file cannot hold.

Metric: comment or docstring units citing `<file>:<line>` where <line> is past the end of every tracked file of that name.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/linecite.py <dump.jsonl> [--file tests/guard_pins.py] [--list]
        (the dump: dump.py --seat D5-s10 --dim D5; key: the unit's own text against the live files)
Hooks:  tools/audit/text_ledger.py:units_of (through dump.py) and the cited modules' real length.
Perturbation: --perturb drops the line number from each dead citation in memory (the symbol stays): the count goes to zero.
"""
import argparse, collections, json, os, re
ap = argparse.ArgumentParser(); ap.add_argument("dump"); ap.add_argument("--file"); ap.add_argument("--list", action="store_true"); ap.add_argument("--perturb", action="store_true")
a = ap.parse_args()
by = collections.defaultdict(list)
for d, ds, fs in os.walk("."):
    ds[:] = [x for x in ds if x not in (".git", "node_modules") and not (d == "./dev/audit" and x == "rounds")]
    for f in fs:
        if re.search(r"\.(py|mjs|js|sh|md|json|ya?ml)$", f): by[f].append(os.path.join(d, f)[2:])
n = {}
def length(p):
    if p not in n: n[p] = open(p, encoding="utf-8", errors="replace").read().count("\n") + 1
    return n[p]
CITE = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)*[\w-]+\.(?:py|mjs|js|sh))(:| L| line )(\d+)(?:\s*-\s*(\d+))?")
units = cites = bad = 0; per = collections.Counter(); badc = 0; where = collections.Counter()
for l in open(a.dump):
    u = json.loads(l)
    if a.file and u["file"] != a.file: continue
    dead = []
    for m in CITE.finditer(u["text"]):
        base = m[1].rsplit("/", 1)[-1]; c = [p for p in by.get(base, []) if p.endswith(m[1])] or by.get(base, [])
        if not c: continue
        cites += 1
        if int(m[4] or m[3]) > max(map(length, c)): dead.append(f"{m[1]}:{m[3]} (ends at {max(map(length, c))})")
    if a.perturb: dead = []  if not dead else [d for d in dead if CITE.search(CITE.sub(r"\1", u["text"]))]
    if dead:
        bad += 1; badc += len(dead); per[u["file"]] += 1
        for d in dead: where[d.split(":")[0]] += 1
        if a.list: print("  ", u["file"], u["at"], "; ".join(dead))
print(f"RESULT line_citations={cites} citations"); print(f"RESULT past_end_citations={badc} citations"); print(f"RESULT past_end_units={bad} units")
for f, c in per.most_common(): print("  per file", f, c)
for f, c in where.most_common(): print("  cited", f, c)
