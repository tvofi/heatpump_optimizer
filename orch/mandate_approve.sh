#!/usr/bin/env bash
# usage: mandate_approve.sh <pr> <head-sha> <reason>
set -euo pipefail
pr=$1 head=$2 reason=$3
body="Approved by the orchestrator under tvofi's mandate 6893738184 (scope all, in force to 2026-12-15T12:00Z), at head $head. $reason"
live=$(gh api repos/tvofi/heatpump_optimizer/pulls/$pr --jq .head.sha)
[ "$live" = "$head" ] || { echo "#$pr head moved: $live != $head"; exit 3; }
id=$(gh api -X POST repos/tvofi/heatpump_optimizer/pulls/$pr/reviews -f commit_id="$head" -f event=APPROVE -f body="$body" --jq .id)
got=$(gh api repos/tvofi/heatpump_optimizer/pulls/$pr/reviews/$id --jq '[.state,.commit_id,.user.login,.body]|@tsv')
IFS=$'\t' read -r st cid login gb <<<"$got"
[ "$st" = APPROVED ] && [ "$cid" = "$head" ] && [ "$gb" = "$body" ] && echo "#$pr review $id APPROVED at $cid by $login readback=identical" || { echo "#$pr readback MISMATCH: $got"; exit 4; }
