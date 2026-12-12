head=ad173e9f5aca3805fa9008bc797a301a096d03aa
target=994267e94c526013d8ecf5930ddb38a183150fe9
main=15612092bf12006db7b44b28a458e807f25312f0
merged-tree=40461b1758debbe0945aed5e8078202bd57c2128
run.sh rc=0 MODE: SCOPED -- 37 script(s) run, 4 scoped out.
selftests rc=0 selftest_scope select --base origin/main: MODE: SCOPED -- 84 step(s) run; 84 gated steps ran OK, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: the PR head moved from 994267e9 to ad173e9f, whose only added first-parent commit is the bot's "ci: merge main", so TESTED=ad173e9f. Merge of origin/main was clean (already up to date).

merge_train.py owed-reds (print only):
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
