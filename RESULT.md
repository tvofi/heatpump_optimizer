Fix done: 3614f1660a590afcf6bd12d9b5ffb0045eeb79d3

Three self-test clones now go through throwaway_git_clone; hooks-setup read set recorded again (only run_sha changed).
- throwaway_git --check: main 9fdad610b6 0 refused; 62196b68 3 refused; this head 0 refused.
- selftest_scope static: 145 gated steps, 0 problems.
- self-tests: liveness 46/0, merge_train 1003/0, hooks_setup 82/0, prepr 637/0; the selected job steps (all, a gate file changed) exit 0 locally.
- prepr.sh scoped: rc 0, code steps skipped; its log says code-scanning alerts were not read (HTTP 403).
- Pushed: refs/heads/handoff-wip/r13-loops-end-6. main has moved past d04c3bef and was not merged.
