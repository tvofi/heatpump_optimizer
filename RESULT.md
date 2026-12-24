head=5183a07435a1168690ff96f22d82a502b6f4b945
target=db8872358a83530931244f7591bed1cfcb068d04
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=bb44f5ad5241e2a441571d03cfad8ec11244ec6b
steps-finished:  env_drift_install run_sh stress structure class_ratchet policy_lint brief_lint closure_no_copies mutation_table finite_boundary
--- commands and rc ---
env_drift_install rc=0 :: python3 tests/env_drift.py --install-merge-driver
merged main 0bd38e01a5251f362eaae2743c6cb3df727f6787 into db8872358a83530931244f7591bed1cfcb068d04 -> 5183a07435a1168690ff96f22d82a502b6f4b945
run_sh rc=0 :: env GATE_SCOPE=auto ./tests/run.sh
stress rc=0 :: python3 tests/stress.py
structure rc=0 :: python3 tests/structure.py
class_ratchet rc=0 :: python3 tests/class_ratchet.py
policy_lint rc=0 :: node tools/policy/policy_lint.mjs
brief_lint rc=0 :: node tools/policy/brief_lint.mjs
closure_no_copies rc=0 :: python3 tests/closure.py no-copies
mutation_table rc=0 :: python3 tests/mutation_table.py --base origin/main --max 0
finite_boundary rc=0 :: python3 tests/finite_boundary.py
--- FAIL lines ---
VERDICT: PASS
