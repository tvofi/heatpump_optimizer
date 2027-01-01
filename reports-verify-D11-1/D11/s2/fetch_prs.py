#!/usr/bin/env python3
"""Fetch GitHub's own record of every merged pull request of a window (raw cache, no verdict).

Metric: none by itself; it writes one JSON file per pull request that conformance.py reads.
Run:  python3 dev/audit/rounds/round13/D11/s2/fetch_prs.py --since <ISO> --until <ISO> --out <dir>
      (repository root; `gh api` REST only; resumable: a file already in <dir> is skipped)
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import argparse, concurrent.futures as cf, json, os, subprocess, sys, time

R = "repos/tvofi/heatpump_optimizer"


def api(path, tries=4):
    for i in range(tries):
        p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if p.returncode == 0:
            return json.loads(p.stdout)
        if "HTTP 404" in p.stderr:
            return None
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"{path}: {p.stderr.strip()[:200]}")


def pages(path, key=None):
    out, n = [], 1
    while True:
        d = api(f"{path}{'&' if '?' in path else '?'}per_page=100&page={n}")
        if d is None:
            return out
        d = d[key] if key else d
        out += d
        if len(d) < 100:
            return out
        n += 1


def one(pr, out):
    dst = os.path.join(out, f"{pr['number']}.json")
    if os.path.exists(dst):
        return "cached"
    n, head = pr["number"], pr["head"]["sha"]
    rec = {"pr": {k: pr[k] for k in ("number", "title", "body", "merged_at", "created_at", "merge_commit_sha")}}
    rec["pr"].update(author=pr["user"]["login"], head=head, head_ref=pr["head"]["ref"],
                     labels=[l["name"] for l in pr["labels"]])
    d = api(f"{R}/pulls/{n}")
    rec["detail"] = {k: d[k] for k in ("additions", "deletions", "changed_files", "commits")}
    rec["detail"]["merged_by"] = (d.get("merged_by") or {}).get("login")
    rec["comments"] = [{"user": c["user"]["login"], "at": c["created_at"], "upd": c["updated_at"], "body": c["body"]}
                       for c in pages(f"{R}/issues/{n}/comments")]
    rec["reviews"] = [{"user": (c["user"] or {}).get("login"), "at": c.get("submitted_at"), "state": c["state"],
                       "sha": c["commit_id"], "body": c["body"]} for c in pages(f"{R}/pulls/{n}/reviews")]
    rec["checks"] = [{"name": c["name"], "conclusion": c["conclusion"], "at": c["started_at"],
                      "done": c["completed_at"], "app": c["app"]["slug"], "id": c["id"]}
                     for c in pages(f"{R}/commits/{head}/check-runs?filter=all", "check_runs")]
    with open(dst + ".tmp", "w") as f:
        json.dump(rec, f)
    os.replace(dst + ".tmp", dst)
    return "fetched"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--since", required=True); a.add_argument("--until", required=True)
    a.add_argument("--out", required=True); a.add_argument("--jobs", type=int, default=6)
    a = a.parse_args()
    os.makedirs(a.out, exist_ok=True)
    prs, n = [], 1
    while True:
        d = api(f"{R}/pulls?state=closed&base=main&sort=updated&direction=desc&per_page=100&page={n}")
        prs += [p for p in d if p["merged_at"] and a.since < p["merged_at"] <= a.until]
        if len(d) < 100 or d[-1]["updated_at"] <= a.since:
            break
        n += 1
    print(f"RESULT merged_prs_in_window={len(prs)} count", flush=True)
    bad = 0
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        futs = {ex.submit(one, p, a.out): p["number"] for p in prs}
        for f in cf.as_completed(futs):
            try:
                print(futs[f], f.result(), flush=True)
            except Exception as e:  # reported and counted, never dropped silently
                bad += 1
                print(futs[f], "FAILED", e, flush=True)
    print(f"RESULT fetch_failures={bad} count", flush=True)
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
