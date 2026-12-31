#!/usr/bin/env python3
"""M5 resource table: per script wall (provisional), checks, checks per second, heavy units; and, over the
seat's sites, how many scripts execute each site's line against how many scripts its file closure schedules.
Metric: over_approx = 1 - (site,script) pairs whose line the script executes / pairs whose file is in the script's closure.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/m5_table.py <work dir>
Hooks: production lines executed, from forkmut.py's recordings; tests/closures.json. Perturbation: add a script to a
file's closure in tests/closures.json -> over_approx rises. Baseline 9b111749; Linux 4 cores."""
import collections, json, os, sys
W = sys.argv[1]; cl = json.load(open("tests/closures.json"))["closures"]; M = json.load(open(f"{W}/mutants.json"))
cc = json.load(open("tests/case_closures.json"))["scripts"]; P = len("custom_components/heatpump_optimizer/")
cov = {}
print("script\twall_s(prov)\trecorded_case_s\tchecks\tchecks/s\tunits>10s\tshare_of_wall_in_units>10s")
for s in sorted(cl):
    f = f"{W}/cov/{os.path.basename(s)[:-3]}.json"
    if s.endswith(".py") and os.path.exists(f):
        c = cov[s] = json.load(open(f)); t = sum(c["secs"]) or 1e-9; h = [x for x in c["secs"] if x > 10]
        r = cc.get(s); r = round(sum(v.get("seconds", 0) for v in r["spans"].values())) if r else ""
        print(s, round(t, 1), r, c["checks"], round((c["checks"] or 0) / t, 1), len(h), round(sum(h) / t, 2), sep="\t")
pairs = hit = 0; per = {s: [0, 0] for s in cov}; n = collections.Counter()
for m in M:
    k = 0
    for s, c in cov.items():
        if m["file"] in cl[s]:
            r = str(m["probe"]) in c["cover"].get(m["file"][P:], {}); per[s][0] += 1; per[s][1] += r; k += r
    n[min(k, 10)] += 1
pairs, hit = sum(a for a, _ in per.values()), sum(b for _, b in per.values())
for s, (a, b) in sorted(per.items(), key=lambda x: x[1][0] - x[1][1], reverse=True): print("reach", s, f"scheduled={a} executed={b}")
print("sites by number of executing scripts (10=10+):", dict(sorted(n.items())))
print(f"RESULT scheduled_pairs={pairs}\nRESULT executed_pairs={hit}\nRESULT over_approx={1 - hit / pairs:.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f}")
