head=9325ca8d3cf7c8f97f8b1294275a4a3d093e9c66
target=9325ca8d3cf7c8f97f8b1294275a4a3d093e9c66
main=b636cd7bd1c29afaee6414fa0980d0220f8fab00
merged-tree=b45b4dc72049b373b4b1e87965f0f360fff3844b
run.sh rc=0 MODE: SCOPED -- 34 script(s) run, 9 scoped out. (stress.py ok alone, 513s; the "FAIL" lines in run.log are planted-control output of passing scripts)
selftests rc=0 83 selected steps (+launch, waiters) via tools/ci/selftest_scope.py select; 85 steps ran. First replay pass had one rc 127 on step regret-oracle: my replay left the unresolved expression ${{ steps.regret-oracle-python.outputs.python-path }} in PY (a setup-python 'uses' step). Re-ran that step alone with PY unset as the step's own comment allows: rc 0, "SELF-TEST passed (64 arms)". No other step failed.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=71 output_tokens=10299 cache_creation_input_tokens=60563 cache_read_input_tokens=3136309 turns=37
METER started=2026-12-19T17:01:37Z finished=2026-12-19T18:13:32Z wall_s=4315 logs_bytes=2930309 model=claude-sonnet-5-5
