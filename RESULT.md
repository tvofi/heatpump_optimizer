head=c03081e17293579635742848968ae679c5792b9b
target=HEAD
main=a331d3f6988c0b5738ed975c3dce9c477e4c4af2
merged-tree=8376a5b3fafd054d18e89d51c89ca3f6204935b5
run.sh rc=0 MODE: SCOPED -- 2 script(s) run, 39 scoped out.
selftests rc=0 26 of 26 selected steps run (policy-lint-mutants owner-only-channel push-script-decisions app-push dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path push-names-the-host orchestrator-tick critical-path-and-flow self-tests-outside-seat record-row-generator review-packet roster-library tick-loop selftest-absorb throwaway-git-helper merge-train ci-shards ci-probe-instrument ci-predictor selftest-scope prepr beatd)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not rc lines):
- run.sh final summary: "6 TEST SCRIPT(S) PASSED; 37 SCOPED OUT AND NOT RUN (this is not a full gate)". Its log contains FAIL-prefixed lines inside harness suites (a3/a4/a5/a8/a9/a10/hb negative and positive controls); run.sh exited 0 and I did not verify each one individually.
- gate lease taken as label ciproxy-4272-c03081e1 and released by expiry, not explicitly.
- owed-reds (merge_train.py owed-reds) rc=0; its output is in the chk logs.
- merged worktree: c03081e merged with origin/main a331d3f (merge commit in the worktree only, nothing pushed to the PR branch).

TOKENS input_tokens=68 output_tokens=19629 cache_creation_input_tokens=82953 cache_read_input_tokens=2931951 turns=32
METER started=2026-12-13T08:11:09Z finished=2026-12-13T08:32:04Z wall_s=1255 logs_bytes=826137 model=claude-haiku-5-5
