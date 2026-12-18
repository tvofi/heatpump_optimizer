head=3b975923fabf980c0f27c13ce89fa40fe84353ca
target=3b975923fabf980c0f27c13ce89fa40fe84353ca
main=88f91c73b84722dd7296e08ee3b7695c35e15279
merged-tree=cbf4b0297367d0e662f0772dcf7853d5e8d561fe
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (ALL TEST SCRIPTS PASSED; the FAIL lines in its log are planted fixtures of the self-tests, rc 0)
selftests rc=0 50 selected steps (SCOPED -- 50 step(s) run) plus launch/unread, 52 steps: first replay 47 ok, prepr/open-pr/pr-args/beatd/update-pr failed only because my replay omitted the scope step's selftest-scope.txt (replay fault, launch started nothing); re-run with that file written: all five + launch + unread rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
stress.py: passed inside run.sh's alone-on-the-box stage (677s), rc 0
NOTE: a worker restart killed my first run.sh (no rc); it was re-run from the start and is the run reported. origin/main was already contained in HEAD (merge: Already up to date).
VERDICT: PASS
TOKENS input_tokens=272 output_tokens=36079 cache_creation_input_tokens=221045 cache_read_input_tokens=12473779 turns=139
METER started=2026-12-18T17:13:55Z finished=2026-12-18T19:25:41Z wall_s=7906 logs_bytes=2197088 model=claude-sonnet-5-5
