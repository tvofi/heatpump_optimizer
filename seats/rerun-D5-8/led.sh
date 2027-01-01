#!/bin/sh
# wrapper: led.sh <file> [--perturb]. Runs ledger_m4.py and passes its RESULT lines through; ledger_m4 prints no
# false_units line for a file whose count is 0, so print that 0 when the run completed (false_total printed).
h=dev/audit/rounds/round13/D5/s8/ledger_m4.py
if [ "$2" = --perturb ]; then o=$(PYTHONPATH=tests/hastub python3 $h --file "$1" --perturb "$1") || exit 1
else o=$(PYTHONPATH=tests/hastub python3 $h --file "$1") || exit 1; fi
printf '%s\n' "$o"
printf '%s\n' "$o" | grep -q '^RESULT false_total=' || exit 1
printf '%s\n' "$o" | grep -qF "RESULT false_units[$1]=" || echo "RESULT false_units[$1]=0 units"
