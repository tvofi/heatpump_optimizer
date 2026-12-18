head=1d37618529680521412e38082d76aa3fa2500374
target=1d37618529680521412e38082d76aa3fa2500374
main=88f91c73b84722dd7296e08ee3b7695c35e15279
merged-tree=862bed6d72232b10dc31cc862f686059ca630ecb
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (sole failure: tests/stress.py in the gate run; its alone-run under gate_lock, PYTHONPATH=tests/hastub, rc=0 "ALL 123 STRESS CHECKS PASSED", so stress's result is rc=0 per brief; all other scripts ok)
selftests rc=0 92 selected steps (selftest_scope select --base merge-base): 87 + launch/prepr/beatd/open-pr/pr-args/update-pr/unread. NOTE: the first replay omitted the scope step's selftest-scope.txt, so the five detached waiters failed at 0s (replay fault); re-run with that file written, launch first: all rc=0, fails= empty
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
NOTES: the MODE line reads FULL although the brief expects SCOPED; the diff touches gate files so auto went full. The in-run stress.py FAILED (798s) with no FAIL text captured in run.log; the alone re-run passed (first alone re-run attempt hit ModuleNotFoundError for homeassistant because PYTHONPATH lacked tests/hastub - my replay fault, not reported as a result; a second was killed by a session restart). run.log "FAIL a3:*" lines are expected fixture output of passing selftests. owed-reds printed to /root/logs/owed.log (not included).
TOKENS input_tokens=256 output_tokens=27202 cache_creation_input_tokens=212115 cache_read_input_tokens=6459242 turns=130
METER started=2026-12-18T14:50:55Z finished=2026-12-18T17:14:38Z wall_s=8623 logs_bytes=2068842 model=claude-sonnet-5-5
