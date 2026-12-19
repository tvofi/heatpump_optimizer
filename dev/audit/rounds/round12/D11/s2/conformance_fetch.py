#!/usr/bin/env python3
"""D11 M3 conformance: ONLINE fetcher (reads only; never writes to GitHub).

Purpose: cache every GitHub REST record conformance.py reads, so the measuring
harness re-executes offline. Run once from the worktree root at the baseline:
  python3 dev/audit/rounds/round12/D11/s2/conformance_fetch.py --cache <dir>
Window: first-parent merges of 20d2f3a9e5 committed after 2026-12-12T14:15:42Z.
Endpoints (all GET): commits/<merge>/pulls, pulls/<n>, issues/<n>/comments,
pulls/<n>/reviews, commits/<head>/check-runs (filter=all, all names, every
page), rulesets + rulesets/<id>, issues/3394, issues/3394/comments (every page).
"""
import argparse, json, os, subprocess, sys

SLUG = "repos/tvofi/heatpump_optimizer"
BASE = "20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674"
SINCE = "2026-12-12T14:15:42Z"


def api(path, paginate=False):
    cmd = ["gh", "api", "-H", "Accept: application/vnd.github+json", path]
    if paginate:
        cmd[2:2] = ["--paginate", "--slurp"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return None, r.stderr.strip()[:300]
    return json.loads(r.stdout), None


def save(cache, name, data):
    with open(os.path.join(cache, name), "w") as f:
        json.dump(data, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    out = subprocess.run(["git", "log", "--first-parent", "--merges", f"--since={SINCE}",
                          "--format=%H%x09%s", BASE], capture_output=True, text=True, check=True).stdout
    merges = [l.split("\t", 1) for l in out.splitlines() if l]
    save(a.cache, "merges.json", merges)
    fails = []
    pulls_by_sha = {}
    for sha, subj in merges:
        d, e = api(f"{SLUG}/commits/{sha}/pulls")
        if e:
            fails.append(f"commits/{sha}/pulls: {e}"); continue
        pulls_by_sha[sha] = d
    save(a.cache, "pulls_by_sha.json", pulls_by_sha)
    prs = set()
    for sha, rows in pulls_by_sha.items():
        for r in rows:
            if r.get("merge_commit_sha") == sha:
                prs.add(r["number"])
        if rows and not any(r.get("merge_commit_sha") == sha for r in rows):
            prs.add(rows[0]["number"])
    import re
    for sha, subj in merges:  # second source: subject numbers
        m = re.match(r"^Merge pull request #(\d+)\b", subj)
        if m:
            prs.add(int(m.group(1)))
    for n in sorted(prs):
        for name, path, pg in [(f"pr_{n}.json", f"{SLUG}/pulls/{n}", False),
                               (f"comments_{n}.json", f"{SLUG}/issues/{n}/comments?per_page=100", True),
                               (f"reviews_{n}.json", f"{SLUG}/pulls/{n}/reviews?per_page=100", True)]:
            d, e = api(path, pg)
            if e:
                fails.append(f"{path}: {e}"); continue
            if pg:
                d = [x for page in d for x in page]
            save(a.cache, name, d)
        try:
            head = json.load(open(os.path.join(a.cache, f"pr_{n}.json")))["head"]["sha"]
        except Exception:
            continue
        d, e = api(f"{SLUG}/commits/{head}/check-runs?filter=all&per_page=100", True)
        if e:
            fails.append(f"check-runs {head}: {e}"); continue
        runs = [r for page in d for r in page.get("check_runs", [])]
        save(a.cache, f"checks_{head}.json", runs)
    rs, e = api(f"{SLUG}/rulesets")
    if e:
        fails.append(f"rulesets: {e}")
    else:
        full = []
        for r in rs:
            d, e2 = api(f"{SLUG}/rulesets/{r['id']}")
            if e2:
                fails.append(f"rulesets/{r['id']}: {e2}")
            else:
                full.append(d)
        save(a.cache, "rulesets.json", full)
    d, e = api(f"{SLUG}/issues/3394")
    if e:
        fails.append(f"issues/3394: {e}")
    else:
        save(a.cache, "issue_3394.json", d)
    d, e = api(f"{SLUG}/issues/3394/comments?per_page=100", True)
    if e:
        fails.append(f"issues/3394/comments: {e}")
    else:
        save(a.cache, "issue_3394_comments.json", [x for p in d for x in p])
    save(a.cache, "api_failures.json", fails)
    print(f"RESULT merges={len(merges)} count")
    print(f"RESULT prs_fetched={len(prs)} count")
    print(f"RESULT api_failures={len(fails)} count")
    for f in fails:
        print("API_FAILURE", f)


if __name__ == "__main__":
    main()
