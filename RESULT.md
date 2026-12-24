VERDICT: NOT RUN

head=dc840245bf838748d902e18f18e64ca5f3b29892
target=dc840245bf838748d902e18f18e64ca5f3b29892
main=d46b45d398089621ed95b75472d37d67034498f9
tree=2d2aeaa5f899eb6739e37b2618559fb7b89be509
merge=4b94a1e57b73516c376f7cba39ef68c87504c811

Scope: instrument-self-tests run steps YAML index 132-145 (log number = index + 1), with the launch step (index 5, PREREQ) run first because steps 135-139 and 145 read its detached state. Scope ids: all 135 gated ids selected. PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 set; PREPR_FULL not set. PYTHONPATH=tests/hastub:custom_components:tests.

Planned commands, rc or NOT RUN:
- 5 PREREQ Start the five slowest self-tests: rc=0
- 132 Show the CI predictor (tools/pr/ci_predict.py): rc=0
- 133 Show the local alert lister (tools/pr/local_alerts.py): rc=0
- 134 Show the alert lister's mutants: rc=0
- 135 Show the pre-PR self-check: rc=0
- 136 Show the PR opener: rc=0
- 137 Show the PR argument builder: rc=0
- 138 Show the supervised beat: rc=0
- 139 Show the PR updater: rc=0
- 140 Show the self-test scope: rc=0
- 141 Show the self-test scope mutants: rc=0
- 142 Refuse a self-test read set the committed table misses: NOT RUN (its if requires SELFTEST_TRACE, empty on a pull-request head; GitHub skips it too)
- 143 Keep this run's measured read sets: NOT RUN (upload step, not a run step; its if requires SELFTEST_TRACE)
- 144 Keep the absorbed table to commit: NOT RUN (upload step, not a run step; its if requires SELFTEST_TRACE)
- 145 Refuse a detached self-test whose status no step read: rc=0

FAIL lines (rc=0 steps, printed by the tests' own output; reviewed, not a step failure):
- 134: BAD F7 / BAD F5 / KeyError 'python' are the self-test's planted-defect lines, the step exits 0
- 141: AttributeError / PicklingError for _fold_worker in the mutant self-test's worker pool; the step exits 0. Recorded, not diagnosed here.

Inherited: UNRECORDED-BARRIER for N-instrument-locator from main d46b45d3, not this PR's failure.

The steps were run on a local checkout that replays only the launch step before the range, not the whole job; the step numbering used is the YAML index mapping stated above.
