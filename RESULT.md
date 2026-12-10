head=a57e5e92706c39a611ed3983e3b7020db09e9929
main=6ece58f66ebfe19fca2fc3d76ff3616821c59c79
merged-tree=2162bc4fd62bea3410a2f984203a66587ce1c7eb
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 FULL selection (gate file tools/ci/selftest_closures.json changed): launch + 133 selected steps + unread, all rc=0 (governance.yml steps replayed via tools/ci/selftest_step.sh; regret-oracle used local python3, not setup-python 3.14)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: run.log contains FAIL lines from tests' own negative-control fixtures (a3/a4/a5/a8/a9/a10/hb checks on fake sensor.x etc.); run.sh rc=0.
owed-reds (print only): governance / policy-docs, wave-script, hassfest, pr-contract, tests / arch-instrument, briefs, browser, closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing, validate-hacs (and possibly more above; see owed.log tail).
