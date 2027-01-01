#!/bin/bash
# verify-D10-2: D10-s3-01. One-line PRODUCTION mutation: boost.py/away.py `coord.entry.entry_id` -> `coord.entry.entry_idd` (first site).
# Metric: new mypy --strict errors for it, as shipped (entry: Any) and with the class field typed. Run from the repo root:
#   bash $HOME/verify-D10-2/v_entry_mutation.sh <typing venv>. Expected shipped 0, typed >=1. Machine: linux x86_64, 4 CPU.
VT=$1; W=$(mktemp -d)
arm(){ d=$W/$1; mkdir -p $d; cp -r custom_components $d/; p=$d/custom_components/heatpump_optimizer
 [ $2 = typed ] && { sed -i '144s/entry: Any/entry: HeatPumpOptimizerConfigEntry/' $p/away.py; }
 [ $3 = mut ] && sed -i '0,/coord\.entry\.entry_id/s//coord.entry.entry_idd/' $p/away.py
 (cd $d && $VT/bin/python -m mypy --strict --cache-dir $d/c -p custom_components.heatpump_optimizer > $d.txt 2>&1); echo "RESULT mypy_$1=$(grep -c ' error: ' $d.txt) count"; grep ' error: ' $d.txt | head -3 | cut -c1-200; }
arm shipped_clean any no & arm shipped_mutated any mut & arm typed_mutated typed mut & wait
echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg) load"
