#!/bin/bash
# D11-s7-01's seam rule as written: step_fail.py with and without --pipefail, then the swallowed rows only the first has. Run: bash v1_step_fail.sh
cd $HOME/audit-r13-D11-s7; D=dev/audit/rounds/round13/D11/s7; W=$HOME/work; export PYTHONPATH=tests/hastub; rm -f $W/sfA.tsv $W/sfB.tsv
python3 $D/step_fail.py --out $W/sfA.tsv >$W/sfA.log 2>&1 & python3 $D/step_fail.py --pipefail --out $W/sfB.tsv >$W/sfB.log 2>&1 & wait
grep RESULT $W/sfA.log $W/sfB.log | sed 's#.*/##'; comm -23 <(grep swallowed $W/sfA.tsv | cut -f1-3 | sort -u) <(grep swallowed $W/sfB.tsv | cut -f1-3 | sort -u)
