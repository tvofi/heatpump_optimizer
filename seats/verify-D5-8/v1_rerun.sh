#!/usr/bin/env bash
# V1: re-run every harness of D5-s8 as its header says, with its perturbation. Run from the baseline tree root:
#   bash <dir>/v1_rerun.sh <outdir>     (4 jobs at a time; counts only, contention-immune)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 OUT=$1 S=dev/audit/rounds/round13/D5/s8; mkdir -p "$OUT"
{ for h in delivery_gate cycle_starts pragma_pattern; do echo "$h $h.py"; echo "$h.P $h.py --perturb"; done
  echo "mech mech.py"; echo "mech.P mech.py --perturb-split"; echo "ledger ledger_m4.py"
  python3 - <<'P'
import json
for f in sorted({r['u'].split('#')[0] for r in json.load(open('dev/audit/rounds/round13/D5/s8/false.json'))}): print('ledger.P.'+f.replace('/','_'),'ledger_m4.py --perturb',f)
P
} | xargs -P4 -L1 bash -c 'n=$0; s=$1; shift; python3 $S/$s "$@" >$OUT/$n.out 2>&1; echo "$n rc=$?"'
echo ALL-DONE
