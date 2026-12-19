#!/usr/bin/env bash
# D13 k1 offline driver of policy_lint.mjs --stats over the window
# 92d38ecb..20d2f3a9 (665 first-parent commits), its GitHub reads served by
# stub/curl from window.json (fetched live by fetch_window.py, api_failures=0).
# Run from the baseline worktree root, origin/main at 20d2f3a9:
#   bash <harness>/run_stats.sh [--perturb stamp-skip,retry,embedded,group-class,subject-fallback (comma list)] [--fail-once <path-substring>]
# Prints the STATS header, coverage, rounds lines and RESULT classified_merges=<n>
# (the window size of the STATS COVERAGE line; 0 when no histogram prints).
# Instrumented: tools/policy/policy_lint.mjs fetchPullsBySha, ghGet, statsHistogram.
set -euo pipefail
HD=/tmp/claude-0/-home-user-heatpump-optimizer/15846b35-7f06-5ca3-96ee-03b76b140de2/scratchpad/v/k1/fharness
[[ $(git rev-parse origin/main) == 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 ]] || { echo "origin/main is not the baseline"; exit 2; }
PERT=; FAIL=
while [[ $# -gt 0 ]]; do case $1 in --perturb) PERT=$2; shift 2;; --fail-once) FAIL=$2; shift 2;; *) exit 2;; esac; done
export D13_WINDOW=$HD/window.json D13_STATE=$(mktemp -d) HPO_PLANDATA=$(mktemp -d) GITHUB_TOKEN=stub GH_TOKEN=stub
[[ -n $FAIL ]] && export D13_FAIL_ONCE=$FAIL
[[ -f $D13_WINDOW ]] || gunzip -k "$D13_WINDOW.gz"
SRC=tools/policy/policy_lint.mjs
if [[ -n $PERT ]]; then
  SRC=tools/policy/policy_lint_d13p.mjs; trap 'rm -f tools/policy/policy_lint_d13p.mjs' EXIT
  python3 - "$PERT" <<'PY'
import sys
s = open('tools/policy/policy_lint.mjs').read()
R = {
 'stamp-skip': ("    if (resolved.source === 'subject-gap' && !confirmGapMerge(sha, resolved.pr, get, slug)) {\n      return {",
                "    if (resolved.source === 'subject-gap' && !confirmGapMerge(sha, resolved.pr, get, slug)) {\n      continue\n      return {"),
 'retry': ("function ghGet(pathname, token = process.env.GITHUB_TOKEN) {\n",
           "function ghGet(pathname, token = process.env.GITHUB_TOKEN, again = true) {\n  if (again) { const r = ghGet(pathname, token, false); if (r.ok || !/^HTTP 5/.test(r.why)) return r }\n"),
 'group-class': ("function prClass(f) {\n  if (!f) return '(unfetched)'\n",
                 "function prClass(f) {\n  if (!f) return '(unfetched)'\n  if (/^R\\d+-[A-Z0-9]/.test(String(f.title ?? ''))) return 'group'\n"),
 'subject-fallback': ("      const m = String(subject).match(MERGE_SUBJECT_RE)\n",
                      "      const m = MERGE_COMMIT_SUBJECT_RE.exec(String(subject)) || String(subject).match(MERGE_SUBJECT_RE)\n"),
 'embedded': ("      const first = String(body ?? '').trim().split('\\n')[0]\n",
              "      const first = String(body ?? '').trim().split('\\n').find((l) => /^Fix review:/i.test(l.trim()))?.trim().replace(/^(Fix review:\\s+merge\\s+[0-9a-f]{40})\\s.*$/, '$1') ?? ''\n"),
}
for k in sys.argv[1].split(','):
    a, b = R[k]; assert s.count(a) == 1, k
    s = s.replace(a, b)
open('tools/policy/policy_lint_d13p.mjs', 'w').write(s)
PY
fi
out=$(PATH="$HD/stub:$PATH" node "$SRC" --stats --since ${D13_SINCE:-92d38ecb640bd462f2e19c0814d0f0b7df1ee692} 2>&1 || true)
echo "$out" | grep -E '^(  skip +merge-enumeration|STATS|  INFO +\[stats\] \(github api\))' | cut -c1-330
echo "RESULT requests=$(wc -l < "$D13_STATE/ledger") failed_once=$(cat "$D13_STATE/failed" 2>/dev/null || echo none)"
echo "RESULT header_merges=$(echo "$out" | sed -n 's/^STATS: \([0-9]*\) merged.*/\1/p')"
echo "RESULT untyped_class=$(echo "$out" | grep -o '(untyped) [0-9]* of [0-9]*' || echo none) group_class=$(echo "$out" | grep -o 'group [0-9]* of [0-9]*' || echo none)"
echo "RESULT classified_merges=$(echo "$out" | sed -n 's/^STATS COVERAGE: [0-9]* of \([0-9]*\) merged.*/\1/p' | grep . || echo 0)"
echo "RESULT verdict_prs=$(echo "$out" | sed -n 's/^STATS COVERAGE: \([0-9]*\) of .*/\1/p' | grep . || echo 0)"
