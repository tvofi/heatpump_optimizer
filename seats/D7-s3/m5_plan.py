#!/usr/bin/env python3
"""D7.M5: which test chunk drives each function's deletion next: the cheapest chunk entering it not tried yet.

COMMAND  python3 dev/audit/rounds/round13/D7/s3/m5_plan.py TRACEDIR RESULTS_GLOB PLAN.json [--max-s 60] [--k 1]
         python3 .../m5_plan.py TRACEDIR RESULTS_GLOB report     (prints the RESULT lines of table M5)
METRIC   functions entered by some test chunk whose deletion no driven chunk notices.   EXPECTED REPORT.md, table M5
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import ast, collections, glob, json, os, sys
T, RG, OUT = sys.argv[1:4]
opt = lambda n, d: float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
enter = collections.defaultdict(list); secs = {}
P = "custom_components/heatpump_optimizer/"; every, triv = {}, set()
for f in sorted(glob.glob(P + "*.py")):
    m = os.path.basename(f)
    for n in ast.walk(ast.parse(open(f, encoding="utf-8").read())):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            line = min([n.lineno] + [d.lineno for d in n.decorator_list]); every["%s:%d" % (m, line)] = n.name
for f in glob.glob(os.path.join(T, "*.py.json")):
    s = os.path.basename(f)[:-5]
    for c, r in json.load(open(f)).items():
        secs[(s, c)] = r["s"]
        if r["crash"]: continue
        for fn in r["fns"]:
            if ":".join(fn.split(":")[:2]) in every and not fn.split(":", 2)[2].rsplit(".", 1)[-1].startswith(("<", "__annotate__")): enter[fn].append((r["s"], s, c))
tried = collections.defaultdict(dict); null = []
for f in glob.glob(RG):
    for l in open(f):
        r = json.loads(l)
        if r["target"].startswith("NULL"): null.append(r)
        else: tried[r["target"]][(r["script"], r["chunk"], r["to_end"])] = r["verdict"]
pinned = {t for t, v in tried.items() if "pinned" in v.values() and t in enter}
short = lambda t: ":".join(t.split(":")[:2])
if OUT == "report":
    byk = {short(t) for t in enter}; pk = {short(t) for t in pinned}
    mods = sorted({k.split(":")[0] for k in every})
    left = sorted(t for t in enter if t not in pinned)
    for t in left: print("UNPINNED %s entered by %d chunks, driven %d, cheapest undriven %s" % (t, len(enter[t]), len(tried[t]), next(("%.1fs %s" % (a[0], a[1]) for a in sorted(enter[t]) if (a[1], a[2], False) not in tried[t]), "none")))
    for k in sorted(set(every) - byk): print("NEVER-ENTERED %s:%s" % (k, every[k]))
    print("modules with no pinned function:", [m for m in mods if not any(k.startswith(m + ":") for k in pk)])
    print("modules holding no function:", sorted({os.path.basename(f) for f in glob.glob(P + "*.py")} - set(mods))); print("RESULT modules=%d count" % len(glob.glob(P + "*.py"))); print("RESULT modules_without_a_pinning_test=%d count" % sum(not any(k.startswith(m + ":") for k in pk) for m in mods))
    print("RESULT functions=%d count" % len(every)); print("RESULT entered=%d count" % len(byk & set(every)))
    print("RESULT pinned=%d count" % len(pk & set(every))); print("RESULT entered_not_pinned=%d count" % len(left))
    print("RESULT null_children=%d count" % len(null)); print("RESULT null_not_green=%d count" % sum(r["verdict"] != "green" for r in null))
else:
    plan = collections.defaultdict(lambda: collections.defaultdict(list)); cost = 0; cap = opt("--max-s", 60); n = 0
    for t, w in enter.items():
        if t in pinned: continue
        todo = [x for x in sorted(w) if (x[1], x[2], False) not in tried[t] and x[0] <= cap][:int(opt("--k", 1))]
        for s, sc, c in todo: plan[sc][c].append(t); cost += s; n += 1
    for sc in plan:
        for c in plan[sc]: plan[sc][c].insert(0, "NULL:0"); cost += secs[(sc, c)]
    json.dump(plan, open(OUT, "w"))
    print("planned %d deletions, %.0f chunk-seconds, by script %s" % (n, cost, {s: sum(map(len, p.values())) for s, p in plan.items()}))
