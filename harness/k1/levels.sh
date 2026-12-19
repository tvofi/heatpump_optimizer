#!/bin/bash
# Attack (b): alternative extra-start levels / random starts on the top cells. Writes levels_<tag>.txt
S=/tmp/claude-0/-home-user-heatpump-optimizer/a577eadb-d075-5ffd-bc76-fd2919d6461f/scratchpad; cd $S/wt1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub
C=""; for p in winter_typical winter_extreme winter_narrow winter_moderate summer_typical summer_negative shoulder flat; do C="$C optimizer.py/$p/twozone-dhw-24h coordinator.py/$p/coord_two_zone thermal_model.py/$p/twozone-24h"; done
run(){ tag=$1; shift; env "$@" python3 dev/audit/rounds/round12/D0/s1/shipj.py $C > $S/v2k1/levels_$tag.txt 2>/dev/null; }
uptime > $S/v2k1/levels_load.txt
for spec in "base X=1" "l40 V2_LEVEL=0.4" "l60 V2_LEVEL=0.6" "l75 V2_LEVEL=0.75" "l90 V2_LEVEL=0.9" "l100 V2_LEVEL=1.0" "r1 V2_RAND=1" "r2 V2_RAND=2" "r3 V2_RAND=3"; do
  set -- $spec; run $1 $2 &
  while [ $(jobs -r | wc -l) -ge 3 ]; do sleep 1; done
done; wait
uptime >> $S/v2k1/levels_load.txt
