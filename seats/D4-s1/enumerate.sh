#!/bin/bash
# D4.M1's universe, one "state<TAB>language" per line. Run from the export root: REPO=<git repo> bash dev/audit/rounds/round13/D4/s1/enumerate.sh
L=$(python3 tools/audit/check_scopes.py --repo "$REPO" --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --population | awk -F'\t' '$1=="language"{print $3}' | tr ',' ' ')
for s in $(node tests/card_drift.mjs --list); do for l in $L; do printf '%s\t%s\n' "$s" "$l"; done; done
