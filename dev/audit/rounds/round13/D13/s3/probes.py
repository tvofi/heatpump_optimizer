#!/usr/bin/env python3
"""D13.M5 / round 13 -- what the three surfaces of governance_cost.py leave out, and gate at the merge.

METRIC: commits past the 250 a pull request's listing holds, and those with a workflow run;
seconds at ci.yml heads no listing holds (replaced by a force-push), split by whether the
branch merged; seconds at merged heads started after mergedAt; the last gate completed by mergedAt.
KEY: the delivered check run. HOOKS: governance_cost.executions/seconds/dur.
COMMAND (repo root; ciwindow.py first; the replaced heads are read on the first run):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/probes.py
PERTURBATION: D11_WINDOW_END one day earlier lowers every count. EXPECTED: REPORT.md.
BASELINE 9b111749ab. MACHINE: any, no CPU claim.
"""
import collections
import concurrent.futures as cf
import importlib

import ciwindow as W
W.install()
L = W.L
G = importlib.import_module("governance_cost")
win = {n: p for n, p in L.merged_prs().items() if W.START <= p["mergedAt"] <= W.END}
held = {s for s, _ in W.first_parent()}
runs = [r for r in W.day_runs() if W.START <= r["created_at"] <= W.END]
ran = {r["head_sha"] for r in runs}
listing = {n: [c["sha"] for pg in L.api(f"{W.R}/pulls/{n}/commits?per_page=100", True) for c in pg] for n in win}
known = {s for v in listing.values() for s in v} | held | {p["headRefOid"] for p in win.values()}
capped = [n for n, v in listing.items() if len(v) >= 250]
missing = set()
for n in capped:
    mc = win[n]["mergeCommit"]["oid"]
    missing |= set(L.git("rev-list", f"{mc}^1..{mc}^2").split()) - known
L.result("cap_pull_requests", len(capped))
L.result("cap_unlisted_commits", len(missing))
L.result("cap_unlisted_commits_with_a_run", len(missing & ran))
refs = {p["headRefName"] for p in win.values()}
gone = {r["head_sha"]: r["head_branch"] in refs for r in runs if r["head_sha"] not in known
        and r["event"].startswith(("pull_request", "workflow_dispatch")) and r["path"].endswith("ci.yml")}
with cf.ThreadPoolExecutor(8) as ex:
    sec = {s: sum(G.seconds(e or [])) for s, e in zip(gone, ex.map(G.executions, gone))}
for name, want in (("merged_branches", True), ("other_branches", False)):
    v = [sec[s] for s, m in gone.items() if m is want]
    L.result(f"replaced_heads_{name}", len(v))
    L.result(f"replaced_seconds_{name}", round(sum(v)), "s")
late = total = 0
gates = collections.Counter()
for n, p in win.items():
    for c in G.executions(p["headRefOid"]):
        total += G.dur(c)
        late += G.dur(c) * (c["started_at"] > p["mergedAt"])
    g = [r for r in L.check_runs(p["headRefOid"], True) if r["name"] == "gate" and (r["completed_at"] or "9") <= p["mergedAt"]]
    last = max(g, key=lambda r: r["completed_at"])["conclusion"] if g else "none_completed"
    gates[last + ("" if not g or any(r["conclusion"] == "success" for r in g) else "_never_green")] += 1
L.result("seconds_started_after_merge", round(late), "s")
L.result("seconds_started_after_merge_share", round(late / total, 3))
for k, v in sorted(gates.items()):
    L.result(f"last_gate_by_merge_{k}", v)
L.footer()
