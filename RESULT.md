# ciproxy-4855-638142e3 RESULT

head=638142e321df70fcb00cc6abe9baf4b22d3987e2
target=638142e321df70fcb00cc6abe9baf4b22d3987e2
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
merged=446e082f3fc20b068bb3d39771e030143126d598
tree=6ac4e22b36e803487a520bd8ca46866d700bb29c

## commands and rc
python3 tests/env_drift.py --install-merge-driver rc=0
git merge --no-edit origin/main rc=0
GATE_SCOPE=auto ./tests/run.sh rc=1
python3 tests/stress.py rc=1
python3 tests/structure.py rc=0
node tools/policy/policy_lint.mjs rc=0
node tools/policy/brief_lint.mjs rc=0
python3 tests/closure.py no-copies rc=0
python3 tests/mutation_table.py --base origin/main --max 0 rc=0
finite_boundary: mentioned in gate.log (see gate.log)

## FAIL lines
FAIL GATE_SCOPE=auto ./tests/run.sh rc=1 (log: gate.log)
FAIL python3 tests/stress.py rc=1 (log: stress.log)

VERDICT: FAIL
