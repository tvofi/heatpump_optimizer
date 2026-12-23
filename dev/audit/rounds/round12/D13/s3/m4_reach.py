#!/usr/bin/env python3
"""D13.M4: how many of its own window's merges dora_keys.py can still reach, and what it prints at 0.

Metric: merges of dora_keys' window that d11lib.merged_prs() returns, over the window's merges in git.
Count key: the mergeCommit oid merged_prs() returns, matched as dora_keys.main() matches it.
Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_reach.py
Expected: exact at baseline 3b7bae2f98: default window reached 0. Machine: any; no network.

d11lib.graphql is served from git: every first-parent commit up to the baseline is one merged pull
request, newest first, 100 a page, as the query orders them. Direct pushes count as pull requests
here, so --after N (keep only the N newest-but-window commits) gives the depth at which it returns.
Instrumented: tools/audit/round4/D11/d11lib.py merged_prs; dora_keys.cfr_keyings.
Perturbation: --after 500 shortens the history behind the window; the reached count must rise.
Null control: the same call over the 28 days before the baseline reaches every merge.
"""
import argparse, re, subprocess
from d13s3lib import R, footer, load, ROOT, BASE

ap = argparse.ArgumentParser(); ap.add_argument("--after", type=int); a = ap.parse_args()
D = load("dev/audit/rounds/round4/D11/dora_keys.py", "dora_keys"); L = D.L
git = lambda *x: subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
win = git("rev-list", "--first-parent", f"{D.D13_SINCE}..{D.D13_HEAD}")
newer = git("rev-list", "--first-parent", f"{D.D13_HEAD}..{BASE}")
if a.after is not None: newer = newer[:a.after]
older = git("rev-list", "--first-parent", D.D13_SINCE)
pop = newer + win + older; calls = [0]
def graphql(q, *x, **k):
    calls[0] += 1
    m = re.search(r'after:\s*"([^"]*)"', q); i = int(m.group(1)) if m else 0
    nodes = [{"number": len(pop) - j, "mergeCommit": {"oid": pop[j]}, "headRefOid": None, "mergedAt": "", "author": None}
             for j in range(i, min(i + 100, len(pop)))]
    blk = {"pageInfo": {"hasNextPage": i + 100 < len(pop), "endCursor": str(i + 100)}, "nodes": nodes}
    return {"data": {"repository": {"pullRequests": blk}}}
L.graphql = graphql
got = {p["mergeCommit"]["oid"] for p in L.merged_prs(cache=False).values()}
hit = [s for s in win if s in got]; n = len(hit)
R("window", f"{D.D13_SINCE}..{D.D13_HEAD[:10]}"); R("window_merges_in_git", len(win), "count")
R("first_parent_commits_after_window", len(newer), "count"); R("pages_read", calls[0], "count")
R("pull_requests_returned", len(got), "count"); R("window_merges_reached", n, "count")
rates = D.cfr_keyings({s: {"gate"} for s in hit}, {s: {"gate"} for s in hit}, {"record"}, n)
R("cfr_merge_keyed_if_every_merge_had_failed", rates["merge_keyed"], "ratio")
recent = git("rev-list", "--first-parent", "--since=1795505662", BASE)
R("null_recent_window_reached", f"{sum(s in got for s in recent)}/{len(recent)}")
R("api_failures_reported", len(L.FAILURES), "count"); footer()
