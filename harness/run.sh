#!/bin/sh
S=$(cd "$(dirname "$0")/.." && pwd)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for t in base head; do
  for k in 0 1 2; do python3 $S/h/plans.py $S/$t $k 3 $S/h/$t.$k.jsonl > $S/h/$t.$k.log 2>&1 & done
  wait; cat $S/h/$t.[012].jsonl > $S/h/$t.jsonl; echo "$t done"
done
python3 $S/h/plans.py $S/base 0 1 $S/h/null.jsonl 0,1,2,3,h1_dhw200_valved300,h5_2floor_rad_over_slab,h6_3groups_dhw_valved,h8_wood_2tank_4way > $S/h/null.log 2>&1
echo ALL DONE
