head=2980dbab35146b27dfcccd3ab1094c1d4dd424ab
target=2980dbab35146b27dfcccd3ab1094c1d4dd424ab
main=e6591256e96d350973bd435bed1cd99465754a54
merged-tree=c71da446757476ef49779d856d536aeb12479de9
run.sh rc=0 MODE: SCOPED -- 2 script(s) run, 39 scoped out.
selftests rc=0 47 selected steps (all of selftest_scope.py select, base=main; the diff touches a workflow file): every step rc 0 when replayed from governance.yml run texts; regret-oracle first failed rc 127 only because my replay left PY (a setup-python output) unexpanded, and re-run with PY=python3 passed rc 0 (SELF-TEST passed, 64 arms)
structure rc=0
policy_lint rc=0 brief_lint rc=0
merge_train owed-reds rc=0 (print only)
VERDICT: PASS

Notes: merge of origin/main was a no-op (already up to date). run.sh FAIL-text lines in its log are negative-control fixtures inside passing scripts; its rc is 0. Self-test steps were replayed by extracting each step's run: text; the five background steps (prepr, beatd, open-pr, pr-args, update-pr) ran their underlying --self-test commands directly, sequentially.
