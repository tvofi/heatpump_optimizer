#!/usr/bin/env python3
"""Fetch the API half of the D13.M4/M5 window into a cache directory; measures nothing itself.

Metric: none (input collector). It prints how many objects it holds and `api_failures`.
Run:      python3 dev/audit/rounds/round12/D13/s3/fetch_window.py --cache <dir> [--days 28]
Expected: `RESULT api_failures=0 count`; a non-zero count makes every later figure a floor.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Machine: Linux x86_64, 4 CPUs.

Universe: `git rev-list --first-parent --since=<baseline committer date - days> <baseline>`.
Per first-parent commit: /commits/<sha>/pulls and /commits/<sha>/check-runs?filter=all.
Per merged pull request found there: /pulls/<n>, /pulls/<n>/commits, and check-runs?filter=all of
every listed commit, plus the default-filter listing of the final head. Each page is decoded on its own (an object endpoint's --paginate output
concatenates). A cached object is never fetched twice, so a re-run resumes.
"""
import argparse, json, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "3b7bae2f984dbdc4b29666e326816db30af4c2ce"
REPO = "repos/tvofi/heatpump_optimizer"

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True); ap.add_argument("--days", type=int, default=28)
    ap.add_argument("--max-calls", type=int, default=20000, help="stop asking after this many requests")
    ap.add_argument("--final-only", type=int, metavar="K", help="final heads only, plus the default listing of K of them")
    a = ap.parse_args()
    C = Path(a.cache); C.mkdir(parents=True, exist_ok=True)
    fails, calls = [], [0]

    def get(path):
        for i in range(4):
            if calls[0] >= a.max_calls:
                fails.append((path, "not asked: --max-calls")); return None
            calls[0] += 1
            r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
            if r.returncode == 0:
                return json.loads(r.stdout)
            time.sleep(2 * (i + 1))
        fails.append((path, r.stderr.strip()[:160]))
        return None

    def cached(name, fn):
        p = C / name
        if p.exists():
            return json.loads(p.read_text())
        v = fn()
        if v is not None:
            t = p.with_suffix(f".tmp{os.getpid()}"); t.write_text(json.dumps(v)); os.replace(t, p)
        return v

    def pages(path, key=None):
        out, n = [], 1
        while True:
            v = get(f"{path}{'&' if '?' in path else '?'}per_page=100&page={n}")
            if v is None:
                return None
            items = v[key] if key else v
            out += items
            if len(items) < 100:
                return out
            n += 1

    KEEP = ("id", "name", "status", "conclusion", "started_at", "completed_at", "head_sha", "details_url")
    def checks(sha):
        def f():
            v = pages(f"{REPO}/commits/{sha}/check-runs?filter=all", "check_runs")
            return None if v is None else [
                {**{k: c.get(k) for k in KEEP}, "app": (c.get("app") or {}).get("slug"),
                 "suite": (c.get("check_suite") or {}).get("id")} for c in v]
        return cached(f"cr-{sha}.json", f)

    def listing(sha):
        # what d11lib.check_runs requests: the same endpoint with the API's default filter
        def f():
            v = pages(f"{REPO}/commits/{sha}/check-runs", "check_runs")
            return None if v is None else [{k: c.get(k) for k in KEEP} for c in v]
        return cached(f"ld-{sha}.json", f)

    def pulls(sha):
        def f():
            v = get(f"{REPO}/commits/{sha}/pulls?per_page=100")
            return None if v is None else [
                {"number": p["number"], "merged_at": p["merged_at"], "merge_commit_sha": p["merge_commit_sha"],
                 "base": p["base"]["ref"], "title": p["title"], "author": p["user"]["login"],
                 "head": p["head"]["sha"], "created_at": p["created_at"]} for p in v]
        return cached(f"pl-{sha}.json", f)

    def prcommits(n):
        def f():
            v = pages(f"{REPO}/pulls/{n}/commits")
            return None if v is None else [
                {"sha": c["sha"], "author_date": c["commit"]["author"]["date"],
                 "committer_date": c["commit"]["committer"]["date"], "author": c["commit"]["author"]["name"],
                 "parents": len(c["parents"])} for c in v]
        return cached(f"pc-{n}.json", f)

    t1 = int(git("log", "-1", "--format=%ct", BASE)); t0 = t1 - a.days * 86400
    shas = git("rev-list", "--first-parent", f"--since={t0}", BASE).split()
    (C / "shas.json").write_text(json.dumps({"since": t0, "until": t1, "shas": shas}))
    with ThreadPoolExecutor(8) as ex:
        pl = list(ex.map(pulls, shas)); list(ex.map(checks, shas))
        nums = sorted({p["number"] for s, v in zip(shas, pl) for p in v or []
                       if p["merged_at"] and p["merge_commit_sha"] == s and p["base"] == "main"})
        print(f"RESULT merged_prs={len(nums)} count", flush=True)
        pcs = list(ex.map(prcommits, nums))
        heads = {c["sha"] for v in pcs for c in v or []} | {p["head"] for v in pl for p in v or [] if p["number"] in set(nums)}
        print(f"RESULT pr_commits={len(heads)} count", flush=True)
        final = sorted({p["head"] for v in pl for p in v or [] if p["number"] in set(nums)})
        list(ex.map(checks, final)); list(ex.map(listing, final if a.final_only is None else final[:a.final_only]))
        print("RESULT final_heads_done=1", flush=True)
        if a.final_only is None:
            list(ex.map(checks, sorted(heads - set(final))))
    for f in fails[:20]:
        print("FAIL", *f)
    print(f"RESULT first_parent={len(shas)} count")
    print(f"RESULT api_calls={calls[0]} count")
    print(f"RESULT api_failures={len(fails)} count")

main()
