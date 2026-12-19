#!/usr/bin/env python3
"""R12 D13 s2 window fetch (M3, M6 population).
Run: python3 dev/audit/rounds/round12/D13/s2/fetch_window.py <since-ref> <baseline-sha> <out.json>
Population: first-parent commits of <since>..<baseline> on main, each resolved to its
merged PR via GET /repos/tvofi/heatpump_optimizer/commits/<sha>/pulls (API mode of
policy_lint.mjs enumerateMerges); per PR: pulls/<n> (title, body, author),
issues/<n>/comments and pulls/<n>/reviews (paged per_page=100&page=N).
RESULT lines: commits, merges, api_failures.
"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = "repos/tvofi/heatpump_optimizer"
def api(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if p.returncode: raise RuntimeError(f"{path}: {p.stderr.strip()[:200]}")
    return json.loads(p.stdout)
def paged(path):
    out, n = [], 1
    while True:
        page = api(f"{path}?per_page=100&page={n}")
        out += page
        if len(page) < 100: return out
        n += 1
since, base, outp = sys.argv[1:4]
shas = subprocess.run(["git", "rev-list", "--first-parent", f"{since}..{base}"], capture_output=True, text=True, check=True).stdout.split()
fails = []
def resolve(sha):
    try:
        prs = [p for p in api(f"{R}/commits/{sha}/pulls") if p.get("merged_at") and p.get("merge_commit_sha") == sha]
        return sha, prs[0]["number"] if prs else None
    except Exception as e:
        fails.append(str(e)); return sha, "FAIL"
with ThreadPoolExecutor(8) as ex: pairs = list(ex.map(resolve, shas))
prs = sorted({n for _, n in pairs if isinstance(n, int)})
def get(n):
    try:
        p = api(f"{R}/pulls/{n}")
        return n, {"title": p["title"], "body": p.get("body") or "", "author": p["user"]["login"],
                   "merge_commit_sha": p.get("merge_commit_sha"),
                   "comments": [{"body": c["body"], "created_at": c["created_at"], "author": c["user"]["login"], "id": c["id"]} for c in paged(f"{R}/issues/{n}/comments")],
                   "reviews": [{"body": c.get("body") or "", "submitted_at": c.get("submitted_at"), "author": (c.get("user") or {}).get("login"), "id": c["id"], "state": c["state"]} for c in paged(f"{R}/pulls/{n}/reviews")]}
    except Exception as e:
        fails.append(str(e)); return n, None
with ThreadPoolExecutor(8) as ex: data = dict(ex.map(get, prs))
json.dump({"since": since, "baseline": base, "commits": pairs, "prs": data, "api_failures": fails}, open(outp, "w"))
print(f"RESULT commits={len(shas)} merges={len(prs)} non_pr_commits={sum(1 for _,n in pairs if n is None)} api_failures={len(fails)}")
