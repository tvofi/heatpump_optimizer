#!/usr/bin/env python3
"""D7.M5, item C1: how the functions the round before left open stand now.  COMMAND python3 .../m5_carried.py OLD_DIR TRACEDIR RESULTS_GLOB
METRIC   carried functions still at the baseline, by verdict (pinned / entered but not pinned / entered by no script / gone).
EXPECTED REPORT.md, table M5.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"""
import ast, collections, glob, json, os, sys
old, T, RG = sys.argv[1:4]; P = "custom_components/heatpump_optimizer/"; have = collections.defaultdict(set)
def walk(n, q, m):
    for c in ast.iter_child_nodes(n):
        k = isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)); qq = q + [c.name] if k else q
        if k: have[m].add(".".join(qq))
        walk(c, qq, m)
for f in glob.glob(P + "*.py"): walk(ast.parse(open(f, encoding="utf-8").read()), [], os.path.basename(f))
key = lambda t: (t.split(":", 2)[0], t.split(":", 2)[2].replace(".<locals>", ""))
ent = {key(x) for f in glob.glob(T + "/*.py.json") for r in json.load(open(f)).values() for x in r["fns"]}
pin = {key(r["target"]) for f in glob.glob(RG) for r in map(json.loads, open(f)) if r["verdict"] == "pinned" and r["target"][:4] != "NULL"}
c = collections.Counter(); groups = set()
for f in ("m5_mutants.json", "m5_c2_mutants.json"):
    d = json.load(open(os.path.join(old, f)))
    for k, r in d.items():
        if f.startswith("m5_c2") or r["verdict"] != "pinned":
            m, q = key(k); q = q.replace("<locals>.", "")
            s = "gone" if q not in have[m] else "pinned" if (m, q) in pin else "entered, not pinned" if (m, q) in ent else "entered by no script"
            c[s] += 1; groups.add(m)
            if s not in ("pinned", "gone"): print("OPEN %s:%s %s" % (m, q, s))
for k, v in c.items(): print("CELL %s %d" % (k, v))
print("RESULT carried=%d count" % sum(c.values())); print("RESULT carried_pinned=%d count" % c["pinned"])
print("RESULT carried_open=%d count" % (c["entered, not pinned"] + c["entered by no script"])); print("RESULT load1=%.2f load" % os.getloadavg()[0])
