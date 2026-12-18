head=3a69c3e105c6337b1c3f354aad7591992b1877b6
target=3a69c3e105c6337b1c3f354aad7591992b1877b6
main=edecd2c82e02044f1836a99e06e00ba6779c11cf
merged-tree=7ca75b6f905c97d8b17b0ceb5b8334b41e71d82d
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 6 scoped out. (38 passed, 5 scoped out and not run, per the summary line; no FAIL lines; stress.py passed alone on the box)
selftests rc=0 selftest_scope.py selected 83 steps (SCOPED); replayed from governance.yml: launch, the 83 steps, unread. First replay omitted the scope step's selftest-scope.txt, so prepr/open-pr/pr-args/beatd/update-pr failed on a missing bg path (replay fault, not the PR); re-ran those five with the file in place: all rc 0, unread rc 0. All other steps rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only; log /tmp/cilogs/owed.log)
VERDICT: PASS
TOKENS input_tokens=162 output_tokens=23534 cache_creation_input_tokens=153883 cache_read_input_tokens=6564121 turns=83
METER started=2026-12-18T03:00:34Z finished=2026-12-18T04:04:19Z wall_s=3825 logs_bytes=2896788 model=claude-sonnet-5-5
