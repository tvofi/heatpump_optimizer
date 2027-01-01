#!/bin/sh
# wrapper: runs the finding's command, prints its count as a RESULT line
F=$(mktemp)
PYTHONPATH=tests/hastub REPO="$HOME/work/repo" python3 dev/audit/rounds/round13/D5/s2/comment_check.py "$@" --out "$F"
echo "RESULT features_units=$(awk -F'\t' '$6!="-"' "$F" | grep -c ^tests/features_actuation.py) units"
rm -f "$F"
