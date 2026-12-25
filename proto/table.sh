#!/bin/bash
# table.sh SCRIPT TREE NAME BUDGET: SCRIPT is run.py (51 rows), setups.py (54) or matrix.py (432; EXTRA=1 the 24 pairs); four shards into out/NAME.jsonl.
# TREE is an absolute path to batch D 49013a0abf merged with 858965462243, spike.patch applied. BUDGET in units, or none.
cd "$(dirname "$0")" && for i in 0 1 2 3; do PYTHONDONTWRITEBYTECODE=1 python3 "$1" "$2" "out/$3.jsonl" "$4" "$i/4" & done; wait
