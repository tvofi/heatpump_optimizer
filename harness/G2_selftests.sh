#!/bin/bash
# Run from tree root: runs every G2 instrument's self-test with a 120 s cap.
export PYTHONPATH=tests/hastub
run() { local id="$1"; shift; local t0=$(date +%s); out=$(timeout 120 "$@" 2>&1); rc=$?; t=$(( $(date +%s)-t0 ));
  last=$(printf '%s\n' "$out" | grep -v '^\s*$' | tail -1 | cut -c1-160); echo -e "$id\trc=$rc\t${t}s\t$last"; }
run replan python3 -I tools/plan/replan.py --self-test
run group_costs python3 -I tools/plan/group_costs.py --self-test
run size_durations python3 -I tools/plan/size_durations.py --self-test
run policy_lint_selftest node tools/policy/policy_lint.mjs --self-test
run rules_sync_selftest node tools/policy/rules_sync.mjs --self-test
run rules_sync_check node tools/policy/rules_sync.mjs --check
run agy_hook_bridge python3 -I tools/policy/agy_hook_bridge.py --self-test
run row_files_replay python3 -I tools/policy/record-predicate/row_files_replay.py --self-test
run sweep node tools/policy/record-predicate/sweep.mjs --self-test
run agreement_py python3 -I tools/policy/agreement_py.py --self-test
run role_pack python3 -I tools/policy/role_pack.py --self-test
run agreement node tools/policy/agreement.mjs --self-test
run budget_raise_gate python3 -I tools/policy/budget_raise_gate.py --self-test
run field_coverage node tools/policy/field_coverage.mjs --self-test
run figure_lint node tools/policy/figure_lint.mjs --self-test
run figure_census node tools/policy/figure_census.mjs --self-test
run fragments_sync_selftest node tools/policy/fragments_sync.mjs --self-test
run fragments_sync node tools/policy/fragments_sync.mjs
run friction_issues node tools/policy/friction_issues.mjs --self-test
run brief_lint node tools/policy/brief_lint.mjs
run check_wave_script node tools/policy/check-wave-script.mjs
run policy_lint_hooks node tools/policy/policy_lint.mjs --hooks
run hook_pre_bash bash .claude/hooks/pre-bash.sh --self-test
run hook_pre_edit bash .claude/hooks/pre-edit.sh --self-test
run hook_session_start bash .claude/hooks/session-start.sh --self-test
run hook_stop bash .claude/hooks/stop-selfcheck.sh --self-test
