head=8f60f0ab1b29b5ce271b5d4209116ce963479e7f
target=8f60f0ab1b29b5ce271b5d4209116ce963479e7f
main=173db73555bcffc771bffa235a073468fe63deec
merged-tree=b3aa6d0f86dce041617650837da578ae7b12705b
run.sh rc=0 MODE: SCOPED -- 8 script(s) run, 34 scoped out. (11 script(s) PASSED, 33 scoped out; main already an ancestor, merge was a no-op)
selftests rc=0 selftest_scope selected 45 steps (+launch, unread): all 47 replayed from the merged worktree, FAILED []; stress ran inside the gate, rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: run.log carries two "FAIL a3:roster" / "FAIL a3:orjson" lines; they are diagnostic output of a gate script that exited 0 (the gate reported all scripts passed). owed-reds output was printed to /tmp/logs/owed.log only (record, not a gate).
TOKENS input_tokens=93 output_tokens=13898 cache_creation_input_tokens=93398 cache_read_input_tokens=2564180 turns=48
METER started=2026-12-17T08:34:08Z finished=2026-12-17T09:29:45Z wall_s=3337 logs_bytes=1843440 model=claude-sonnet-5-5
