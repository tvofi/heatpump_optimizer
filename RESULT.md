head=9d6aa5a042c913268ab70eed0e64fb0ceb2ae3c7
target=HEAD
main=bc53152a0b9a5c84f50ba6a9a71d51afa8dca753
merged-tree=ea73175c56bb284d7e0907515c204664f6039027
run.sh rc=0 MODE: SCOPED -- 24 script(s) run, 17 scoped out.
selftests rc=0 MODE: SCOPED -- 82 step(s) run (all 82 rc 0; 5 PR-tool steps failed on the first pass because the runner did not run the launch step, and passed on rerun)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=1 main-known-only
VERDICT: PASS
Note: the only no-copies line is COPY-CLAIMED: tests/debug_collect.py defines 'kept' (main-known, hotfix #4268); it is not counted against VERDICT.
owed-reds rc=0 (printed only, see 3e-owed in the logs)

--- closure-no-copies (rc=1), last 60 lines ---
COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept

1 test-file symbol(s) share a name with production.
A test must import the production symbol, not re-implement
it: an assertion against a copy fails when the copy changes,
not when production does. See tests/README.md -- 'import the
real thing'.
TOKENS input_tokens=88 output_tokens=16936 cache_creation_input_tokens=77718 cache_read_input_tokens=3522786 turns=39
METER started=2026-12-13T03:24:49Z finished=2026-12-13T04:37:42Z wall_s=4373 logs_bytes=2657971 model=claude-haiku-5-5
