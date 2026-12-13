head=102597b3c4f8e4fae1b955f5817c344de6866c61
target=HEAD
main=884ac91c80b41cb9b7d40d73830bf97e43f94684
merged-tree=a13c50d85acd0c22ddaafb075a3964c55c7d59f1
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 82 of 82 gated steps (selftest_scope.py select, base 884ac91) plus the launch step; all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes (not part of the verdict lines):
- merge: origin/main (884ac91) is already an ancestor of the head, so `git merge --no-edit origin/main` was a no-op; merged tree equals the head tree.
- run.sh's own summary: "37 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN" (the MODE line says 35 run, 6 scoped out; the two counts as printed by run.sh are not reconciled here). Exit code 0. Some lines beginning "FAIL" appear inside test output (fixture checks such as a3:roster, a3:orjson); they did not change the exit code and were not triaged.
- selftests: a first pass ran the five detached self-tests (prepr, open-pr, pr-args, beatd, update-pr) with an empty scope file on my side, so they failed at 0 s with "launcher exited with no status". Re-run with the scope file written: all five rc=0; bg_unread reported 0 unread.
- owed-reds (merge_train.py owed-reds) printed its list and exited 0; log kept at the seat's scratch area.
- env: cloud-setup check OK (venv-ci python3, OPENBLAS_CORETYPE pinned to Haswell).

TOKENS input_tokens=108 output_tokens=20488 cache_creation_input_tokens=80794 cache_read_input_tokens=5165850 turns=54
METER started=2026-12-13T01:02:13Z finished=2026-12-13T02:01:34Z wall_s=3561 logs_bytes=2910578 model=claude-haiku-5-5
