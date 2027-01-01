#!/bin/bash
# V2 for D7-s3-06 (and the slot B control for 10): features.py on a copy whose ONLY change is the defrost short cut
# comparing all four corners. Starts once the mutant features run is done, so at most 4 suites share the 4 cores.
# Run: bash v2_defrostfix.sh
until grep -q '^mut features ' $HOME/verify-D7-3/slotb/summary.txt; do sleep 10; done
[ -d $HOME/work/fix ] || cp -r $HOME/work/clean $HOME/work/fix
cd $HOME/work/fix && python3 - <<'P'
p='custom_components/heatpump_optimizer/defrost.py'; s=open(p).read(); a='f00 == f10 == f01:'
assert s.count(a)==1; open(p,'w').write(s.replace(a,'f00 == f10 == f01 == f11:'))
P
PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/features.py > $HOME/work/slotb.fix.features.log 2>&1
echo "fix features rc=$? fails=$(grep -cE '^ *FAIL' $HOME/work/slotb.fix.features.log)" >> $HOME/verify-D7-3/slotb/summary.txt
