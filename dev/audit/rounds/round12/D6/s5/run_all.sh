#!/usr/bin/env bash
# D6-s5: stale_rows.py over every document with a contradicted row, both arms.
# Metric: `<document> <count> <count with --corrected>`, keyed as stale_rows.py states.
# Command (export root): PYTHONPATH=tests/hastub REPO=<git checkout> bash dev/audit/rounds/round12/D6/s5/run_all.sh
# Expected: the values of REPORT.json, second column 0, exact. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; Linux x86_64, 4 cores.
H=$(dirname "$0")
awk -F'\t' '$6=="false"||$6=="stale"{sub(/#.*/,"",$1);print $1}' "$H/LEDGER.tsv" | sort -u | xargs -P 3 -I{} bash -c '
n=$(python3 "$0/stale_rows.py" --file {} | sed -n "s/^RESULT contradicted_sentences=\([0-9]*\).*/\1/p")
z=$(python3 "$0/stale_rows.py" --file {} --corrected | sed -n "s/^RESULT contradicted_sentences=\([0-9]*\).*/\1/p")
echo "RESULT {}=$n sentences corrected=$z"' "$H"
