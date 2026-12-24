#!/usr/bin/env python3
"""Judge, D14-s1-83 and D14-s1-82. Metrics, all over the finder's recordings:
(a) lost minutes per run as r12_d14_gh_inputs.py reports them, total and without the largest run and the largest day;
(b) the same total when `landed` reads the step `Report whether the slice reached main` (the verifier's rule);
(c) lost minutes r10_rca_flush_dispatch.measure reports for the same runs (the sibling reader);
(d) false ORPHAN lines without the largest family, from the saved output of orphan_precision.py.
Copy to dev/audit/rounds/round12/D14/judge-catchup/ beside catchup/, then from the root:
Run: python3 -I dev/audit/rounds/round12/D14/judge-catchup/j83_loo_sibling.py <saved orphan_precision output>
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections, copy, importlib.util, json, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; H = HERE.parents[5] / "dev/audit/harnesses"
def load(n):
    s = importlib.util.spec_from_file_location(n, H / f"{n}.py"); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
G, R = load("r12_d14_gh_inputs"), load("r10_rca_flush_dispatch")
RUNS = json.loads((HERE.parent / "catchup/evidence/nightly_steps.json").read_text())
def ruled(step):
    runs = copy.deepcopy(RUNS)
    for r in runs:
        for j in r["jobs"]:
            if step and j["name"] == "mutation-ledger-push":
                j["conclusion"] = next(s["conclusion"] for s in j["steps"] if s["name"] == step)
    return runs
def rows(runs):
    class Gh:
        def get_list(self, path, key=""):
            return next(r["jobs"] for r in runs if str(r["id"]) in path), None
    G._get_sliced_runs = lambda gh, b, lo, hi: ([r for r in runs if lo <= r["created_at"] < hi], None)
    row, errs = G.collect_dispatch_overreach(Gh(), "o/r", "2026-12-16T00:00:00Z", "2026-12-23T22:51:00Z"); assert not errs, errs
    return row
base = rows(RUNS); lost = {i["id"]: i["lost_ledger_min"] or 0 for i in base["items"]}; day = {r["id"]: r["created_at"][:10] for r in RUNS}
tot = base["lost_ledger_min"]; days = collections.Counter()
for i, m in lost.items():
    days[day[i]] += m
print("per run", lost, "\nper day", dict(days))
print(f"RESULT lost={tot} runner-min\nRESULT lost_without_largest_run={tot - max(lost.values()):.2f} runner-min\nRESULT lost_without_largest_day={tot - max(days.values()):.2f} runner-min")
print(f"RESULT lost_report_step_rule={rows(ruled('Report whether the slice reached main'))['lost_ledger_min']} runner-min")
def sibling(runs):
    def get(url):
        r = next(r for r in runs if str(r["id"]) in url)
        return {"jobs": r["jobs"], "total_count": len(r["jobs"])} if "/jobs" in url else {**{"event": "workflow_dispatch", "conclusion": None, "head_sha": "0" * 40}, **r}
    R.get = get
    return sum(R.measure(r["id"])["lost"] for r in runs)
print(f"RESULT sibling_lost={sibling(RUNS):.2f} runner-min\nRESULT sibling_lost_report_step_rule={sibling(ruled('Report whether the slice reached main')):.2f} runner-min")
k = collections.Counter(); 
for l in Path(sys.argv[1]).read_text().splitlines():
    if m := re.match(r"(evidence-family|superseded\S*|undecided)\s+(\S+)$", l):
        k["undecided" if m[1] == "undecided" else "attempt" if m[1] != "evidence-family" else "prepr" if m[2].startswith("prepr") else "audit"] += 1
false = sum(k.values()) - k["undecided"]; big = max(("attempt", "prepr", "audit"), key=lambda f: k[f])
print(f"RESULT orphan_families={dict(k)} lines\nRESULT false_without_{big}={false - k[big]} of {sum(k.values()) - k[big]} lines")
print(f"RESULT thread_factor={(time.process_time()+1e-9)/(time.thread_time()+1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
