head=d74d57981bb8fad664085d8968a9fd5996fc5d8a
target=HEAD
main=884ac91c80b41cb9b7d40d73830bf97e43f94684
merged-tree=b3b1a636aff48be0213875669dcb9f803b042a8a
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out. (33 test script(s) passed; 9 scoped out and not run)
selftests rc=0 82 of 82 selected steps run (MODE: SCOPED -- 82 step(s) run); 17 failed on the first pass for environment reasons and were rerun, see notes
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes (environment, no check bent):
- origin/main is already an ancestor of HEAD, so the merge was a no-op and merged-tree equals HEAD's tree.
- The gate prints 74 FAIL-labelled lines inside the Home Assistant lane's negative controls (for example a3:roster). Each sits beside an ok line and the script exited 0.
- First self-test pass: 17 steps failed for environment reasons. RUNNER_TEMP (/opt/hpo/runner-temp) did not exist, regret-oracle's PY was an unrendered expression, and the bg/ launcher had no selection file. I created the runner-temp directory, set PY to the venv-ci interpreter, and reran the 17 steps in order with the scope and launch steps first. All exited 0.
- owed-reds (print only, not a verdict input) printed 22 lines.
TOKENS input_tokens=164 output_tokens=30595 cache_creation_input_tokens=104873 cache_read_input_tokens=8624774 turns=82
METER started=2026-12-13T01:22:40Z finished=2026-12-13T02:40:52Z wall_s=4692 logs_bytes=2958626 model=claude-haiku-5-5
