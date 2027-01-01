#!/usr/bin/env python3
"""Which cells of `enumerate.py d12-cells --pairs` the coordinator sweep drew, from its result lines (D12.M3, D12.M5).

Metric: level and pair cells carried by a house whose cycles broke no invariant, over the enumerator's lines.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/coverage.py houses_result.jsonl
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact. Perturbation: drop a result line; the pair count falls.
"""
import collections, itertools, json, subprocess, sys
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
H = ch.load_houses()
res = [json.loads(l) for l in open(sys.argv[1])]
ok = {r["i"] for r in res if not r["bad"]}
cells = subprocess.run([sys.executable, "-I", "tools/audit/enumerate.py", "d12-cells", "--pairs"], capture_output=True, text=True).stdout.splitlines()
cells = [c.split("\t")[0] for c in cells]
got = set()
for i in ok:
    row = {**H["rows"][i], "grid_fee_mode": H["configs"][i].get("grid_fee_mode", "none")}
    its = sorted((a, str(x)) for a, x in row.items())
    got |= {f"level {a}={x}" for a, x in its} | {f"pair {a}={x} & {b}={y}" for (a, x), (b, y) in itertools.combinations(its, 2)}
lv = [c for c in cells if c.startswith("level ")]; pr = [c for c in cells if c.startswith("pair ")]
print(f"RESULT universe={len(cells)} count\nRESULT houses_run={len(res)} count\nRESULT houses_broken={len(res) - len(ok)} count")
print(f"RESULT coordinator_levels={sum(c in got for c in lv)} of {len(lv)}\nRESULT coordinator_pairs={sum(c in got for c in pr)} of {len(pr)}")
print("levels not drawn", [c for c in lv if c not in got])
print("pairs not drawn, by axis", collections.Counter(p.split()[1].split("=")[0] + " & " + p.split(" & ")[1].split("=")[0] for p in pr if p not in got).most_common(12))
print(f"RESULT entity_reads={sum(r.get('entity_reads', 0) for r in res)} count\nRESULT budgeted_houses={sum(bool(r.get('budgeted')) for r in res)} count")
print(f"RESULT boosts={sum(len(r.get('boost', [])) for r in res)} count\nRESULT mode_runs={sum(len(r.get('modes', {})) for r in res)} count")
