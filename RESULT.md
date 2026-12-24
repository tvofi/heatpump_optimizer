VERDICT: INCOMPLETE
head=b1ba6677b1800414aff5631b3a290cc61d698e2b
target=b1ba6677b1800414aff5631b3a290cc61d698e2b
main=9737753e8f9473e53ee740f7aaa7e6ef498736cc
tree=e5ca5500889022c182e49fbcee2e5d44728efb63
merged=c2667641bf7552c87135feb1f61d113840e29a64
planned commands, each with its rc:
tests/structure.py rc=0
tests/class_ratchet.py rc=0
tests/features_inputs.py rc=0
tests/features_plan.py rc=0
tests/features.py rc=1
tests/features_model.py rc=0
tests/entities.py rc=0
GATE_SCOPE=auto tests/run.sh rc=143
derive_closures.sh NOT RUN
closure-check NOT RUN
wave-script check-wave-script.mjs NOT RUN
wave-script agreement_py.py NOT RUN
wave-script agreement.mjs --py-json NOT RUN
wave-script agreement.mjs --self-test NOT RUN
wave-script fold_ledger --self-test NOT RUN
wave-script fold_ledger check NOT RUN
fold_ledger check (merged tree) NOT RUN
policy_lint.mjs NOT RUN
closure no-copies NOT RUN
FAIL lines:
FAIL tests/features.py rc=1 :: 1 of 6487 FEATURE CHECKS FAILED
FAIL GATE_SCOPE=auto tests/run.sh rc=143 ::   [06:54:24] start  node tests/card.mjs
VERDICT: NOT RUN
