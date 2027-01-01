#!/bin/sh
# wrapper: led.sh <file> [--perturb]. Runs ledger_m4.py for <file> and prints its false_units[<file>] count as
# false_units (the batch parser reads no brackets); ledger_m4 prints no line for a count of 0, so print 0 when the run completed.
h=dev/audit/rounds/round13/D5/s8/ledger_m4.py
if [ "$2" = --perturb ]; then o=$(PYTHONPATH=tests/hastub python3 $h --file "$1" --perturb "$1") || exit 1
else o=$(PYTHONPATH=tests/hastub python3 $h --file "$1") || exit 1; fi
printf '%s\n' "$o" | grep -E '^RESULT (false_total|load1|thread_factor|units|anchors_failed)='
printf '%s\n' "$o" | grep -q '^RESULT false_total=' || exit 1
n=$(printf '%s\n' "$o" | grep -F "RESULT false_units[$1]=" | sed 's/^[^=]*=//; s/ .*//')
echo "RESULT false_units=${n:-0} units"
