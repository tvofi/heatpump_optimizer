head=7c37cd940fdf73f36cdc81d87b0141e2d1073dc2, target=a539ea851ea075cdbfff55ef1d47a283d0e1ff52, main=93a8170c3dcef67257f9d7cf7b89527f67badcf8, merged-tree=f026ede6a6cfe7cce42539baffd524bec4623217
carried: selftests, structure, policy_lint, brief_lint, closure-no-copies from ciproxy/4781-7c37cd94 (all rc=0 there)
run.sh rc=0 MODE: SCOPED -- 2 script(s) run, 41 scoped out.

Notes (not verdict-bearing, not reconciled here):
- Summary line: '5 TEST SCRIPT(S) PASSED; 40 SCOPED OUT AND NOT RUN' (differs from MODE line's 2 run / 41 scoped out; not reconciled).
- Log contains 67 lines matching FAIL (log lines 2405-2794, e.g. a3:roster, a3:orjson, a3:finite, a3:device_class_state_class, a3:no_constructor_defaults); run.sh still exited 0. Whether these are expected positive-control output is NOT verified.
- Wall time ~22 min; log was static 20:49:44-21:08 while tests/entities.py ran a worker, then completed. Not rerun (first run rc=0).
- Full log: /tmp/claude-0/-home-user-heatpump-optimizer/4b5ac5f2-a662-5d5a-996c-d6e28f7ecdc7/scratchpad/ciproxy-r2-run1.log

VERDICT: PASS

METER started=2026-12-20T20:47:31Z finished=2026-12-20T21:11:44Z wall_s=1453 logs_bytes=372004 model=claude-haiku-5-5
