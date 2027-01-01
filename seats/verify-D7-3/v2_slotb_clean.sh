#!/bin/bash
# V2 for D7-s3-10, control: unmutated runs of the scripts that showed FAIL lines on the mutant. Run: bash v2_slotb_clean.sh <script>...
one(){ t=$1; s=$2; cd $HOME/work/$t; b=$(date +%s); SLOTB_MARK=$HOME/verify-D7-3/slotb/$t.$s.mark PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/$s.py > $HOME/work/slotb.$t.$s.log 2>&1
 r=$?; echo "$t $s rc=$r fails=$(grep -c 'FAIL' $HOME/work/slotb.$t.$s.log) marks=$(cat $HOME/verify-D7-3/slotb/$t.$s.mark 2>/dev/null | wc -l) secs=$(($(date +%s)-b))" | tee -a $HOME/verify-D7-3/slotb/summary.txt
 grep FAIL $HOME/work/slotb.$t.$s.log | cut -c1-200 | head -40 > $HOME/verify-D7-3/slotb/$t.$s.fails; }
export -f one
for s in "$@"; do one clean $s; done
