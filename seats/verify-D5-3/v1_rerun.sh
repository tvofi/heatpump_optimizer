#!/bin/bash
# V1: re-run every finder harness of D5-s3 as its header says, its perturbation and its null control.
# Run from the tree's root: bash ~/verify-D5-3/v1_rerun.sh <outdir>
set -u; O=$1; mkdir -p $O; S=dev/audit/rounds/round13/D5/s3; export PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 D5_OUT=$O/results
cp $S/results_mech.json $O/results_mech.finder.json   # mech.py overwrites it
python3 $S/c1_false.py > $O/c1_all.txt 2>&1 &
(python3 $S/fi_note.py; python3 $S/fi_note.py --fix) > $O/fi.txt 2>&1 &
(python3 $S/c3c4.py | tail -6; echo PLANT; python3 $S/c3c4.py --plant | tail -6) > $O/c3c4.txt 2>&1 &
(python3 $S/mech.py; echo PLANT; python3 $S/mech.py --plant) > $O/mech.txt 2>&1 &
wait
python3 $S/run_checks.py > $O/run_checks.txt 2>&1
# --fix per file: that file goes to 0 and no other count moves
grep -oP 'c1_false\[M\d:\K[^\]]+' $O/c1_all.txt | sort -u | xargs -P4 -I{} sh -c "python3 $S/c1_false.py --fix {} > $O/fix_{}.txt 2>&1"
echo V1-DONE
