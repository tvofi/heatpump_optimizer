head=634687d238cbb124075cd91aa1f64e2bdd73202e
target=634687d238cbb124075cd91aa1f64e2bdd73202e
main=3f85f410e7b996a15c4fbc37860b9bf950b19f33
merged-tree=9ec9ae94b461086c495bca7c79129dbcd0246e37
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (raw first run rc=1: its only failing script was tests/stress.py, "sweep 68.71x over the 68.54x budget" while the self-test replay shared the machine; re-run ALONE under gate_lock lease, PYTHONPATH=tests/hastub as run.sh sets it, rc=0)
selftests rc=0 selftest_scope.py select chose 92 steps (+ launch, unread); all rc 0. First pass: 7 failed from replay faults only (scope step's selftest-scope.txt not written so launch started no waiters: prepr/open-pr/pr-args/beatd/update-pr; regret-oracle needs setup-python 3.14, PY unset; verdict-bus failed in that pass with push-refspec noise); re-run of those 7 with scope file and PY=venv-ci python3.14, one RUNNER_TEMP, launch first: all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS

Note: verdict-bus passed on re-run; its first-pass failure was not diagnosed beyond that (ran concurrently with run.sh gate). Both runs' stress FAIL lines: first run "FAIL the sweep as a whole costs what it has always cost, relative to this machine [139.4 s of solver CPU vs 2.0 s of reference CPU = 68.71x, over the 68.54x budget]"; alone run: none.
TOKENS input_tokens=136 output_tokens=32796 cache_creation_input_tokens=207873 cache_read_input_tokens=3885015 turns=69
METER started=2026-12-18T13:01:00Z (scheduler fire time; ciproxy-start file was not written) finished=2026-12-18T15:14:53Z wall_s=8033 logs_bytes=3063060 model=claude-sonnet-5-5
