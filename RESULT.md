head=3d987a7f3f96b3fba12122351ae7bae4a58718fc
target=3d987a7f3f96b3fba12122351ae7bae4a58718fc
main=99d5cea938fce3eb7836ee9f6c272274def7d642
merged-tree=3ad08a905cf196aeb05fa479c1f102fc60c54f02
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 3 scoped out.
selftests rc=0 (selftest_scope select: SCOPED, 83 steps + launch, all rc=0; the five slow waiters (prepr, open-pr, pr-args, beatd, update-pr) first failed in my replay because I had not written $RUNNER_TEMP/selftest-scope.txt, so launch started none; re-run with that file, all five rc=0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: run.sh log has 73 lines containing FAIL, all planted-control or negative-fixture output inside scripts that passed (footer: 41 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN; rc 0). owed-reds rc=0 (print only). stress.py passed in its alone-on-the-box slot (487s). Replay steps rc=0: 79, nonzero (first replay, the five waiters above): 5.
TOKENS input_tokens=148 output_tokens=23786 cache_creation_input_tokens=111425 cache_read_input_tokens=5907780 turns=77
METER started=2026-12-17T21:24:08Z finished=2026-12-17T22:27:57Z wall_s=3829 logs_bytes=2968072 model=claude-sonnet-5-5
