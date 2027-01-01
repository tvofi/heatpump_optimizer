#!/usr/bin/env python3
"""D13.M5 / round 13 -- what CI seconds a merge spends, and which of them governance_cost.py reads.

METRIC: (a) governance_cost.py's own rows over every merge of the window; (b) job seconds per
merge by job id and surface; (c) the seconds of runs that a merged pull request or main
started in the window and that none of the instrument's three surfaces holds, by event.
KEY: the check run's delivered name, times and suite id, never the workflow file's text.
HOOKS: tools/audit/round4/D11/governance_cost.py main/executions/on_main/earlier/seconds/GOV.
COMMAND (repo root; ciwindow.py first fills the cache):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m5_cost.py
  D13S3_PERTURB=<job id>[,...] moves those ids across GOV (perturbation).
EXPECTED: see REPORT.md (closed window: exact). BASELINE 9b111749ab. MACHINE: any, no CPU claim.
"""
import collections
import importlib
import json
import os
import statistics as st

import ciwindow as W
W.install()
L = W.L
G = importlib.import_module("governance_cost")


def main():
    for j in filter(None, os.environ.get("D13S3_PERTURB", "").split(",")):
        G.GOV ^= {j}
    real_git = L.git  # the window's main is the baseline's, not a later fetch's
    L.git = lambda *a, **k: real_git(*[W.BASE if x == "origin/main" else x for x in a], **k)
    print("== governance_cost.main() ==")
    G.main()
    if os.environ.get("D13S3_ROWS_ONLY"):
        return
    print("== by job ==")
    prs = L.merged_prs(W.START)
    win = sorted(n for n, p in prs.items() if W.START <= p["mergedAt"] <= W.END)
    fp = W.first_parent()
    held = {s for s, _ in fp}
    window = [s for s, t in fp if W.START <= t <= W.END]
    heads = {n: G.executions(prs[n]["headRefOid"]) for n in win}
    print("heads unread:", [n for n, r in heads.items() if r is None])
    L.result("heads_read", sum(r is not None for r in heads.values()))
    seen = {prs[n]["headRefOid"] for n in win} | held
    early = {n: G.earlier(n, seen) for n in win}
    L.result("merges_with_every_earlier_head_read", sum(r is not None for r in early.values()))
    onmain = {s: G.on_main(s) for s in window}
    L.result("main_commits_read", sum(r is not None for r in onmain.values()))
    tab = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for i, surface in enumerate((heads, early, onmain)):
        for rs in surface.values():
            for c in rs or []:
                tab[L.bare(c["name"])][i] += G.dur(c)
    print(f"{'job':34}{'gov':>4}{'head':>8}{'earlier':>9}{'main':>8}  s/merge")
    for j, v in sorted(tab.items(), key=lambda x: -sum(x[1])):
        print(f"{j[:33]:34}{'G' if j in G.GOV else '':>4}" + "".join(f"{x / len(win):9.1f}" for x in v))
    tot = {n: sum(G.seconds(heads[n] or [])) + sum(G.seconds(early[n] or [])) for n in win}
    commits = {n: len({c["sha"] for pg in L.api(f"{W.R}/pulls/{n}/commits?per_page=100", True) for c in pg} - held) for n in win}
    v = sorted(tot.values())
    L.result("pr_seconds_median", round(st.median(v)), "s")
    L.result("pr_seconds_max", round(v[-1]), "s")
    L.result("pr_seconds_top_decile_share", round(sum(v[-len(v) // 10:]) / sum(v), 3))
    L.result("pr_commits_mean", round(st.mean(commits.values()), 2))

    print("== what no surface holds ==")
    runs = [r for r in W.day_runs() if W.START <= r["created_at"] <= W.END]
    suites = {c["check_suite"]["id"] for sf in (heads, early, onmain) for rs in sf.values() for c in rs or []}
    ran = [r for r in runs if r["conclusion"] not in ("skipped", None)]
    out = [r for r in ran if r["check_suite_id"] not in suites]
    L.result("runs_in_window", len(ran))
    L.result("runs_on_no_surface", len(out))
    merged_refs = {prs[n]["headRefName"] for n in win}
    kinds = collections.Counter()
    for r in out:
        where = "main" if r["head_branch"] == "main" else "merged-PR branch" if r["head_branch"] in merged_refs else "other branch"
        kinds[(r["event"], r["path"].split("@")[0].rsplit("/", 1)[-1], where)] += 1
    for k, n in kinds.most_common():
        print(f"  {n:6} {k}")
    json.dump([[r["head_sha"], r["event"], r["path"], r["head_branch"], r["check_suite_id"], r["created_at"]] for r in out],
              open(W.CACHE / "uncounted_runs.txt", "w"))
    L.footer()


if __name__ == "__main__":
    main()
