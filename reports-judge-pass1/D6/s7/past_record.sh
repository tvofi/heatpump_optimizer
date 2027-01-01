#!/bin/bash
# past_record.sh <sha> <since tag> [<pr>]: a past commit's own `policy_lint.mjs --record` verdict, one line.
# Metric: merged pull requests the lint of that commit names as having no disposition; with <pr>, that pull request's
# row is taken out of the plan first. Runs in a throwaway clone under $TMPDIR; REPO names the git repository.
# Expected: the `out` pattern of the row in checks.jsonl, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
set -u
d=$(mktemp -d)
git clone -q --shared --no-checkout "$REPO" "$d/r" 2>/dev/null
S=$(git -C "$REPO" rev-parse "$1")
for r in HEAD refs/remotes/origin/main refs/remotes/origin/HEAD refs/heads/main; do git -C "$d/r" update-ref --no-deref "$r" "$S"; done
git -C "$d/r" archive "$1" | tar -x -C "$d/r"
[ -n "${3:-}" ] && sed -i "/^- \[#$3\]/d" "$d/r/docs/plan-2026-09-open-issues.md"
cd "$d/r" && timeout 100 node .claude/workflows/policy_lint.mjs --record --since "$2" 2>&1 |
  grep -oE "merged pull request #[0-9]+|TOTAL.*|[0-9]+ without[^.]*" | tr '\n' ' '
echo
cd / && rm -rf "$d"
