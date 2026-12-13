head=0bc88b5cac939b491895f19d7ac457ecf2277855
target=HEAD
main=cf026a6036ad478fb278d07a6069dfb5e679d285
merged-tree=40e9ad85a50b8854a2194d4ee28f813fdf0a34f6
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 5 scoped out.
selftests rc=0 82 step(s) selected by selftest_scope.py select, each run as its governance.yml run: text under bash -eo pipefail, plus launch and unread (first pass rc 0 for all except prepr, open-pr, pr-args, beatd, update-pr; those five had no selftest-scope.txt from my harness and were rerun, all rc 0: launch prepr open-pr pr-args beatd update-pr unread)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
Notes (not verdict inputs): run.sh rc 0 printed 73 FAIL-prefixed lines inside its harness outputs (a3-a16 negative-control lines, e.g. a4:bridged, hb:positive_control); every script it ran reported ok and the run's own tail line reads "38 TEST SCRIPT(S) PASSED; 4 SCOPED OUT AND NOT RUN", which conflicts with the MODE line's 36/5 counts; it says "this is not a full gate". Governance drift check and the claim files were not run here.
TOKENS input_tokens=118 output_tokens=21514 cache_creation_input_tokens=97847 cache_read_input_tokens=5607081 turns=53
METER started=2026-12-13T05:45:46Z finished=2026-12-13T06:52:07Z wall_s=3981 logs_bytes=2771191 model=claude-haiku-5-5
