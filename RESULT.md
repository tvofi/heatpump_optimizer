head=50fb5520ef79024ee176194ed618c190716d9165
target=50fb5520ef79024ee176194ed618c190716d9165
main=1a856f0080e725383b6bbf7d7285839aa7bb9e7b
merged-tree=bfb093f4df44e502e3c30585e0f70e940893ac13
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tools/ci/selftest_closures.json changes the gate itself)
selftests rc=0 selected by selftest_scope.py (MODE: FULL, 133 ids; ran all 135 non-trace steps of governance.yml instrument-self-tests, each rc=0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds (merge_train.py owed-reds, rc=0): tests / mutation; tests / typing; validate / validate-hacs

## run.sh: one script failed (1 TEST SCRIPT(S) FAILED)
[08:53:55] FAILED python3 tests/env_drift.py --all 3fe682eb283976047bcb9c9900f2a87886bb389a (428s)

5 UNCLAIMED DRIFT(S) vs 3fe682eb283976047bcb9c9900f2a87886bb389a
This branch moved scenarios the baseline does not move in
this environment: a regression, or a change that must be
claimed in tests/golden/claimed_drift.txt and justified in
the PR. Never re-record the five sensitive fixtures on a
machine where golden.py already reports them as DIFF.

Drifting scenarios: coord_all_features, coord_dhw, coord_grid_fee, coord_minimal, coord_two_zone. Each: sensor_advisor.candidates[N].label moves from 'System water temperature' (baseline) to 'Buffer tank temperature' (branch), in dhw_heating_plan and space_heating_plan.
Note: the merge of main brought the merged tree; the env here is Python 3.14.7, numpy 2.5.5, BLAS Haswell, so this env may not be canonical, but the moved leaves are strings, not floats.
Other gate scripts all ok. Env note: self-test steps were run by a local runner emulating the CI job without strace tracing (no drift/trace steps).
