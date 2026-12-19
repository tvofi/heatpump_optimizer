head=5cb4b7f5bfd5ff28be8972e1d4d961980fe24a8f
target=5cb4b7f5bfd5ff28be8972e1d4d961980fe24a8f
main=ac252be60bbf5ae0a342182c40417cc9d6b6d3dd
merged-tree=89995872c1f0503a069cecdd22a8287132c9e2fa
run.sh rc=0 MODE: SCOPED -- 32 script(s) run, 11 scoped out.
selftests rc=0 selftest_scope.py select chose 83 steps (SCOPED); all replayed from the merged worktree with one RUNNER_TEMP: first pass 85 steps ran, the five detached ones (prepr, open-pr, pr-args, beatd, update-pr) failed only because my replay skipped the scope step's selftest-scope.txt (replay fault, nothing started); re-run with it: all 5 + unread rc 0. Every other selected step rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: owed-reds rc=0 (print only). run.sh's log holds 64 indented "FAIL" lines from scripts that passed (negative-control output); the run's own summary reads "34 TEST SCRIPT(S) PASSED; 10 SCOPED OUT AND NOT RUN", rc 0. The first run.sh was killed by a session restart and re-run whole; this is the second run. No stress.py failure.
TOKENS input_tokens=145 output_tokens=23150 cache_creation_input_tokens=134589 cache_read_input_tokens=3202288 turns=74
METER started=2026-12-18T21:07:45Z finished=2026-12-18T22:57:46Z wall_s=6601 logs_bytes=2890294 model=claude-sonnet-5-5
