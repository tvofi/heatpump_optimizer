#!/bin/bash
# one.sh LANE.PY CHECKOUT REC OUT N 'EDIT': one planted edit, four lanes at once
L=$1; O=$4/r$5; S=tests/features_inputs.py; cd $2; mkdir -p $O
export PYTHONPATH=tests:tests/hastub PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 - "$S" "$6" <<'P'
import sys; p, e = sys.argv[1:]; s = open(p).read(); at = s.index('R.section("R11-SEAM-combi-split: the settlement counts'); open(p, "w").write(s[:at] + e + "\n" + s[at:])
P
for k in 1 2 3 4; do (python3 $L lane $S --rec $3 --lane $k/4 --no-verify > $O/$k.txt 2>&1; echo $? > $O/$k.rc) & done; wait
echo "repaired rule, $6: lanes rc $(cat $O/[1-4].rc | tr '\n' ' '), $(cat $O/[1-4].txt | grep -cE '^ +FAIL') FAIL lines"
