#!/usr/bin/env python3
"""Idle pairs: (production file, script) where tests/closures.json schedules the script for the file and the
script's whole run executes no line inside any function of that file (only its import, or nothing).
Metric: idle_pairs / scheduled pairs, over the recorded dynamic scripts; wall is provisional.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/m5_idle_pairs.py <work dir with cov/> <files.txt>
Null control: a file's pairs with scripts that do execute it are never idle, by the same test. Source-reading scripts are named apart."""
import json, os, sys, types
W, files = sys.argv[1], sorted(f for f in open(sys.argv[2]).read().split() if f.startswith("custom_components/heatpump_optimizer/") and f.endswith(".py"))
cl = json.load(open("tests/closures.json"))["closures"]; P = len("custom_components/heatpump_optimizer/")
READS = {"structure", "class_ratchet", "arch_score", "arch_score_head", "doc_claims", "deployment_shape", "layout", "ha_contract", "golden", "validate", "cycle_lane"}
def fl(co, d=0):
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            if c.co_flags & 1: yield from ({x[2] for x in c.co_lines() if x[2]} - {c.co_firstlineno},)
            yield from fl(c, d + 1)
F = {}
for f in files:
    ls = set()
    for s in fl(compile(open(f).read(), f, "exec")): ls |= s
    F[f] = {str(x) for x in ls}
sched = idle = 0; rows = {}
for s in sorted(cl):
    n = os.path.basename(s).rsplit(".", 1)[0]; p = f"{W}/cov/{n}.json"
    if n in READS or not s.endswith(".py") or not os.path.exists(p): continue
    c = json.load(open(p)); a = [f for f in files if f in cl[s] and F[f]]
    i = [f for f in a if not F[f] & set(c["cover"].get(f[P:], {}))]
    sched += len(a); idle += len(i); rows[s] = (len(a), len(i), round(sum(c["secs"])))
for s, r in sorted(rows.items(), key=lambda x: -x[1][1]): print(s, *r, sep="\t")
print(f"RESULT scheduled={sched} pairs\nRESULT idle={idle} pairs\nRESULT idle_share={idle / sched:.3f} ratio")
