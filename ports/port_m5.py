#!/usr/bin/env python3
"""Port of the finder's m5_ci_cost.py for a tree with D13-s3-05 fixed, over the seven days
2026-12-12T14:15:42Z .. 2026-12-19T14:15:42Z of the finder's packed 28 (the runs of a main commit
are not in the pack, and asking for all 581 commits costs more API calls than the budget left).
Drives the production governance_cost.executions, earlier, on_main and seconds, `gh` answers served
from window.json.xz (the runs of each main commit, which it does not hold, are asked and cached).
  PYTHONPATH=tests/hastub D11_CACHE=<dir> python3 dev/audit/rounds/round12/D13/s3/port_m5.py
bill_as_listed: the finder's bill, every listed check run; bill_once: each execution once."""
import collections, statistics
from concurrent.futures import ThreadPoolExecutor
from d13s3lib import PACKED, R, Window, load, footer
G = load("tools/audit/round4/D11/governance_cost.py", "governance_cost"); L = G.L
W = Window(PACKED); real = L.api
import subprocess
S, U = "2026-12-12T14:15:42Z", "2026-12-19T14:15:42Z"
when = dict(x.split() for x in subprocess.run(["git", "log", "--first-parent", "--format=%H %cI", W.shas[-1]],
                                              capture_output=True, text=True).stdout.splitlines())
W.shas = [s for s in W.shas if S <= L.utc(when[s]) <= U]
W.prs = {n: p for n, p in W.prs.items() if p["merge_commit_sha"] in set(W.shas)}
def default(sha):  # the finder's: what check_runs(sha) lists, newest id per suite and name
    d = {}
    for r in W.runs(sha):
        k = (r["suite"], r["name"]); d[k] = max(d.get(k, r), r, key=lambda x: x["id"])
    return d.values()
def check_runs(sha, every_attempt=False):
    assert every_attempt
    rs = W.runs(sha)
    return None if rs is None else [{**r, "check_suite": {"id": r["suite"]}} for r in rs]
def api(path, paginate=False, cache=True):
    if "/pulls/" in path:
        v = W.j(f"pc-{path.split('/pulls/')[1].split('/')[0]}.json"); return None if v is None else [v]
    return real(path, paginate, cache)
L.check_runs, L.api = check_runs, api
with ThreadPoolExecutor(4) as ex:
    list(ex.map(lambda s: real(f"repos/{L.REPO}/actions/runs?head_sha={s}&per_page=100", True), W.shas))
raw = lambda sha: [r for r in W.runs(sha) or [] if r["conclusion"] not in ("skipped", None)]
once = lambda sha: {(r["suite"], r["name"], r["started_at"], r["completed_at"]): r for r in raw(sha)}.values()
secs = lambda rs: sum(map(G.dur, rs))
seen = {p["head"] for p in W.prs.values()} | set(W.shas); sample, names = [], []
for n, p in W.prs.items():
    mine = {x["sha"] for x in W.j(f"pc-{n}.json")} | {p["head"]}
    if any(not W.has(f"cr-{s}.json") for s in mine): continue
    names.append(n); own = [p["head"], *(mine - seen)]
    sample.append((secs(G.executions(p["head"])), secs(G.earlier(n, seen)),
                   sum(secs(raw(s)) for s in own), sum(secs(once(s)) for s in own)))
main = G.every(map(G.on_main, W.shas)); N, M = len(W.prs), len(sample)
base = sum(secs([r for r in default(W.prs[n]["head"]) if r["conclusion"] not in ("skipped", None)]) for n in names) / M
R("main_commits", len(W.shas)); R("base_instrument", round(base), "s/merge")
R("merges", N); R("sample", M); R("main_read", main is not None)
R("head_every_merge", round(statistics.mean(secs(G.executions(p["head"])) for p in W.prs.values())), "s/merge")
R("head_every_merge_as_listed", round(statistics.mean(secs(raw(p["head"])) for p in W.prs.values())), "s/merge")
h, e, mn = sum(x[0] for x in sample) / M, sum(x[1] for x in sample) / M, sum(map(secs, main)) / N
R("instrument_head", round(h)); R("instrument_earlier_heads", round(e)); R("instrument_main", round(mn))
R("main_as_listed", round(sum(secs(raw(s)) for s in W.shas) / N)); R("main_once", round(sum(secs(once(s)) for s in W.shas) / N))
for name, k, f in (("bill_as_listed", 2, raw), ("bill_once", 3, once)):
    b = sum(x[k] for x in sample) / M + sum(secs(f(s)) for s in W.shas) / N
    R(name, round(b), "s/merge"); R(f"base_share_of_{name}", round(base / b, 3), "ratio")
    R(f"instrument_share_of_{name}", round((h + e + mn) / b, 3), "ratio")
footer(W)
