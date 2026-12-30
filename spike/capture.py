#!/usr/bin/env python3
"""Spike, never merged: read the check runs of the replay heads into heads.json. Needs gh; run from the repository root."""
import collections, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = "repos/tvofi/heatpump_optimizer"
REPLAY = [5013, 5022, 5024, 5026, 4994, 4967, 4962, 4958, 5017, 5019, 5016, 5021, 4975, 5023, 5027]
HEALTHY = [5030, 4952, 5015, 5010, 4989, 4984, 4981, 4972, 4976, 4977, 4971, 4965, 4968, 4973, 4974, 4959, 4969, 4947, 4954, 4957]
def sh(*a): return subprocess.run(a, capture_output=True, text=True, check=True).stdout
def heads():
    out = {}
    for l in sh("git", "log", "--first-parent", "--merges", "--format=%P|%s", "-140", "origin/main").splitlines():
        m = re.match(r"(\w+) (\w+)\|Merge pull request #(\d+)", l)
        if m: out[int(m[3])] = (m[1], m[2])
    return out
def one(a):
    n, (base, head) = a
    rows, page = [], 1
    while True:
        c = json.loads(sh("gh", "api", f"{R}/commits/{head}/check-runs?per_page=100&filter=all&page={page}"))["check_runs"]
        rows += [[re.search(r"runs/(\d+)", x["details_url"] or "")[1], x["name"], x["status"], x["conclusion"], x["started_at"] or ""]
                 for x in c if "/actions/runs/" in (x["details_url"] or "")]
        if len(c) < 100: break
        page += 1
    cc = bool(sh("git", "diff", "--name-only", f"{base}...{head}", "--", "custom_components/").strip())
    return str(n), {"base": base, "head": head, "reaches_cc": cc, "checks": rows}
if __name__ == "__main__":
    h = heads()
    with ThreadPoolExecutor(6) as t: got = dict(t.map(one, [(n, h[n]) for n in REPLAY + HEALTHY]))
    json.dump({"replay": REPLAY, "healthy": HEALTHY, "heads": got}, open(sys.argv[1], "w"), separators=(",", ":"))
    print(len(got), "heads")
