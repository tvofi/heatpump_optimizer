#!/usr/bin/env python3
"""Fetch GitHub's records for every merged pull request of the window into a cache (no measurement).

Population: `git log --first-parent <since>..<base>` on main, each commit mapped by /commits/<sha>/pulls,
the API mode of policy_lint.mjs:enumerateMerges. Per pull request: the pull, issue comments, reviews,
check-runs of the head (filter=all, so a superseded red run is kept), commits, files.
Run: python3 fetch_window.py --repo <checkout with .git> --since <ref> --base <sha> --cache <dir>
Token: GITHUB_TOKEN or GH_TOKEN. Prints RESULT merges / pulls / api_failures.
"""
import argparse, concurrent.futures as cf, json, os, pathlib, subprocess, sys, time, urllib.request, urllib.error
R = "tvofi/heatpump_optimizer"
TOK = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
FAIL = []

def get(path, tries=5):
    for i in range(tries):
        req = urllib.request.Request("https://api.github.com/" + path, headers={
            "Authorization": "Bearer " + TOK, "Accept": "application/vnd.github+json", "User-Agent": "audit"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (404, 422): return None
            err = str(e)
        except Exception as e:
            err = str(e)
        time.sleep(2 * (i + 1))
    FAIL.append((path, err)); return None

def pages(path, key=None):
    out, p = [], 1
    while True:
        d = get(f"{path}{'&' if '?' in path else '?'}per_page=100&page={p}")
        if d is None: return out
        rows = d[key] if key else d
        out += rows
        if len(rows) < 100: return out
        p += 1

def cached(c, name, fn):
    f = c / (name + ".json")
    if f.exists(): return json.loads(f.read_text())
    n = len(FAIL); v = fn()
    if len(FAIL) == n: f.write_text(json.dumps(v))
    return v

def one(c, n):
    b = f"repos/{R}"
    p = cached(c, f"{n}.pull", lambda: get(f"{b}/pulls/{n}"))
    if not p: return n, None
    h = p["head"]["sha"]
    cached(c, f"{n}.comments", lambda: pages(f"{b}/issues/{n}/comments"))
    cached(c, f"{n}.reviews", lambda: pages(f"{b}/pulls/{n}/reviews"))
    cached(c, f"{n}.checks", lambda: [{k: r.get(k) for k in ("id", "name", "status", "conclusion", "started_at", "completed_at")} | {"app": (r.get("app") or {}).get("slug"), "url": r.get("details_url")} for r in pages(f"{b}/commits/{h}/check-runs?filter=all", "check_runs")])
    cached(c, f"{n}.files", lambda: [x["filename"] for x in pages(f"{b}/pulls/{n}/files")])
    return n, p

def main():
    a = argparse.ArgumentParser(); [a.add_argument(x, required=True) for x in ("--repo", "--since", "--base", "--cache")]
    a = a.parse_args(); c = pathlib.Path(a.cache); c.mkdir(parents=True, exist_ok=True)
    log = subprocess.run(["git", "-C", a.repo, "log", "--first-parent", "--format=%H%x09%cI%x09%an%x09%s", f"{a.since}..{a.base}"], capture_output=True, text=True, check=True).stdout.splitlines()
    commits = [dict(zip(("sha", "date", "author", "subject"), l.split("\t", 3))) for l in log]
    with cf.ThreadPoolExecutor(12) as ex:
        pulls = list(ex.map(lambda m: cached(c, "c." + m["sha"], lambda: [{"number": p["number"], "merge_commit_sha": p["merge_commit_sha"], "merged_at": p["merged_at"], "base": p["base"]["ref"]} for p in pages(f"repos/{R}/commits/{m['sha']}/pulls")]), commits))
        for m, ps in zip(commits, pulls):
            m["pr"] = next((p["number"] for p in ps if p["merge_commit_sha"] == m["sha"] and p["base"] == "main"), None)
        nums = sorted({m["pr"] for m in commits if m["pr"]})
        got = list(ex.map(lambda n: one(c, n), nums))
    cached(c, "3394.comments", lambda: pages(f"repos/{R}/issues/3394/comments"))  # the delivery record
    (c / "window.json").write_text(json.dumps({"since": a.since, "base": a.base, "commits": commits}))
    print(f"RESULT first_parent_commits={len(commits)} commits")
    print(f"RESULT merged_pulls={sum(1 for _, p in got if p)} pulls")
    print(f"RESULT commits_without_pull={sum(1 for m in commits if not m['pr'])} commits")
    print(f"RESULT api_failures={len(FAIL)} calls"); print(FAIL[:3], file=sys.stderr)
main()
