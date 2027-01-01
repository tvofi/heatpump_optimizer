#!/bin/bash
# V2 for D7-s3-10: PRODUCTION mutation in custom_components/heatpump_optimizer/room_source.py: _read_slot_b reads slot A's
# three keys, and notes each call in a marker file. Runs every test script that names slot B (plus features_actuation) on
# the mutated and the unmutated tree. Metric: FAIL lines present only on the mutant, and marker lines written by tests.
# Run: bash v2_slotb.sh   (trees $HOME/work/mut, $HOME/work/clean; 3 at a time)
W=$HOME/work; O=$HOME/verify-D7-3/slotb; mkdir -p $O; [ -d $W/mut ] || cp -r $W/clean $W/mut
cd $W/mut && python3 - <<'P'
import ast,re
p='custom_components/heatpump_optimizer/room_source.py'; s=open(p).read()
f=[n for n in ast.parse(s).body if getattr(n,'name','')=='_read_slot_b'][0]; L=s.splitlines(True)
body=''.join(L[f.lineno-1:f.end_lineno]); new=re.sub(r'ROOM_SOURCE_B_','ROOM_SOURCE_A_',body)
assert new.count('ROOM_SOURCE_A_')==3, new
k=f.body[1].lineno if isinstance(f.body[0],ast.Expr) else f.body[0].lineno
rel=k-f.lineno; nl=new.splitlines(True)
nl.insert(rel,"    import os; open(os.environ.get('SLOTB_MARK','/dev/null'),'a').write('b\\n')\n")
open(p,'w').write(''.join(L[:f.lineno-1])+''.join(nl)+''.join(L[f.end_lineno:]))
print(''.join(nl))
P
one(){ t=$1; s=$2; cd $HOME/work/$t; b=$(date +%s); SLOTB_MARK=$HOME/verify-D7-3/slotb/$t.$s.mark PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/$s.py > $HOME/work/slotb.$t.$s.log 2>&1
 r=$?; echo "$t $s rc=$r fails=$(grep -c 'FAIL' $HOME/work/slotb.$t.$s.log) marks=$(cat $HOME/verify-D7-3/slotb/$t.$s.mark 2>/dev/null | wc -l) secs=$(($(date +%s)-b))" | tee -a $HOME/verify-D7-3/slotb/summary.txt
 grep FAIL $HOME/work/slotb.$t.$s.log | cut -c1-200 | head -40 > $HOME/verify-D7-3/slotb/$t.$s.fails; }
export -f one; : > $O/summary.txt; rm -f $O/*.mark
for s in features_inputs setup_outcomes features_surface features_plan features_actuation config_flow_steps guard_pins entities features; do for t in mut clean; do echo "$t $s"; done; done | xargs -P2 -L1 bash -c 'one "$@"' _
echo SLOTB-DONE
