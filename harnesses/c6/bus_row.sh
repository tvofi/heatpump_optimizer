#!/usr/bin/env bash
# C1: bus.sh comments that say `dispatch` refuses a head lacking its delivery row,
# counted only while the dispatch() function body reads no ROW_DIR / delivery row.
# usage: bus_row.sh ROOT
f="$1/tools/audit/seat/bus.sh"
claims=$(grep -cE '^\s*#.*`dispatch`( now)? refuses a head (that carries no|without its own)' "$f")
reads=$(awk '/^dispatch\(\) *\{/{on=1} on&&/^\}/{on=0} on&&!/^\s*#/' "$f" | grep -cE 'ROW_DIR|delivery/')
echo "claims=$claims dispatch_row_reads=$reads"
if [ "$reads" -gt 0 ]; then n=0; else n=$claims; fi
echo "RESULT bus_stale_row_claims=$n"
