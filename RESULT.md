head=2711397ffed89d6dc3d406a525fc0f7bafe71daf
target=HEAD
main=f5c94d305a971694f941fb62f3e16fc38a76fc2e
merged-tree=2a5ba32614a8718e8797c04a3197c7fc63dd4d1c
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto printed FULL; "ALL TEST SCRIPTS PASSED"; FAIL-prefixed lines in the log are negative-control fixtures inside a3/a4 self-checks, the script rc is 0)
selftests rc=0 85 of 85 steps selected (selftest_scope.py select --base origin/main); run in workflow order via tools/ci/selftest_step.sh. First pass: 80 ok, 5 env failures (prepr, open-pr, pr-args, beatd, update-pr: missing bg/lib.sh because my runner skipped the 'launch' step). Retry with launch + those 5: all rc 0. (The runner's own exit code is 0 regardless of step rc; the retry summary is the evidence.)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Step logs: all nonzero rc were env-only (launch step ordering), resolved on retry; no nonzero rc remains.
TOKENS input_tokens=104 output_tokens=20016 cache_creation_input_tokens=82303 cache_read_input_tokens=4856868 turns=52
METER started=2026-12-13T06:27:52Z finished=2026-12-13T07:43:33Z wall_s=4541 logs_bytes=2864335 model=claude-haiku-5-5
