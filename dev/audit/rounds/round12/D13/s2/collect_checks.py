#!/usr/bin/env python3
"""Collect the check runs red_blocks.py reads: per blocked verdict head and per first-parent main commit, every
failed check run and, for main, every concluded run of a check name some blocked head failed.

Metric: none; the population. Input: window.json (collect.py). Output: checks.json, {heads, main, api_failures, base_first_parent}.
Run (repository root, `gh` authenticated): python3 dev/audit/rounds/round12/D13/s2/collect_checks.py
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce. At least 4100 reads, 16 at a time: a third of an
  hour of the account's core quota, so re-run the measuring harnesses on the stored checks.json and not this one.
"""
import json, re, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
W = json.loads((HERE / "window.json").read_text())
REPO = "tvofi/heatpump_optimizer"
BLOCKED = re.compile(r"^Fix review:\s+blocked\s+([0-9a-f]{40})")


def api(path):
    for i in range(5):
        r = subprocess.run(["gh", "api", f"repos/{REPO}{path}"], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        time.sleep(1 + 2 * i)
    raise RuntimeError(r.stderr.strip()[:120])


def runs(sha):
    """[name, conclusion, completed_at, id] of every concluded run, all attempts, pages joined by hand."""
    out, n = [], 1
    try:
        while True:
            d = api(f"/commits/{sha}/check-runs?filter=all&per_page=100&page={n}")
            out += [[c["name"], c["conclusion"], c["completed_at"], c["id"]] for c in d["check_runs"] if c["status"] == "completed"]
            if n * 100 >= d["total_count"] or not d["check_runs"]:
                return sha, out, None
            n += 1
    except Exception as e:
        return sha, None, str(e)


def steps(cid):
    try:
        d = api(f"/actions/jobs/{cid}")
        return str(cid), [s["name"] for s in d.get("steps") or [] if s["conclusion"] == "failure"]
    except Exception:
        return str(cid), None


def main():
    heads = sorted({m[1] for p in W["prs"] for v in p["verdicts"] if (m := BLOCKED.match(v["first"]))})
    log = subprocess.run(["git", "log", "--first-parent", "--reverse", "--format=%H %cI", f"{W['since']}..{W['base']}"],
                         capture_output=True, text=True, check=True).stdout.split()
    order = log[::2]
    with ThreadPoolExecutor(16) as ex:
        got = {s: (r, e) for s, r, e in ex.map(runs, heads + order)}
    fails = {s: e for s, (_, e) in got.items() if e}
    bad = ("failure", "timed_out")
    H = {s: [r for r in got[s][0] if r[1] in bad] for s in heads if s not in fails}
    names = {r[0] for rs in H.values() for r in rs}
    M = {s: [r for r in got[s][0] if r[0] in names and r[1] in (*bad, "success")] for s in order if s not in fails}
    ids = [r[3] for rs in H.values() for r in rs] + [r[3] for rs in M.values() for r in rs if r[1] in bad]
    with ThreadPoolExecutor(16) as ex:
        S = dict(ex.map(steps, ids))
    # ids are replaced by the failed step names; a job the API no longer serves reads null
    H = {s: [[n, c, t, S.get(str(i))] for n, c, t, i in rs] for s, rs in H.items()}
    M = {s: [[n, c, t, S.get(str(i)) if c in bad else []] for n, c, t, i in rs] for s, rs in M.items()}
    (HERE / "checks.json").write_text(json.dumps({"heads": H, "main": M, "api_failures": fails, "main_order": order}, indent=None, separators=(",", ":")) + "\n")
    print(f"RESULT blocked_heads={len(heads)} count\nRESULT main_commits={len(order)} count\nRESULT api_failures={len(fails)} count")
    print(f"RESULT jobs_read={len(ids)} count\nRESULT jobs_unserved={sum(v is None for v in S.values())} count")


main()
