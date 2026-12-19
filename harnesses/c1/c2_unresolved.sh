#!/usr/bin/env bash
# C2: names in chunk1 harness comments that do not resolve at the tree.
# Each row (path | symbol def | workflow job | file:line holding the named def): file whose comment names it | the needle (must still be in that file) | the check.
# A row counts when the needle is still in the file and its target does not resolve.
# usage: bash c2_unresolved.sh ROOT
set -uo pipefail
root=$1; H=dev/audit/harnesses; n=0
row() { # file needle kind target [defining-file]
  local f=$1 needle=$2 kind=$3 tgt=$4 def=${5:-}
  grep -qF -- "$needle" "$root/$f" || { echo "gone   $f :: $needle"; return; }
  case $kind in
    path) test -e "$root/$tgt" && ok=1 || ok=0 ;;
    sym)  grep -qE "^\s*def $tgt\b|^$tgt\s*=" "$root/$def" && ok=1 || ok=0 ;;
    line) sed -n "${def}p" "$root/$tgt" | grep -q "def _fold_flow_lift" && ok=1 || ok=0 ;;
    job)  python3 -I -c "import sys,yaml; sys.exit(0 if '$tgt' in yaml.safe_load(open('$root/$def'))['jobs'] else 1)" && ok=1 || ok=0 ;;
  esac
  if [ $ok = 1 ]; then echo "ok     $f :: $needle"; else echo "UNRES  $f :: $needle"; n=$((n+1)); fi
}
row $H/ci-version-edit/pr_contract_shapes.py "invokes tools/audit/prepr.sh" path tools/audit/prepr.sh
row $H/ci-version-edit/pr_contract_shapes.py 'every `pr-contract` step of .github/workflows/governance.yml' job pr-contract .github/workflows/governance.yml
row $H/k1725_blas_kernel_gap.py "harness contract (tools/audit/README.md)" path tools/audit/README.md
row $H/cop_duty_floor.py "dev/programme/carries/carry-2065.json" path dev/programme/carries/carry-2065.json
row $H/classify_busy_domain.py 'The predicate is ``merge_train.blind_classify_readers``' sym blind_classify_readers tools/audit/seat/merge_train.py
row $H/r10_ci_slim/c7_replay.py "has no prelude.machinery or pins_due" sym pins_due tools/ci/prelude.py
row $H/r10_codescan_wait_race.py "so prelude.wait_earlier waits for nothing" sym wait_earlier tools/ci/prelude.py
row $H/r10_cop_gate_vent.py "_fold_flow_lift (coordinator.py:878)" line custom_components/heatpump_optimizer/coordinator.py 878
# null controls: names in the same comments that do resolve
row $H/r10_ci_slim/c7_replay.py "has no prelude.machinery" sym machinery tools/ci/prelude.py
row $H/k1725_blas_kernel_gap.py "optimality.py's _loose_ms_7" sym _loose_ms_7 tests/optimality.py
row $H/archscore_shape_family_coverage.py "tools/audit/archscore/metrics/shapes.py" path tools/audit/archscore/metrics/shapes.py
echo "RESULT unresolved=$n"
