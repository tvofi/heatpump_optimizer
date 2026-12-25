#!/usr/bin/env bash
# Fetch every successful `mutation-ledger (K)` shard log of the non-push
# nightly runs created on or after SINCE, keeping only the drain lines.
#   bash fetch_drain_logs.sh OUT_DIR [SINCE] [REPO]
# Writes OUT_DIR/<run>-<job>.log and OUT_DIR/index.tsv (run, head sha, job).
# `gh run list --limit 200` counts push runs too, so a long window is cut at
# the 200 newest runs of every event; the record names the window it got.
set -euo pipefail
out=${1:?OUT_DIR}; since=${2:-2026-11-01}; repo=${3:-tvofi/heatpump_optimizer}
mkdir -p "$out"; : > "$out/index.tsv"
gh run list --repo "$repo" --workflow nightly.yml --limit 200 --created ">=$since" \
  --json databaseId,event,headSha \
  --jq '.[] | select(.event != "push") | [.databaseId, .headSha] | @tsv' |
while IFS=$'\t' read -r run sha; do
  for job in $(gh run view "$run" --repo "$repo" --json jobs --jq \
      '.jobs[] | select(.name | startswith("mutation-ledger (")) | select(.conclusion == "success") | .databaseId'); do
    f="$out/$run-$job.log"
    [ -s "$f" ] || gh run view --repo "$repo" --job "$job" --log |
      python3 -I -c '
import sys
for line in sys.stdin:
    parts = line.split("\t", 2)
    text = parts[2] if len(parts) == 3 else line
    if "DRAIN" in text or " -- " in text:
        sys.stdout.write(text)
' > "$f"
    printf '%s\t%s\t%s\n' "$run" "$sha" "$job" >> "$out/index.tsv"
  done
done
wc -l < "$out/index.tsv"
