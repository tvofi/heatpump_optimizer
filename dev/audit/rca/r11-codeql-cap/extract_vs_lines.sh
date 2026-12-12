#!/usr/bin/env bash
# Joins phases.out with tests/features.py's line count at each job's head.
# Usage, from the repository root:
#   bash dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh > extract_vs_lines.out
# The head is read from the job (gh api .../actions/jobs/<id>). The eval
# column is the job's end (or cancel) minute less the minute query 6 of 52
# finished: the evaluation time on a finished job, a lower bound on a
# cancelled one.
set -euo pipefail
REPO=${REPO:-tvofi/heatpump_optimizer}
DIR=$(dirname "$0")
printf 'job\thead\tfeatures_py_lines\tfeatures_s\teval_min_after_q6\tended\n'
tail -n +2 "$DIR/phases.out" | while IFS=$'\t' read -r log _start fs _ex _qa _done q6 _last end; do
  job=${log%.log}
  sha=$(gh api "repos/$REPO/actions/jobs/$job" -q '.head_sha' | cut -c1-10)
  lines=$(git show "$sha:tests/features.py" | wc -l | tr -d ' ')
  ev=$(python3 -I -c "print(round(${end#*@} - $q6, 1))")
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$job" "$sha" "$lines" "$fs" "$ev" "${end%@*}"
done
