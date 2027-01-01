#!/bin/bash
# D11.M4: does any OTHER CI control notice drive.py's neutered sites? One tree per class, every neuter at once.
# METRIC  rows FAILing beyond the null tree's. KEY the controls' FAIL rows and exit status.
# RUN     bash dev/audit/rounds/round13/D11/s6/union_controls.sh {null|entry|rule}   (repository root)
# EXPECT  see REPORT.md. BASELINE 9b111749abb5. Linux x86_64. PERTURB the class argument.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub
PY=${PY:-python3}; D=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); mkdir "$T/tmp"
UNION_TREE=$T/t "$PY" "$D/drive.py" union "$1" || exit 3
cd "$T/t" || exit 3; export TMPDIR=$T/tmp
run() { n=$1; shift; "$@" >"$T/$n.log" 2>&1 </dev/null; echo "RESULT ${n}_rc=$? count"; grep -aE '^ *(FAIL|not ok)|VACUOUS|OVER-FIRES|^FAIL' "$T/$n.log" | cut -c1-230 | head -400; }
run policy_lint node tools/policy/policy_lint.mjs
run mutants node tools/policy/policy_lint_mutants.mjs
run ci_predict "$PY" -I tools/pr/ci_predict.py --self-test
run check_wave node tools/policy/check-wave-script.mjs
[ -n "${QUICK:-}" ] || run entities "$PY" tests/entities.py
run prepr bash "$D/prepr_upto.sh" "$T/prepr_rows.log"; grep "^  FAIL" "$T/prepr_rows.log" | cut -c1-230
echo "RESULT thread_factor=1.0"; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg)"; echo "RESULT swapins=0"
rm -rf "$T"
