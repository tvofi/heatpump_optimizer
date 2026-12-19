#!/usr/bin/env python3
# Purpose: size and direction of the policy corpus over the D11 window --
#   lines added per line deleted, summed over first-parent merge diffs
#   (M^1..M) restricted to the corpus `policy_lint.mjs --corpus-filter` prints
#   at the baseline, plus per-file net growth.
# Metric: RESULT added_per_deleted = sum(added)/sum(deleted) over corpus files,
#   first-parent merges in (since, baseline]; counts keyed on git numstat of
#   the merge's first-parent diff (the change the merge delivered to main).
# Command: python3 dev/audit/rounds/round12/D11/s2/corpus_direction.py
#   [--since 2026-12-12T14:15:42Z] [--ref 20d2f3a9e5] [--corpus-file F]
# Count key: numstat line counts per (merge, corpus path); binary rows skipped.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
# Expected at baseline: see RESULT lines (exact, contention-immune counts).
import argparse
import subprocess
import sys


def git(*a):
    return subprocess.run(['git', *a], check=True, capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', default='2026-12-12T14:15:42Z')
    ap.add_argument('--ref', default='20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674')
    ap.add_argument('--corpus-file', default=None,
                    help='one path per line; default: git ls-files | policy_lint --corpus-filter')
    args = ap.parse_args()
    if args.corpus_file:
        corpus = [l.strip() for l in open(args.corpus_file) if l.strip()]
    else:
        files = git('ls-files')
        corpus = subprocess.run(['node', 'tools/policy/policy_lint.mjs', '--corpus-filter'],
                                input=files, capture_output=True, text=True, check=True).stdout.split()
    merges = git('log', '--first-parent', '--merges', f'--since={args.since}', '--format=%H', args.ref).split()
    added = deleted = touching = 0
    per_file = {}
    for m in merges:
        out = git('diff', '--numstat', f'{m}^1', m, '--', *corpus)
        if out.strip():
            touching += 1
        for line in out.splitlines():
            a, d, p = line.split('\t', 2)
            if a == '-':
                continue
            added += int(a)
            deleted += int(d)
            pa, pd = per_file.get(p, (0, 0))
            per_file[p] = (pa + int(a), pd + int(d))
    grew = sum(1 for a, d in per_file.values() if a > d)
    shrank = sum(1 for a, d in per_file.values() if a < d)
    for p, (a, d) in sorted(per_file.items(), key=lambda kv: -(kv[1][0] - kv[1][1])):
        print(f'FILE {p} +{a} -{d} net={a - d}')
    print(f'RESULT corpus_files={len(corpus)} count')
    print(f'RESULT merges_in_window={len(merges)} count')
    print(f'RESULT merges_touching_corpus={touching} count')
    print(f'RESULT lines_added={added} lines')
    print(f'RESULT lines_deleted={deleted} lines')
    ratio = (added / deleted) if deleted else float('inf')
    print(f'RESULT added_per_deleted={ratio:.3f} ratio')
    print(f'RESULT files_grew={grew} count')
    print(f'RESULT files_shrank={shrank} count')
    return 0


if __name__ == '__main__':
    sys.exit(main())
