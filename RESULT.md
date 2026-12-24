VERDICT: INCOMPLETE

head=9033feddf21fa6bd98c722fcf04b669869e7abe8
target=9033feddf21fa6bd98c722fcf04b669869e7abe8
main=d46b45d398089621ed95b75472d37d67034498f9
tree=d2824aaf1d3a705e55494c4780cb04ac56247c99
merge=347f410abf38859796e263f1c41e14a3b4b6e821
scope: PR diff's instrument-self-tests selection as selftest_scope.py computes it against main
env: PYTHONPATH=tests/hastub:custom_components:tests; PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1; GATE_SCOPE=auto; HPO_JOB_GRADES=nothing
scratch: run in a detached worktree of the merge commit; steps run in job order

## Planned commands (each with rc or NOT RUN)
- [instrument] Choose the self-tests this diff reaches :: `set -euo pipefail
known=" $(python3 -I tools/ci/selftest_scope.py ids) "
case "${SELFTESTS:-all}" in
  all) ids=$known ;;
  none) ids= ;;
  *) ids=$SELFTESTS
  ` -> rc=0
- [instrument] Start the five slowest self-tests beside the rest of the job :: `set -euo pipefail
mkdir -p "$RUNNER_TEMP/bg"
cat > "$RUNNER_TEMP/bg/lib.sh" <<'LIB'
bg_run() { # <name> <command...>: run it, to <name>.log, its status to <name` -> rc=0
- [instrument] Refuse a corpus or record-mode check that survives its own deletion :: `if test -f .claude/workflows/policy_lint_mutants.mjs; then node .claude/workflows/policy_lint_mutants.mjs; else node tools/policy/policy_lint_mutants.mjs; fi` -> rc=0
- [instrument] Show the fragment check refusing its own perturbation :: `if test -f .claude/workflows/fragments_sync.mjs; then node .claude/workflows/fragments_sync.mjs --self-test; else node tools/policy/fragments_sync.mjs --self-te` -> rc=0
- [instrument] Show the probe bridge deriving the reference and refusing without a probed run :: `python3 tools/audit/seat/probe_bridge.py --self-test` -> rc=0
- [instrument] Show the round metrics reading unread on an empty input and each read on a planted one :: `python3 -I tools/audit/seat/round_metrics.py --self-test` -> rc=0
- [instrument] Show the owner-only launcher's probe refusing an account that can publish :: `python3 -I tools/audit/seat/owner_only.py --self-test` -> rc=0
- [instrument] Show a planted owner-only canary reaching no public path of the audit pipeline :: `python3 -I dev/audit/harnesses/owner_only_channel.py` -> rc=0
- [instrument] Show the loop ledger reading unread on an empty or partial ledger and each read on a recorded one :: `python3 -I tools/audit/seat/loop_ledger.py --self-test` -> rc=0
- [instrument] Show field coverage refusing each shape it exists to refuse :: `if test -f .claude/workflows/field_coverage.mjs; then node .claude/workflows/field_coverage.mjs --self-test; else node tools/policy/field_coverage.mjs --self-te` -> rc=0
- [instrument] Show the push script's decisions refusing their own fixtures :: `if test -f tools/audit/push.sh; then bash tools/audit/push.sh --self-test; else bash tools/pr/push.sh --self-test; fi` -> rc=0
- [instrument] Show the App push refusing its own fixtures :: `if test -f tools/audit/app_push.sh; then bash tools/audit/app_push.sh --self-test; else bash tools/pr/app_push.sh --self-test; fi` -> rc=1
- [instrument] Show the App approval refusing its own fixtures :: `if test -f tools/audit/app_approve.sh; then bash tools/audit/app_approve.sh --self-test; else bash tools/pr/app_approve.sh --self-test; fi` -> rc=0
- [instrument] Show the merge-main bot refusing its own fixtures :: `python3 tools/pr/merge_main_bot.py --self-test` -> rc=0
- [instrument] Show the dependency-graph census refusing its own fixtures :: `python3 -I tools/pr/depgraph.py --self-test` -> rc=0
- [instrument] Show the verdict bus refusing its own fixtures :: `bash tools/audit/seat/bus.sh --self-test` -> rc=0
- [instrument] Show the budget-raise gate refusing its own fixtures :: `set -o pipefail
if test -f .claude/workflows/budget_raise_gate.py; then python3 .claude/workflows/budget_raise_gate.py --self-test; else python3 tools/policy/bu` -> rc=0
- [instrument] Show the CodeQL leg scope refusing every unsafe skip :: `set -o pipefail
python3 -I tools/pr/codeql_scope.py --self-test | tee "$RUNNER_TEMP/cqs-self-test.txt"
grep -Eq '^codeql_scope self-test: [1-9][0-9]* checks, 0 ` -> rc=0
- [instrument] Show the merge fast path refusing its own fixtures :: `set -o pipefail
python3 tools/audit/merge_fastpath.py --self-test | tee "$RUNNER_TEMP/mfp-self-test.txt"
grep -Eq '^merge_fastpath self-test: [1-9][0-9]* checks` -> rc=0
- [instrument] Refuse a temp or machine path in a tracked script or decision :: `set -euo pipefail
python3 -I tools/audit/seat/tmp_paths.py --self-test
python3 -I tools/audit/seat/tmp_paths.py --check` -> rc=0
- [instrument] Refuse a bare array expansion in a set -u script :: `set -euo pipefail
python3 -I tools/audit/seat/bare_array.py --self-test
python3 -I tools/audit/seat/bare_array.py --check
python3 -I tools/audit/seat/shell_haza` -> rc=0
- [instrument] Refuse a push that names the host, and an unregistered pusher :: `set -euo pipefail
python3 -I tools/audit/seat/ref_privacy.py --self-test
python3 -I tools/audit/seat/ref_privacy.py --check` -> rc=0
- [instrument] Show the orchestrator tick deciding its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/orchestrator_tick.py --self-test | tee "$RUNNER_TEMP/ot-self-test.txt"
grep -Eq '^orchestrator_tick self-test: [1-9]` -> rc=0
- [instrument] Refuse a self-testing seat instrument that no step runs :: `set -o pipefail
python3 -I tools/audit/seat/selftest_wiring.py --self-test | tee "$RUNNER_TEMP/sw-self-test.txt"
grep -Eq '^selftest_wiring self-test: [1-9][0-9` -> rc=0
- [instrument] Show the review-strength enumerator deciding its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/review_strength.py --self-test | tee "$RUNNER_TEMP/review-strength-self-test.txt"
grep -Eq '^review_strength self-te` -> rc=0
- [instrument] Show the critical-path and flow instruments deciding their own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/ci_critpath.py --self-test | tee "$RUNNER_TEMP/ci-critpath-self-test.txt"
grep -Eq '^ci_critpath self-test: [1-9][0-` -> rc=0
- [instrument] Show the body PATCH refusing its own fixtures :: `set -o pipefail
bash tools/audit/seat/body_patch.sh --self-test | tee "$RUNNER_TEMP/body-patch-self-test.txt"
grep -Eq '^body_patch self-test: [1-9][0-9]* check` -> rc=0
- [instrument] Show the regret oracle reading its planted and null controls :: `set -euo pipefail
PY=${PY:-python3}  # the set-up interpreter; unset only where a tool replays this step outside CI
"$PY" -m pip install --quiet --require-hashe` -> rc=0
- [instrument] Show the self-tests outside tools/audit/seat/ refusing their own fixtures :: `set -euo pipefail
python3 -I tools/audit/archscore/gate.py --self-test
python3 -I tools/audit/check_scopes.py --self-test --repo .
python3 -I tools/audit/enumer` -> rc=0
- [instrument] Show the cloud relay refusing its own fixtures :: `set -o pipefail
bash tools/audit/seat/cloud_relay.sh --self-test | tee "$RUNNER_TEMP/cloud-relay-self-test.txt"
grep -Eq '^cloud_relay self-test: [1-9][0-9]* ch` -> rc=0
- [instrument] Show the record-row generator refusing its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/record_row.py --self-test | tee "$RUNNER_TEMP/record-row-self-test.txt"
grep -Eq '^record_row self-test: all checks ` -> rc=0
- [instrument] Show the review packet refusing its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/review_packet.py --self-test | tee "$RUNNER_TEMP/review-packet-self-test.txt"
grep -Eq '^review_packet self-test: [1` -> rc=0
- [instrument] Show the roster editor refusing its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/roster_edit.py --self-test | tee "$RUNNER_TEMP/roster-edit-self-test.txt"
grep -Eq '^roster_edit self-test: [1-9][0-` -> rc=0
- [instrument] Show the roster-ops mutation harness pinning its own plants :: `set -o pipefail
python3 -I tools/audit/seat/r10_roster_ops_mutants.py --self-test | tee "$RUNNER_TEMP/r10-roster-ops-mutants-self-test.txt"
grep -Eq '^r10_roste` -> rc=0
- [instrument] Show the ledger mutation harness pinning its own plants :: `set -o pipefail
python3 -I tools/audit/seat/r10_ledger_mutants.py --self-test | tee "$RUNNER_TEMP/r10-ledger-mutants-self-test.txt"
grep -Eq '^r10_ledger_mutant` -> rc=0
- [instrument] Show the roster library refusing its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/roster_lib.py --self-test | tee "$RUNNER_TEMP/roster-lib-self-test.txt"
grep -Eq '^roster_lib self-test: [1-9][0-9]*` -> rc=0
- [instrument] Show the seat venv recipe refusing its own fixtures :: `set -o pipefail
bash tools/audit/seat/seat_venv.sh --self-test | tee "$RUNNER_TEMP/seat-venv-self-test.txt"
grep -Eq '^seat_venv self-test: [1-9][0-9]* checks, ` -> rc=0
- [instrument] Show the gh call-log shim refusing its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/gh_calls.py --self-test | tee "$RUNNER_TEMP/gh-calls-self-test.txt"
grep -Eq '^gh_calls self-test: [1-9][0-9]* check` -> rc=0
- [instrument] Show the outside-contributor contract (tools/pr/outside.py) refusing its own fixtures :: `set -o pipefail
python3 -I tools/pr/outside.py --self-test | tee "$RUNNER_TEMP/outside-self-test.txt"
grep -Eq '^outside self-test: [1-9][0-9]* checks, 0 failed` -> rc=0
- [instrument] Show the tick loop refusing its own fixtures :: `set -o pipefail
bash tools/audit/seat/tick_loop.sh --self-test | tee "$RUNNER_TEMP/tick-loop-self-test.txt"
grep -Eq '^tick_loop self-test: [1-9][0-9]* checks, ` -> rc=0
- [instrument] Show the beat's job rows refusing their own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/beat_jobs.py --self-test | tee "$RUNNER_TEMP/beat-jobs-self-test.txt"
grep -Eq '^beat_jobs self-test: [1-9][0-9]* ch` -> rc=0
- [instrument] Show the selftest-absorb beat row absorbing main's red runs at the tip and refusing its fixtures :: `set -o pipefail
python3 -I tools/audit/seat/selftest_absorb.py --self-test | tee "$RUNNER_TEMP/selftest-absorb-self-test.txt"
grep -Eq '^selftest_absorb self-te` -> rc=0
- [instrument] Show the hook installer refusing its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/hooks_setup.py --self-test | tee "$RUNNER_TEMP/hooks-setup-self-test.txt"
grep -Eq '^hooks_setup self-test: [1-9][0-` -> rc=0
- [instrument] Show the Antigravity local ports refusing unset env, host paths, and invalid states :: `set -o pipefail
python3 -I tools/audit/seat/agy_cloud_dispatch.py --self-test | tee "$RUNNER_TEMP/agy-cloud-dispatch-self-test.txt"
grep -Eq '^agy_cloud_dispatc` -> rc=0
- [instrument] Refuse a throwaway git repository built without the shared helper :: `set -euo pipefail
python3 -I tests/throwaway_git.py --self-test
python3 -I tests/throwaway_git.py --check` -> rc=0
- [instrument] Show the merge train refusing its own fixtures :: `set -o pipefail
python3 tools/audit/seat/merge_train.py --self-test | tee "$RUNNER_TEMP/mt-self-test.txt"
grep -Eq '^merge_train self-test: [1-9][0-9]* checks, ` -> rc=0
- [instrument] Show the pin rule refusing every probe and admitting its controls :: `if test -f tools/audit/round6/D11/fix/codeowners_gap.py; then python3 -I tools/audit/round6/D11/fix/codeowners_gap.py --self-test; else python3 -I dev/audit/rou` -> rc=0
- [instrument] Show the fast-lane shard planner (tools/ci/shards.py) refusing its own fixtures :: `set -o pipefail
python3 -I tools/ci/shards.py --self-test | tee "$RUNNER_TEMP/shards-self-test.txt"
grep -Eq '^shards self-test: [1-9][0-9]* checks, 0 failed$' ` -> rc=0
- [instrument] Show the gate sweep (tools/ci/sweep.py) refusing its own fixtures :: `set -o pipefail
python3 -I tools/ci/sweep.py --self-test | tee "$RUNNER_TEMP/sweep-self-test.txt"
grep -Eq '^sweep self-test: [1-9][0-9]* checks, 0 failed$' "$R` -> rc=0
- [instrument] Show the CI probe instrument (tools/audit/seat/ci_probe.py) refusing its own fixtures :: `set -o pipefail
python3 -I tools/audit/seat/ci_probe.py --self-test | tee "$RUNNER_TEMP/ci-probe-self-test.txt"
grep -Eq '^ci_probe self-test: [1-9][0-9]* check` -> rc=0
- [instrument] Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal :: `set -o pipefail
python3 -I tools/pr/ci_predict.py --self-test | tee "$RUNNER_TEMP/ci-predict-self-test.txt"
grep -Eq '^ci_predict self-test: 0 failed$' "$RUNNER` -> rc=0
- [instrument] Show the pre-PR self-check refusing its own fixtures :: `. "$RUNNER_TEMP/bg/lib.sh"
bg_wait prepr` -> rc=0
- [instrument] Show the PR opener (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures :: `set -o pipefail
. "$RUNNER_TEMP/bg/lib.sh"
bg_wait open-pr | tee "$RUNNER_TEMP/open-pr-self-test.txt"
grep -Eq '^delivery_row self-test: [1-9][0-9]* checks, 0 f` -> rc=0
- [instrument] Show the PR argument builder refusing its own fixtures :: `set -o pipefail
. "$RUNNER_TEMP/bg/lib.sh"
bg_wait pr-args | tee "$RUNNER_TEMP/pr-args-self-test.txt"
grep -Eq '^pr_args self-test: [1-9][0-9]* checks, 0 failed` -> rc=0
- [instrument] Show the supervised beat refusing its own fixtures :: `set -o pipefail
. "$RUNNER_TEMP/bg/lib.sh"
bg_wait beatd | tee "$RUNNER_TEMP/beatd-self-test.txt"
grep -Eq '^beatd self-test: [1-9][0-9]* checks, 0 failed$' "$R` -> rc=0
- [instrument] Show the PR updater (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures :: `set -o pipefail
. "$RUNNER_TEMP/bg/lib.sh"
bg_wait update-pr | tee "$RUNNER_TEMP/update-pr-self-test.txt"
grep -Eq '^delivery_row self-test: [1-9][0-9]* checks,` -> rc=0
- [instrument] Show the self-test scope (tools/ci/selftest_scope.py) refusing its own fixtures :: `set -o pipefail
python3 -I tools/ci/selftest_scope.py --self-test | tee "$RUNNER_TEMP/selftest-scope-self-test.txt"
grep -Eq '^selftest_scope self-test: [1-9][0` -> rc=0
- [instrument] Show the self-test scope refusing each mutant of its trace rules :: `set -o pipefail
sh tools/ci/selftest_scope_mutants.sh --self-test | tee "$RUNNER_TEMP/selftest-scope-mutants.txt"
grep -Eq '^SELFTEST-SCOPE MUTANTS: every mutan` -> rc=0
- [instrument] Refuse a detached self-test whose status no step read :: `. "$RUNNER_TEMP/bg/lib.sh"
bg_unread` -> rc=0
- [wave] Restore the check source from the base commit :: `set -euo pipefail
git cat-file -e "$PINNED^{commit}" 2>/dev/null || git fetch -q --no-tags --depth=1 origin "$PINNED"
rm -rf .claude/workflows/vendor
# Each pro` -> rc=0
- [wave] Drive the wave script's branching :: `if test -f .claude/workflows/check-wave-script.mjs; then node .claude/workflows/check-wave-script.mjs; else node tools/policy/check-wave-script.mjs; fi` -> rc=0
- [wave] Refuse two readers of one concept that disagree :: `set -euo pipefail
if ! git cat-file -e "$PINNED:tools/policy/agreement.mjs" 2>/dev/null && ! git cat-file -e "$PINNED:.claude/workflows/agreement.mjs" 2>/dev/nu` -> rc=0
- [wave] Show the agreement lane refusing each shape it exists to refuse :: `if test -f .claude/workflows/agreement.mjs; then node .claude/workflows/agreement.mjs --self-test; else node tools/policy/agreement.mjs --self-test; fi` -> rc=0
- [wave] Check the bug-class register against the rounds in the tree :: `set -euo pipefail
python3 -I tools/audit/fold_ledger.py --self-test
python3 -I tools/audit/fold_ledger.py check` -> rc=1

## FAIL lines
- [instrument] Show the App push refusing its own fixtures rc=1
  - FAIL and that prepr ran once, with no PREPR_SKIP_CODE: the fail-closed arm (b) (got '11', want '10')
- [wave] Check the bug-class register against the rounds in the tree rc=1 (inherited from main d46b45d3 / known: UNRECORDED-BARRIER)
  - rc=1 with no FAIL line

## Not run / skipped
- planned=64 run=64 not_run=0
- uses: steps (actions/checkout, setup-node, setup-python) are not run; their work is the checkout and the local python 3.14 with numpy
- steps gated on SELFTEST_TRACE (strace, drift) are off on a pull request, as the job sets it

VERDICT: FAIL
