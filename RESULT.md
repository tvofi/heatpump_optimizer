VERDICT: FAIL
head=f57c260316474246dc3d79bd803565bd04a9ed3b
target=f57c260316474246dc3d79bd803565bd04a9ed3b
main=0ad00ad3c490ca5b405179bdf6f703acc335f069
tree=d628f109df8858d4086f6d972347ad54666270b2
merge=28cd1373abbf4f1569991fc717ae45e4f93cd4a7

Planned commands and rc (PYTHONPATH=tests/hastub:custom_components:tests):
tests/structure.py rc=0
tests/class_ratchet.py rc=0
tests/features_actuation.py rc=0
tests/features_cycle.py rc=0
tests/features_model.py rc=0
tests/features_inputs.py rc=0
tests/features_modes.py rc=2 (file not present in tests/ at this head)
tests/features.py rc=1
tests/entities.py rc=0
tests/guard_pins.py rc=0
tests/mutation_table.py --base origin/main --max 0 rc=0
tests/stress.py rc=0
node tools/policy/policy_lint.mjs rc=0
tests/closure.py no-copies rc=0
fold_ledger --self-test rc=0
fold_ledger check rc=0
GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh rc=1
wave-script: check-wave-script rc=0
wave-script: agreement_py rc=0
wave-script: agreement --py-json rc=0
wave-script: agreement --self-test rc=0
derive_closures (full arm, --record-only) rc=0
closure-check (tests/closure.py check) rc=1

Not run as written: wave-script step 1 (restore check source from base commit) was not executed; it depends on CI-only base setup.

FAIL lines:
FAIL tests/features.py: _bootstrap drops the package directory so datetime is stdlib (path0 is a scratch path on the test box, redacted)
FAIL tests/features.py: 1 of 6487 feature checks failed; script exited 1
FAIL tests/run.sh: "1 TEST SCRIPT(S) FAILED"; tests/features.py FAILED
FAIL closure-check: 1 stale closure; UNDER-SCOPED tests/features_model.py reads 1 file(s) the committed closure does not list (tests/hastub/homeassistant/components/button.py)
NOTE tests/features_modes.py: no such file at this head

Inherited/environmental notes: run.sh logged "no HTTP session available in the test stub" and "injected" errors inside tests that pass.
