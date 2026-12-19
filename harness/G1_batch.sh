#!/bin/bash
# run from tree root; prints one RESULT line per control
O=${O:-/tmp/st}; mkdir -p $O
r(){ id=$1; shift; s=$(date +%s); timeout 120 "$@" > $O/$id.log 2>&1; rc=$?; echo "RESULT $id rc=$rc t=$(( $(date +%s)-s ))s last=$(tail -1 $O/$id.log | cut -c1-140)"; }
r gate python3 -I tools/ci/gate.py --self-test
r prelude python3 -I tools/ci/prelude.py --self-test
r sweep python3 -I tools/ci/sweep.py --self-test
r shards python3 -I tools/ci/shards.py --self-test
r ghapi python3 -I tools/ci/ghapi.py --self-test
r alert_list python3 -I tools/ci/alert_list.py --self-test
r alert_list_mutants bash tools/ci/alert_list_mutants.sh
r codescan_wait python3 -I tools/ci/codescan_wait.py --self-test
r ruleset_cutover python3 -I tools/ci/ruleset_cutover.py --self-test
r selftest_scope python3 -I tools/ci/selftest_scope.py --self-test
r selftest_scope_static python3 -I tools/ci/selftest_scope.py static
r selftest_scope_mutants bash tools/ci/selftest_scope_mutants.sh
r closure_selftest python3 tests/closure.py --self-test
r layout_selftest python3 tests/layout.py --self-test
r ci_ratchet_selftest python3 tests/ci_ratchet.py --self-test
r runsh_selftest bash tests/run.sh --self-test
