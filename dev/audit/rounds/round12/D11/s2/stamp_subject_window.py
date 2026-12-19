#!/usr/bin/env python3
# Purpose: whether policy_lint.mjs's window enumerator (mergedPRsFromWindow ->
#   fetchPullsBySha -> resolvePrFromCommit) reads a stamp commit's free-text
#   subject suffix `(#N)` as a pull-request merge, which confirmGapMerge then
#   cannot confirm, so --stats (and --record/--sunset, same enumerator) abort
#   the whole window.
# Metric: RESULT stamp_commits_resolved_as_pr = first-parent NON-merge commits in
#   (since, ref] for which tools/policy/policy_lint.mjs:resolvePrFromCommit(subject, [])
#   returns a PR number (the offline half: the API's /commits/<sha>/pulls answers
#   [] for a stamp commit, so it falls through to the subject).
#   With --online: RESULT stats_window_prs = N in the `STATS: N merged pull
#   request(s)` line --stats prints, RESULT histogram_printed = 1 if the verdict
#   table was printed, RESULT git_merges = first-parent merges in the same window.
# Command: python3 dev/audit/rounds/round12/D11/s2/stamp_subject_window.py [--online]
#   (env HPO_PLANDATA set to a private temp dir; --online makes ~4 REST GETs per merge)
# Count key: the PR number resolvePrFromCommit itself returns; the N --stats prints.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (window since dc0facba,
#   the last first-parent commit before 2026-12-12T14:15:42Z). Linux sandbox.
# Expected at baseline: stamp_commits_resolved_as_pr=1 (62a4f29, v10.4.10);
#   online: stats_window_prs=1, histogram_printed=0, git_merges=116.
# Perturbation: in resolvePrFromCommit, return null for a subject matching
#   /^v\d+\.\d+\.\d+: stamp / before the subject regexes ->
#   stamp_commits_resolved_as_pr=0; online stats_window_prs=116, histogram_printed=1.
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

SINCE = 'dc0facbae733e874449a7733d8f349964c8c68a0'


def git(*a):
    return subprocess.run(['git', *a], check=True, capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', default=SINCE)
    ap.add_argument('--ref', default='origin/main')
    ap.add_argument('--online', action='store_true')
    a = ap.parse_args()
    rows = []
    for line in git('log', '--first-parent', '--format=%H%x09%P%x09%s', f'{a.since}..{a.ref}').splitlines():
        sha, parents, subj = line.split('\t', 2)
        if len(parents.split()) == 1:
            rows.append({'sha': sha, 'subject': subj})
    js = ("import {resolvePrFromCommit} from './tools/policy/policy_lint.mjs';"
          "const rows=JSON.parse(process.argv[1]);"
          "console.log(JSON.stringify(rows.map(r=>({sha:r.sha,res:resolvePrFromCommit(r.subject,[])}))))")
    out = subprocess.run(['node', '--input-type=module', '-e', js, json.dumps(rows)],
                         capture_output=True, text=True, check=True).stdout
    res = json.loads(out.strip().splitlines()[-1])
    hits = [r for r in res if r['res']]
    for h in hits:
        print(f"HIT {h['sha'][:10]} -> #{h['res']['pr']} ({h['res']['source']})")
    print(f'RESULT first_parent_nonmerge_commits={len(rows)} count')
    print(f'RESULT stamp_commits_resolved_as_pr={len(hits)} count')
    if a.online:
        merges = len(git('rev-list', '--first-parent', '--merges', f'{a.since}..{a.ref}').split())
        with tempfile.TemporaryDirectory() as td:
            p = subprocess.run(['node', 'tools/policy/policy_lint.mjs', '--stats', '--since', a.since,
                                '--window-cache', os.path.join(td, 'w.json')], capture_output=True, text=True)
        m = re.search(r'^STATS: (\d+) merged pull request', p.stdout, re.M)
        print(f"RESULT stats_window_prs={m[1] if m else 'NA'} count")
        print(f"RESULT histogram_printed={1 if 'verdict class (PRs / entries)' in p.stdout else 0} bool")
        print(f'RESULT git_merges={merges} count')
    return 0


if __name__ == '__main__':
    sys.exit(main())
