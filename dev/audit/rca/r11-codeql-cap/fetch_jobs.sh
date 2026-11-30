#!/usr/bin/env bash
# Every main push run of ci.yml on PAGES pages of 100, and each run's
# "Analyze (python)" job attempts, as TSV on stdout:
#   run  head  created  job  conclusion  started_at  completed_at
# Usage: PAGES=4 bash dev/audit/rca/r11-codeql-cap/fetch_jobs.sh > jobs.tsv
set -euo pipefail
REPO=${REPO:-tvofi/heatpump_optimizer}
PAGES=${PAGES:-4}
for p in $(seq 1 "$PAGES"); do
  gh api "repos/$REPO/actions/workflows/ci.yml/runs?branch=main&event=push&per_page=100&page=$p" \
    -q '.workflow_runs[] | [.id, .head_sha[0:10], .created_at] | @tsv'
done | while IFS=$'\t' read -r id sha ts; do
  # A transient API error prints a JSON body on stdout: retry, and keep only
  # 7-field rows, so an error never becomes a row. A run still failing after
  # three tries is named on stderr.
  for try in 1 2 3; do
    if out=$(gh api "repos/$REPO/actions/runs/$id/jobs?filter=all&per_page=100" \
      -q ".jobs[] | select(.name | test(\"Analyze \\\\(python\\\\)\"))
          | [\"$id\", \"$sha\", \"$ts\", .id, (.conclusion // \"running\"),
             .started_at, (.completed_at // \"\")] | @tsv" 2>/dev/null); then
      printf '%s\n' "$out" | awk -F'\t' 'NF == 7'
      continue 2
    fi
    sleep 2
  done
  echo "fetch_jobs: run $id unread after 3 tries" >&2
done
