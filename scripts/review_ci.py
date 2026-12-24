"""Collect review rounds and failed CI runs for merged pull requests.

Usage: review_ci.py RAW_DIR OUT.jsonl [OWNER/NAME]

RAW_DIR holds m9.json (merged pull requests) and touch.jsonl (files touched).
Only pull requests that changed production code are read. Only GET requests
are sent, through `gh api`. Without OWNER/NAME, gh picks the repository of the
current directory. Run it again to resume: finished rows are kept, rows with
an error are retried. Only counts are stored, never comment text or authors.
"""
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import quote

THREADS = 6
MIN_REMAINING = 2000

# A verdict is a comment with a line that starts (after markdown # or * marks,
# never a quote mark) with "Fix review:" or "Verdict:" followed by a verdict
# word. The first such line counts, so each comment counts at most once.
VERDICT = re.compile(
    r"^[ \t#*]*(?:fix review|verdict)\**:[ \t*]*"
    r"(merge|approved?|blocked|block|changes[ -]requested|request[ -]changes)\b",
    re.I | re.M)
APPROVE = ("merge", "approve", "approved")

# A review round, read only from verdict comments. A bare "round N" is not
# enough, because the project also numbers audit rounds that way.
ROUND = re.compile(
    r"^[ \t#*_-]*round[ :]+(\d{1,2})\b(?!['-])"
    r"|\*\*round (\d{1,2})\*\*"
    r"|\bround (\d{1,2}) (?:of (?:PR\b|#)|at this head)",
    re.I | re.M)


def gh(path):
    """GET one API path, trying three times."""
    for attempt in range(3):
        done = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if done.returncode == 0:
            return json.loads(done.stdout)
        if attempt < 2:
            time.sleep(5 * (attempt + 1) ** 2)
    raise RuntimeError("gh api failed: " + done.stderr.strip()[:200])


def pages(path, key=None):
    """Read every page of a list."""
    out, page = [], 1
    while True:
        data = gh(f"{path}&page={page}")
        items = data[key] if key else data
        out += items
        if len(items) < 100:
            return out
        page += 1


def collect(repo, pr):
    """Build the output row for one pull request."""
    number = int(pr["number"])
    base = f"repos/{repo}"
    reviews = pages(f"{base}/pulls/{number}/reviews?per_page=100")
    states = {s: sum(r["state"] == s for r in reviews)
              for s in ("APPROVED", "CHANGES_REQUESTED", "COMMENTED", "DISMISSED")}

    counts, rounds = {"approve": 0, "changes": 0}, []
    for comment in pages(f"{base}/issues/{number}/comments?per_page=100"):
        body = comment["body"] or ""
        found = VERDICT.search(body)
        if not found:
            continue
        counts["approve" if found[1].lower() in APPROVE else "changes"] += 1
        rounds += [int(next(g for g in m.groups() if g)) for m in ROUND.finditer(body)]

    row = {"pr": number, "reviews": states,
           "reviewed_heads": len({r["commit_id"] for r in reviews if r["commit_id"]}),
           "verdict_comments": counts,
           "stated_round_max": max(rounds, default=None)}

    window = f"{pr['created_at']}..{pr['merged_at']}"
    query = (f"{base}/actions/runs?branch={quote(pr['ref'], safe='')}"
             f"&created={quote(window, safe='')}")
    failed = pages(f"{query}&status=failure&per_page=100", "workflow_runs")
    seen = bool(failed) or gh(f"{query}&per_page=1")["total_count"] > 0
    red = [r for r in failed
           if r["event"] in ("pull_request", "pull_request_target")
           and pr["created_at"] <= r["created_at"] <= pr["merged_at"]]
    # Some workflows put the pull request and commit into the run's name.
    names = sorted({re.sub(r" pr=\d+ base=\S+ sha=\w+$", "", r["name"]) for r in red})
    row.update(red_runs=len(red) if seen else None,
               red_workflows=names if seen else None,
               red_heads=len({r["head_sha"] for r in red}) if seen else None,
               runs_seen=seen)
    return row


def remaining():
    """Requests left in the current rate-limit window."""
    return gh("rate_limit")["resources"]["core"]["remaining"]


def main():
    raw, out = sys.argv[1], sys.argv[2]
    repo = sys.argv[3] if len(sys.argv) > 3 else "{owner}/{repo}"
    with open(os.path.join(raw, "m9.json")) as f:
        merged = {int(p["number"]): p for p in json.load(f)}
    with open(os.path.join(raw, "touch.jsonl")) as f:
        wanted = [t["pr"] for t in map(json.loads, f) if t["touched"] or t["new"]]

    done = {}
    if os.path.exists(out):
        with open(out) as f:
            done = {r["pr"]: r for r in map(json.loads, f) if "error" not in r}
    with open(out, "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in done.values())
    todo = [n for n in wanted if n not in done]
    print(f"{len(wanted)} wanted, {len(todo)} to fetch", flush=True)

    with open(out, "a") as sink, ThreadPoolExecutor(THREADS) as pool:
        for start in range(0, len(todo), 25):
            left = remaining()
            if left < MIN_REMAINING:
                sys.exit(f"STOPPED: rate limit remaining {left} < {MIN_REMAINING}; "
                         "run again after the reset to resume")
            jobs = {pool.submit(collect, repo, merged[n]): n
                    for n in todo[start:start + 25]}
            for job in as_completed(jobs):
                try:
                    row = job.result()
                except Exception as exc:  # recorded in the row, retried next run
                    row = {"pr": jobs[job], "error": f"{type(exc).__name__}: {exc}"[:250]}
                sink.write(json.dumps(row) + "\n")
                sink.flush()
            print(f"{start + len(jobs)}/{len(todo)} left={left}", flush=True)


if __name__ == "__main__":
    main()
