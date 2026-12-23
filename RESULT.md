head=27a0780521b69252894898ab5947a920cd4231b9
target=HEAD
main=0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
merged-tree=86e07b43786d4850f794cd5c8bf7c6255267f1c0
run.sh rc=0 MODE: SCOPED -- 33 script(s) run, 11 scoped out.
selftests rc=0 launch + 82 steps (83 selected by selftest_scope.py select; 5 waiters rerun after a replay fault, see notes)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not part of the verdict lines):
- LIVE pull/4880/head = HEAD = 27a07805; no merge-main commits, so TESTED=HEAD. origin/main was already an ancestor of HEAD (merge-base 0c3dbf01), so the merged worktree is HEAD itself and merged-tree equals HEAD^{tree}.
- Replay fault, fixed: the first selftest pass ran launch and the selected steps but not the scope step that writes $RUNNER_TEMP/selftest-scope.txt, so the five detached-self-test waiters (prepr, open-pr, pr-args, beatd, update-pr) found nothing to start and returned rc=1 in 0s. Fixed by writing the selected ids to that file, then rerunning launch and those five: all rc=0 (prepr 628 passed, beatd 166 checks, pr_args 307 checks, open-pr and update-pr pass). The rc=1 lines are not counted as results.
- app-approval and verdict-bus were run after run.sh finished (rc=0 both).
- PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES were unset for the self-test replay, as step 3b requires; prepr.sh, open_pr.sh, update_pr.sh were not run directly by this seat.
- run.sh rc=0, but its log (run.log lines 13237-13334) contains FAIL-prefixed lines from audit-style checks (a3 orjson/finite/device_class_state_class/no_constructor_defaults, a4 bridged/unavailable/stale/buttons/recovered, a5 pages_ok/byte_unchanged/service_examples/service_bounds, a8 register_once/deregister, a10 no_credential/no_precise_location). The run's MODE is REPORT for the layout check and exit 0 on findings; these were recorded here, not adjudicated by this seat. Line 13233 was too long to excerpt.
- Known-defect XFAIL lines at run.log 10619 and 10622 (flat-price savings) are recorded as XFAIL by the harness.
- HARNESS-TIME-BOUND not triggered: no harness_headers failure.
- Comms: seat_comms.sh init ran; the background loop exited immediately, so no heartbeat was delivered to the orchestrator and no inbox commands were received. Checkpoints were posted at run and replay milestones.

TOKENS input_tokens=240 output_tokens=78709 cache_creation_input_tokens=324180 cache_read_input_tokens=9188513 turns=118
METER started=2026-12-23T14:33:56Z finished=2026-12-23T16:04:50Z wall_s=5454 logs_bytes=2982499 model=claude-haiku-5-5
