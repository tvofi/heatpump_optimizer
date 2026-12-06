#!/bin/bash
# V2 staged gate command for mutant_run.py --in-place at main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22.
# Stage 1: cheap closure scripts that the ledger names as killers of neighbouring mutants (stop at first red).
# Stage 2: the full CI gate, GATE_SCOPE=full GOLDEN_MODE=drift (env_drift.py --all), GOLDEN_REF=main^1 (8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a), as CI runs a push to main (GOLDEN_REF=HEAD trips the self-comparison refusal).
cd "$HOME/rv-main" || exit 99
export PYTHONPATH=tests/hastub
D=$HOME/rv-D3/seat/v2; LOG=$D/gate.log
n=$(ls $D/runs 2>/dev/null | wc -l); R=$D/runs/$(printf %02d $n); mkdir -p $R
git diff -U0 > $R/mutant.diff
echo "=== START run=$n $(date -u +%T) load1=$(cut -d' ' -f1 /proc/loadavg) diff=$(grep '^+[^+]' $R/mutant.diff | head -1)" >> $LOG
for s in tests/guard_pins.py tests/features_model.py tests/features_actuation.py tests/features_surface.py tests/features_inputs.py tests/config_flow_steps.py tests/validate.py tests/doc_claims.py tests/block_duty.py tests/edge.py; do
  t0=$(date +%s); python3 $s > $R/$(basename $s).out 2>&1; rc=$?
  echo "run=$n $s rc=$rc $(( $(date +%s)-t0 ))s" >> $LOG
  if [ $rc -ne 0 ]; then echo "=== run=$n KILLED-BY $s" >> $LOG; exit 1; fi
done
t0=$(date +%s)
GATE_SCOPE=full GOLDEN_MODE=drift GOLDEN_REF=8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a bash tests/run.sh > $R/run_sh.out 2>&1; rc=$?
echo "run=$n tests/run.sh(full,drift) rc=$rc $(( $(date +%s)-t0 ))s load1=$(cut -d' ' -f1 /proc/loadavg)" >> $LOG
[ $rc -ne 0 ] && echo "=== run=$n KILLED-BY run.sh: $(grep -E 'FAIL|FAILED' $R/run_sh.out | head -5 | tr '\n' ' ')" >> $LOG
exit $rc
