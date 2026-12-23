#!/usr/bin/env python3
"""D13.M5: CI seconds per merge, governance against the gate, for every merged pull request.

Metric: sum of completed_at - started_at over check runs, split by governance_cost.GOV on the job
id, (a) as the instrument reads it, one listing of the merged head; (b) over every head commit the
pull request lists, every attempt; (c) the runs on main's first-parent commits, divided by merges.
Count key: the check run's delivered name (its job id after `<unit> / `) and its own timestamps.
Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m5_ci_cost.py
          (reads window.json.xz beside it; --cache <dir> reads a fetch_window.py directory). --list prints the step's universe, one cell a line.
Expected: exact at baseline 3b7bae2f98 (closed window); see REPORT.md. Machine: any. The durations
are the API's, so no host load enters them.

Instrumented: tools/audit/round4/D11/governance_cost.py GOV, bare, dur, main (called with the
window's listing served from the cache).
Perturbations: --add JOB puts JOB into GOV and governance_share must rise by JOB's seconds;
--drop JOB takes it out and it must fall; --attempts all serves the instrument every attempt (filter=all)
and instrument_share_of_bill must rise. All are in memory.
Governance set re-derived at the baseline: every job of the workflow files whose jobs check the
process and no product code (GOVFILES), and the single governance jobs in tests.yml (GOVJOBS).
(b) is taken over the merges whose every listed head is cached, count printed, and set beside the
instrument's listing over the same merges.
Floor: a head replaced by a force-push is in no listing, so (b) can only undercount.
"""
import argparse, collections, re, statistics
from d13s3lib import PACKED, R, Window, blocks, footer, load, loo, ROOT

GOVFILES = {"governance.yml", "pr-contract.yml", "budget-raise-gate.yml", "gate-sweep.yml", "arch-score.yml"}
GOVJOBS = {"briefs", "nightly-status", "ci-ratchet"}   # rosters; a records reader; CI-cost budgets
ap = argparse.ArgumentParser()
ap.add_argument("--cache", default=PACKED); ap.add_argument("--add", action="append", default=[])
ap.add_argument("--drop", action="append", default=[]); ap.add_argument("--attempts", choices=("default", "all"), default="default")
ap.add_argument("--list", action="store_true")
a = ap.parse_args()
G = load("tools/audit/round4/D11/governance_cost.py", "governance_cost")
W = Window(a.cache); N = len(W.prs)

def jobs(f):
    body = re.split(r"(?m)^jobs:\s*$", f.read_text())[1]
    return re.findall(r"(?m)^  ([A-Za-z0-9_-]+):\s*(?:#.*)?$", body)
wf = {f.name: jobs(f) for f in sorted((ROOT / ".github/workflows").glob("*.yml"))}
if a.list:
    print(*(f"job\t{f}\t{j}" for f, js in wf.items() for j in js), *(f"merge\t{n}" for n in sorted(W.prs)), sep="\n")
    raise SystemExit
derived = {j for f in GOVFILES for j in wf[f]} | GOVJOBS
R("jobs_defined", sum(map(len, wf.values())), "count"); R("merges", N, "count")
R("derived_not_in_GOV", sorted(derived - G.GOV)); R("GOV_not_derived", sorted(G.GOV - derived))
G.GOV = (G.GOV | set(a.add)) - set(a.drop)
key = lambda c: re.sub(r" \(.*$", "", G.bare(c["name"]))
ran = lambda c: c["conclusion"] not in ("skipped", None)

def default_listing(rs):
    """The endpoint's default filter=latest, from the filter=all listing: newest id per suite and name."""
    if rs is None or a.attempts == "all": return rs
    d = {}
    for r in rs:
        k = (r["suite"], r["name"])
        if k not in d or r["id"] > d[k]["id"]: d[k] = r
    return list(d.values())
chk = bad = 0
for n, p in W.prs.items():
    if W.has(f"ld-{p['head']}.json") and W.runs(p["head"]) is not None:
        chk += 1; ids = lambda v: {r["id"] for r in v}
        bad += ids(W.j(f"ld-{p['head']}.json")) != ids(default_listing(W.runs(p["head"])))
R("default_listing_checked", chk, "count"); R("default_listing_mismatched", bad, "count")
print("-- (a) governance_cost.main() at this window")
G.W0, G.W1 = "2000", "2100"
G.L.merged_prs = lambda *x, **k: {n: {"mergedAt": p["merged_at"], "headRefOid": p["head"]} for n, p in W.prs.items()}
G.L.check_runs = lambda sha: default_listing(W.runs(sha))
G.main()
print("-- (b) every listed head, every attempt; (c) main")
def bill(runs):
    c = collections.Counter()
    for r in runs or []:
        if ran(r): c[key(r)] += G.dur(r)
    return c
seen, per, heads_n = set(W.shas), {}, []
for n, p in W.prs.items():
    tot, k = collections.Counter(), 0
    mine = {x["sha"] for x in W.j(f"pc-{n}.json")} | {p["head"]}
    if any(not W.has(f"cr-{s}.json") for s in mine): continue
    for s in mine:
        if s in seen: continue
        seen.add(s); rs = W.runs(s)
        if any(ran(r) for r in rs or []): k += 1
        tot += bill(rs)
    per[n] = tot; heads_n.append(k)
R("merges_with_every_head_cached", len(per), "count")
final = {n: bill(W.runs(p["head"])) for n, p in W.prs.items() if W.runs(p["head"]) is not None}
sub = {n: bill(default_listing(W.runs(W.prs[n]["head"]))) for n in per}
listing = {n: bill(default_listing(W.runs(p["head"]))) for n, p in W.prs.items() if W.runs(p["head"]) is not None}
main = collections.Counter(); runs_main = collections.Counter()
for s in W.shas:
    rs = W.runs(s); main += bill(rs); runs_main.update(key(r) for r in rs or [] if ran(r))
def split(cs, gov):
    g = [sum(v for k, v in c.items() if k in gov) for c in cs]; o = [sum(c.values()) - x for c, x in zip(cs, g)]
    return g, o
for lab, cs in (("listing", listing), ("final_head", final), ("sample_final_listing", sub), ("sample_all_heads", per)):
    for gl, gov in (("GOV", G.GOV), ("derived", derived)):
        g, o = split(list(cs.values()), gov)
        R(f"{lab}_{gl}_governance_mean", round(statistics.mean(g)), "s/merge"); R(f"{lab}_{gl}_governance_median", round(statistics.median(g)), "s/merge")
        R(f"{lab}_{gl}_other_mean", round(statistics.mean(o)), "s/merge"); R(f"{lab}_{gl}_share", round(sum(g) / (sum(g) + sum(o)), 3), "ratio")
R("heads_with_runs_per_merge_mean", round(statistics.mean(heads_n), 2)); R("heads_with_runs_per_merge_max", max(heads_n))
for gl, gov in (("GOV", G.GOV), ("derived", derived)):
    g, o = split([main], gov)
    R(f"main_{gl}_governance_per_merge", round(g[0] / N), "s/merge"); R(f"main_{gl}_other_per_merge", round(o[0] / N), "s/merge")
allh = sum(per.values(), collections.Counter())
B = blocks(W); at = {p["merge_commit_sha"]: i for i, b in enumerate(B) for p in (W.prs[n] for n in b)}
mb, i = [0.0] * len(B), 0
for s in W.shas:
    i = at.get(s, i); mb[i] += sum(bill(W.runs(s)).values())
cells = []
for i, b in enumerate(B):
    have = [n for n in b if n in per]
    if have: cells.append((sum(sum(sub[n].values()) for n in have) / len(have), sum(sum(per[n].values()) for n in have) / len(have) + mb[i] / len(b)))
loo("instrument_reads_share_of_bill", cells, min)
fin = sum(listing.values(), collections.Counter())
M = len(per) or 1; H = len(listing)
R("heads_read", H, "count")
R("bill_per_merge_all_surfaces", round(sum(allh.values()) / M + sum(main.values()) / N), "s/merge")
own = sum(sum(c.values()) for c in sub.values()) / M
R("sample_bill_per_merge", round(sum(allh.values()) / M + sum(main.values()) / N), "s/merge"); R("sample_instrument_per_merge", round(own), "s/merge")
R("instrument_share_of_bill", round(own / (sum(allh.values()) / M + sum(main.values()) / N), 3), "ratio")
R("bill_per_merge_instrument_reads", round(sum(fin.values()) / H), "s/merge")
R("sweep_runs_on_main", runs_main["sweep"], "count"); R("sweep_runs_at_pr_heads", sum(1 for n, p in W.prs.items() for r in W.runs(p["head"]) or [] if key(r) == "sweep"), "count")
print("  seconds per merge by job: listing, all heads, main (G = GOV, D = derived only)")
for k in sorted(set(allh) | set(main) | set(fin), key=lambda k: -(allh[k] / M + main[k] / N)):
    m = "G" if k in G.GOV else "D" if k in derived else " "
    print(f"  {m} {k:26} {fin[k]/H:9.1f} {allh[k]/M:9.1f} {main[k]/N:9.1f}")
footer(W)
