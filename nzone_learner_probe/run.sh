#!/bin/bash
# nzone_learner_probe/run.sh [features|suites|score]: run from the repository root; each part prints its own lines.
# features: tests/features.py on the head, then with each of two lines broken; a non-zero rc with FAIL lines means killed.
export PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
PY=${PY:-python3}; C=custom_components/heatpump_optimizer/coordinator.py
one() {
  "$PY" "$1" > "/tmp/zl.$2" 2>&1
  echo "$2 $1 rc $? ok $(grep -c '^  ok' "/tmp/zl.$2") fail $(grep -c '^  FAIL' "/tmp/zl.$2")"
  grep '^  FAIL' "/tmp/zl.$2" | head -6 | cut -c1-220
}
if [ -z "$1" ] || [ "$1" = features ]; then
  one tests/features.py head
  n=0
  for m in 'if loss_residual_rejected(residual, "house heat loss"):|if False:' '"lower_floor_loss_learned": lower.samples > 0,|"lower_floor_loss_learned": lower.samples >= 0,'; do
    "$PY" -c 'import sys; p, a, b = sys.argv[1:]; s = open(p).read(); assert s.count(a) - 1 == 0, a; open(p, "w").write(s.replace(a, b))' "$C" "${m%%|*}" "${m##*|}" || exit 1
    n=$((n + 1)); echo "mutant $n: ${m%%|*} -> ${m##*|}"; one tests/features.py "mutant$n"; git checkout -q -- "$C"
  done
fi
if [ -z "$1" ] || [ "$1" = suites ]; then
  for f in features_model features_actuation features_inputs features_cycle features_surface entities guard_pins dst_checks env_drift structure doc_claims typing_ruler class_ratchet finite_boundary assistant; do
    [ -f "tests/$f.py" ] && one "tests/$f.py" "$f"
  done
fi
if [ -z "$1" ] || [ "$1" = score ]; then
  for b in 4549481ee7ca2b6246b268823419e60d350aef53 4230235afbe0edc4e69dd97d00a50e8d09b10683; do echo "score against $b"; "$PY" tools/audit/archscore/score.py --diff "$b" HEAD~1 2>&1 | tail -25; done
fi
