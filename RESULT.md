head=55c2b999210c6e5c7514430437d7500db94a48fd
target=HEAD
main=2c6ade6f92050c113e04bef97750dab70f43a447
merged-tree=840ff0ee8ab27eba581f1fe638d610aecff2e65a
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out. Final line: 33 TEST SCRIPT(S) PASSED; 9 SCOPED OUT AND NOT RUN
selftests rc=0 84 gated step(s) run (selector: MODE: SCOPED -- 84 step(s) run), plus launch and unread (both rc=0). Note: the first pass left 5 detached steps (prepr, open-pr, pr-args, beatd, update-pr) at rc=1 because my runner skipped the scope step that writes selftest-scope.txt; after writing that file from the selection and rerunning them, all 5 are rc=0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

NOTE on run.sh: rc=0, but its log has 61 lines beginning "  FAIL " from script output (hb:positive_control, hb:changed_save, a3:roster, a3:orjson, a3:finite, a3:device_class_state_class, a3:no_constructor_defaults, a4:*, a6:*, a8:*, a9:*, and others). Each script's own verdict was pass (rc=0). I did not verify that each FAIL line is an expected negative case. Read them before relying on this PASS.

No rc is nonzero in the final state, so no failing-log tails are included.

TOKENS input_tokens=67 output_tokens=17478 cache_creation_input_tokens=75034 cache_read_input_tokens=2792871 turns=32
METER started=2026-12-13T07:34:25Z finished=2026-12-13T08:40:06Z wall_s=3941 logs_bytes=2830784 model=claude-haiku-5-5
