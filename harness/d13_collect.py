#!/usr/bin/env python3
"""D13 r12pre slice 3 -- collector: per first-parent merge in the window, its PR,
the check runs at the merge commit and at the PR head. REST only (GraphQL refused
in the seat), cached under $D13_CACHE. Run from a worktree at the baseline.

COMMAND: D13_CACHE=/path/cache python3 d13_collect.py [SINCE_ISO]
Window: first-parent merge commits of HEAD with committer date >= SINCE (default
2026-12-12T14:15:42Z, seven days before baseline 20d2f3a9e5's committer date).
"""
import json, os, subprocess, sys, pathlib
REPO = "tvofi/heatpump_optimizer"
CACHE = pathlib.Path(os.environ.get("D13_CACHE", "cache")); CACHE.mkdir(parents=True, exist_ok=True)
SINCE = sys.argv[1] if len(sys.argv) > 1 else "2026-12-12T14:15:42Z"
FAIL = []

def api(path, pages=False):
    f = CACHE / (path.replace("/", "_").replace("?", "~").replace("&", "~").replace("=", "-") + ".json")
    if f.exists() and f.stat().st_size:
        return json.loads(f.read_text())
    out = []
    if pages:
        for pg in range(1, 20):
            sep = "&" if "?" in path else "?"
            p = subprocess.run(["gh", "api", f"{path}{sep}per_page=100&page={pg}"], capture_output=True, text=True)
            if p.returncode: FAIL.append((path, p.stderr[:200])); return None
            d = json.loads(p.stdout); out.append(d)
            n = len(d.get("check_runs", d) if isinstance(d, dict) else d)
            if n < 100: break
    else:
        p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if p.returncode: FAIL.append((path, p.stderr[:200])); return None
        out = json.loads(p.stdout)
    f.write_text(json.dumps(out)); return out

def check_runs(sha):
    d = api(f"repos/{REPO}/commits/{sha}/check-runs", pages=True)
    return None if d is None else [c for pg in d for c in pg.get("check_runs", [])]

def main():
    log = subprocess.run(["git", "log", "--first-parent", "--merges", f"--since={SINCE}", "--format=%H %cI %s", "HEAD"],
                         capture_output=True, text=True).stdout.splitlines()
    rows = []
    for line in log:
        sha, date, subj = line.split(" ", 2)
        prs = api(f"repos/{REPO}/commits/{sha}/pulls") or []
        pr = next((p for p in prs if p.get("merge_commit_sha") == sha), prs[0] if prs else None)
        row = {"merge": sha, "date": date, "subject": subj, "pr": pr and pr["number"],
               "title": pr and pr["title"], "author": pr and pr["user"]["login"],
               "head": pr and pr["head"]["sha"], "merged_at": pr and pr.get("merged_at")}
        row["runs_merge"] = check_runs(sha)
        row["runs_head"] = check_runs(row["head"]) if row["head"] else None
        rows.append(row)
    (CACHE / "window.json").write_text(json.dumps(rows))
    print(f"RESULT merges={len(rows)} since={SINCE}")
    print(f"RESULT api_failures={len(FAIL)}")
    for f in FAIL: print("  FAIL", f, file=sys.stderr)

if __name__ == "__main__":
    main()
