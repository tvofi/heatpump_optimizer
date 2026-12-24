head=a979fabd8f434dc93c5a713214a8121043881d8d
target=a979fabd8f434dc93c5a713214a8121043881d8d
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=802585117933e981b18795a1be9e8ca279564808
fetch rc=0: bash -c git fetch -q --unshallow --tags origin 2>/dev/null; git fetch -q origin +refs/heads/main:refs/remotes/origin/main && git fetch -q origin refs/heads/handoff/r12-fix-4809-w2b
checkout rc=0: git checkout -q --detach 5a7fd4e2
install_driver rc=0: python3 tests/env_drift.py --install-merge-driver
merge rc=0: git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com merge --no-edit origin/main
merged head: a979fabd8f434dc93c5a713214a8121043881d8d (pinned 5a7fd4e2) main=0bd38e01a5251f362eaae2743c6cb3df727f6787 tree=802585117933e981b18795a1be9e8ca279564808
gate rc=1: env GATE_SCOPE=auto GATE_SCOPE_BASE=origin/main ./tests/run.sh
stress rc=1: python3 tests/stress.py
structure rc=0: python3 tests/structure.py
policy_lint rc=0: node tools/policy/policy_lint.mjs
brief_lint rc=0: node tools/policy/brief_lint.mjs
no_copies rc=0: python3 tests/closure.py no-copies
mutation_table rc=0: python3 tests/mutation_table.py --base 0bd38e01a5251f362eaae2743c6cb3df727f6787 --max 0
finite_boundary: not selected by closure
did not run: none
FAIL: gate rc=1 (see /root/r12-4809/logs/gate.log)
FAIL: stress rc=1 (see /root/r12-4809/logs/stress.log)
VERDICT: FAIL
