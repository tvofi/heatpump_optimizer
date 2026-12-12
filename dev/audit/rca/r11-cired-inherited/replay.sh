#!/bin/bash
# replay.sh <checkout> <list: pr head at> -> one line per dispatch: the overlay's reading as of the dispatch
cd "$1"; while read pr h at rest; do printf '%s %s %s: ' "$pr" "${h:0:10}" "$at"; out=$(python3 -I dev/audit/rca/inherited_red.py . "$h" --at "$at"); rc=$?; printf '%s' "$out" | sort -u | tr '\n' ' '; echo "rc=$rc"; done < "$2"
