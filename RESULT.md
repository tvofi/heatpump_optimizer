head=9ab27f2811c6583b720d4123699ab76c9cb8b488
target=HEAD
main=93a8170c3dcef67257f9d7cf7b89527f67badcf8
merged-tree=eabf1e64436deadcd64ccb02b79b32611b4b8f4e
run.sh rc=0 MODE: SCOPED -- 1 script(s) run, 42 scoped out.
selftests rc=0 scope launch policy-lint-mutants owner-only-channel push-script-decisions app-push dependency-graph-census verdict-bus codeql-leg-scope temp-or-machine-path push-names-the-host orchestrator-tick critical-path-and-flow self-tests-outside-seat record-row-generator review-packet roster-library tick-loop throwaway-git-helper merge-train ci-shards ci-probe-instrument ci-predictor prepr beatd selftest-scope unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- The gate's MODE line reads "1 script(s) run, 42 scoped out"; its tail reads "5 TEST SCRIPT(S) PASSED; 40 SCOPED OUT AND NOT RUN". The counts do not reconcile; both are recorded verbatim.
- The gate log holds 67 FAIL lines, all from fixture arms in the self-test output (e.g. a3:roster, a4:bridged). The verdict is decided by rc only, so they do not change it.
- Replay: scope and launch ran first, then the 24 steps that tools/ci/selftest_scope.py selected, then unread. Every rc is 0.
- Merge: origin/main (93a8170c3dcef67257f9d7cf7b89527f67badcf8) merged cleanly into the PR head; no conflicts.
- No log has a nonzero rc, so no log tails are attached.
METER started=2026-12-20T19:21:05Z finished=2026-12-20T19:43:25Z wall_s=1340 logs_bytes=800049 model=claude-haiku-5-5
