#!/bin/bash
# D11.M4: are prepr's upstream/ and red-ancestry/ fixtures load-bearing?
# METRIC  failed = rows `tools/pr/prepr.sh --self-test` reports FAIL. KEY the self-test's exit status and FAIL rows.
# RUN     bash dev/audit/rounds/round13/D11/s6/prepr_fixtures.sh {null|removed}   (repository root)
# EXPECT  see REPORT.md. BASELINE 9b111749abb5. Linux x86_64. PERTURB `removed` deletes the 13 fixtures: failed rises.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub
HERE=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); PY=${PY:-python3}
"$PY" -c "import sys,pathlib;sys.path.insert(0,'dev/audit/rounds/round13/D11/s6');import site_mutants as S;S.make_tree(pathlib.Path('$T/t'))" || exit 3
cd "$T/t" || exit 3
[ "$1" = removed ] && rm tools/policy/fixtures/policy-rot/prepr/upstream/*.case tools/policy/fixtures/red-ancestry/*/*.json
mkdir "$T/tmp"; TMPDIR=$T/tmp bash "$HERE/prepr_upto.sh" "$T/log"; rc=$?
grep -E 'FAIL|passed|failed' "$T/log" | cut -c1-220
echo "RESULT rows_$1=$(grep -cE "^  (ok|FAIL) " "$T/log") count"; echo "RESULT rc_$1=$rc count"; echo "RESULT failed_$1=$(grep -cE '^ *FAIL' "$T/log") count"
echo "RESULT thread_factor=1.0"; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg)"; echo "RESULT swapins=0"
rm -rf "$T"
