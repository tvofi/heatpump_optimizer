#!/usr/bin/env python3
"""D13-s1 fetch: freeze the window's merges and their review lines (D13.M1, D13.M2).

Metric: none; this is the population read the two node harnesses replay.
Population: first-parent commits of SINCE..BASELINE, each asked of
/commits/<sha>/pulls; per pull request, /pulls/<n>, /issues/<n>/comments and
/pulls/<n>/reviews, every page. Failures are counted, never skipped silently.
Kept per review its state, author and commit; per comment: its position, author, time, endpoint, id and, only when the
trimmed first line mentions a review verdict, that line cut at 160 characters;
and `inner`, the verdicts (word, head) quoted on any later line of the comment.
Run (needs `gh` with read access; about 2,900 API calls, 2 minutes, 8 threads; a second read within the
hour can meet the API's secondary rate limit):
  python3 dev/audit/rounds/round12/D13/s1/fetch_window.py <repo-with-.git> [since] [baseline]
Expected: RESULT api_failures=0. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce.
"""
import json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = sys.argv[1]
SINCE = sys.argv[2] if len(sys.argv) > 2 else "v10.0.0"
BASE = sys.argv[3] if len(sys.argv) > 3 else "3b7bae2f984dbdc4b29666e326816db30af4c2ce"
SLUG = "repos/tvofi/heatpump_optimizer"
OUT = Path(__file__).with_name("window.json")
KEEP = re.compile(r"fix.?review|verdict|\bmerge\s+[0-9a-f]{7,40}|\bblocked\s+[0-9a-f]{7,40}", re.I)
INNER = re.compile(r"Fix review:\s*(merge|blocked)\b[\s`]*([0-9a-f]{40})?")
failures = []


def get(path):
    for attempt in range(4):
        try:
            r = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=30)
            if r.returncode == 0:
                return json.loads(r.stdout)
        except subprocess.TimeoutExpired:
            pass
        time.sleep(2 ** attempt)
    failures.append(path)
    return None


def pages(path):
    out, n = [], 1
    while True:
        got = get(f"{path}?per_page=100&page={n}")
        if got is None:
            return out
        out += got
        if len(got) < 100:
            return out
        n += 1


def line(c, origin, at):
    first, *rest = (c.get("body") or "").strip().split("\n")
    inner = [m.groups() for l in rest for m in INNER.finditer(l)]
    return {"id": c["id"], "origin": origin, "at": c.get(at), "by": (c.get("user") or {}).get("login"),
            "line": first[:160] if KEEP.search(first) else None, "inner": inner}


def commit(row):
    sha, subject = row
    rows = get(f"{SLUG}/commits/{sha}/pulls")
    return {"sha": sha, "subject": subject, "pulls": None if rows is None else
            [{"number": p["number"], "merge_commit_sha": p["merge_commit_sha"], "merged_at": p["merged_at"],
              "base": p["base"]["ref"]} for p in rows]}


def pull(n):
    p = get(f"{SLUG}/pulls/{n}") or {}
    cs = pages(f"{SLUG}/issues/{n}/comments")
    rs = pages(f"{SLUG}/pulls/{n}/reviews")
    return n, {"title": p.get("title"), "author": (p.get("user") or {}).get("login"),
               "branch": (p.get("head") or {}).get("ref"), "head": (p.get("head") or {}).get("sha"),
               "merge_commit_sha": p.get("merge_commit_sha"), "merged_at": p.get("merged_at"),
               "created_at": p.get("created_at"),
               "n_comments": len(cs), "n_reviews": len(rs),
               "review_states": [[r["state"], (r.get("user") or {}).get("login"), r.get("commit_id")] for r in rs],
               "lines": [x for x in [line(c, "issue comment", "created_at") for c in cs]
                         + [line(r, "review", "submitted_at") for r in rs] if x["line"] is not None or x["inner"]]}


log = subprocess.run(["git", "-C", REPO, "log", "--first-parent", "--format=%H%x09%s", f"{SINCE}..{BASE}"],
                     capture_output=True, text=True, check=True).stdout.splitlines()
with ThreadPoolExecutor(8) as ex:
    commits = list(ex.map(commit, [l.split("\t", 1) for l in log]))
    nums = sorted({p["number"] for c in commits for p in (c["pulls"] or []) if p["merge_commit_sha"] == c["sha"]})
    others = [c["sha"] for c in commits if not any(p["merge_commit_sha"] == c["sha"] for p in (c["pulls"] or []))]
    print(f"commits read {len(commits)}, failures {len(failures)}", flush=True)
    prs = dict(ex.map(pull, nums))
OUT.write_text(json.dumps({"since": SINCE, "baseline": BASE, "commits": commits, "prs": prs,
                           "api_failures": failures}, indent=0, sort_keys=True) + "\n")
print(f"RESULT first_parent_commits={len(commits)} count")
print(f"RESULT commits_without_merged_pr={len(others)} count")
print(f"RESULT merged_prs={len(prs)} count")
print(f"RESULT api_failures={len(failures)} count")
