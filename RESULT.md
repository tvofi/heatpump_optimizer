head=baf63fdd72f97469e6109c52872f5d55dc10794a
target=HEAD
main=c38f80355b16d7eed3fde351f2dcd49ead5e5519
merged-tree=3cabb919c4ce1835b46f3e9f24bf6a59a346cae2
run.sh rc=0 MODE: SCOPED -- 24 script(s) run, 17 scoped out. (26 TEST SCRIPT(S) PASSED; 16 SCOPED OUT AND NOT RUN; GATE_SCOPE=auto GOLDEN_MODE=drift)
selftests rc=0 82 of 82 gated step(s) run (tools/ci/selftest_scope.py select --base origin/main --head HEAD; second pass with RUNNER_TEMP set and the launch step run first)
structure rc=0 (STRUCTURE RATCHET PASSED)
policy_lint rc=0 brief_lint rc=0 owed_reds rc=0 (print only)
VERDICT: PASS

Notes:
- TESTED=HEAD (fetch of pull/4256/head returned baf63fdd, unchanged). Merge of origin/main into the detached worktree was clean; no conflict.
- First selftest pass ran without RUNNER_TEMP; 29 steps exited 2 and prepr exited 127 on the missing /opt/hpo/runner-temp directory and the absent bg/lib.sh. That was a runner setup error, not a failure in the tree. The second pass set RUNNER_TEMP, ran the launch step first, and all 82 steps exited 0.
- run.sh log contains "FAIL" lines inside tests/entities.py output (a3:roster, a3:orjson, a3:no_constructor_defaults, a4:bridged, and others). tests/entities.py exited 0 and reported its checks ok; the FAIL lines appear to be negative-control output, not failures of the gate. Recorded here for the record.
- Log tails: none, every rc is 0.
METER started=2026-12-12T18:51:45Z finished=2026-12-12T20:19:31Z wall_s=5266 logs_bytes=2629631 model=withheld-per-repository-policy
