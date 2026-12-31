#!/usr/bin/env python3
"""D13.M4 / round 13 -- DORA's four keys by job, and the reverts the change-failure rate must add.

METRIC: dora_keys.py's own RESULT lines over the window; then the merges that a descending
main commit saying "This reverts commit <sha>", or a merged `Revert "..."` pull request,
names (the merge, or a commit it merged), and how many of those the instrument counts failed.
KEY: the delivered check-run name; for a revert, the sha its message names.
HOOKS: dev/audit/rounds/round4/D11/dora_keys.py main/merge_state/load_exclusions.
COMMAND (repo root; ciwindow.py first fills the cache):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m4_dora.py
  D13S3_EXCLUDE=<job id>[,...] adds those ids to the exclusion list in memory (perturbation).
EXPECTED: see REPORT.md (closed window: exact). BASELINE 9b111749ab. MACHINE: any, no CPU claim.
"""
import importlib
import os
import re

import ciwindow as W
W.install()
L = W.L
fp = W.first_parent()
SINCE = os.environ.setdefault("D13_SINCE", next(s for s, t in fp if t < W.START))
HEAD = os.environ.setdefault("D13_HEAD", next(s for s, t in fp if t <= W.END))
D = importlib.import_module("dora_keys")


def main():
    listing = [r for r in W.day_runs() if r["event"] == "push" and r["head_branch"] == "main"]
    served = L.api
    L.api = lambda path, paginate=False, cache=True: (
        [{"workflow_runs": listing}] if "branch=main&event=push" in path else served(path, paginate, cache))
    load, extra = D.load_exclusions, {j: {"reason": "perturbation"} for j in filter(None, os.environ.get("D13S3_EXCLUDE", "").split(","))}
    D.load_exclusions = lambda root=None, key="excluded_jobs": {**load(root, key), **(extra if key == "excluded_jobs" else {})}
    states = []
    real_state = D.merge_state
    D.merge_state = lambda names, gate, drop=(): states.append((frozenset(names), gate, real_state(names, gate, drop))) or states[-1][2]
    print("dora_keys exit", D.main())
    import collections
    print("gate conclusion x state (unexcluded call first):", collections.Counter((g, s) for _, g, s in states[:len(states) // 2]))

    print("== reverts ==")
    log = L.git("log", f"{SINCE}..{HEAD}", "--format=%H%x1f%P%x1f%s%x1f%b%x1e")
    commits = [c.strip("\n").split("\x1f") for c in log.split("\x1e") if c.strip()]
    merges = {s for s, t in fp if W.START <= t <= W.END}
    prs = L.merged_prs(W.START)
    num = {p["mergeCommit"]["oid"]: n for n, p in prs.items()}
    named = {}
    for sha, parents, subj, body in commits:
        for hit in re.findall(r"This reverts commit ([0-9a-f]{7,40})", body):
            full = L.git("rev-parse", "--verify", "-q", hit + "^{commit}").strip()
            named.setdefault(full or hit, []).append((sha[:10], subj))
    L.result("commits_in_window", len(commits))
    L.result("revert_commits_named", len(named))
    owner = {}
    for m in merges:
        for c in L.git("rev-list", f"{m}^1..{m}").split():
            owner[c] = m
    hits = {}
    for full, by in named.items():
        m = owner.get(full)
        rm = owner.get(L.git("rev-parse", by[0][0]).strip())
        print(f"  {full[:10]} merged by #{num.get(m)} reverted by {by} in #{num.get(rm)}", "same pull request" if m == rm else "")
        if m and m != rm:
            hits[m] = by
    rp = [(n, p["title"]) for n, p in prs.items() if re.match(r'(?i)revert\b', p["title"]) and W.START <= p["mergedAt"] <= W.END]
    print("  merged Revert pull requests:", rp)
    L.result("merges_failed_by_revert", len(hits))
    L.result("merged_revert_prs", len(rp))


if __name__ == "__main__":
    main()
