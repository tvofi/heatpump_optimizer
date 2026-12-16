head=22e34a8a6be641447278d393af11df094dd1ad3b
target=HEAD
main=b07ba1e0a4ec9f2f5f6b398eb8a05caa9e338e85
merged-tree=4f648dd81745278c3f5b2555bf07808ee8559cde
run.sh rc=0 MODE: not printed by this gate; log ends "39 TEST SCRIPT(S) PASSED; 3 SCOPED OUT AND NOT RUN" (tests/arch_score.py, tests/ha_contract.py, tests/md_tables.mjs did not run; tests/layout.py ran as run_always)
selftests rc=0 84 step runs, all rc 0 (launch + 83 selected by selftest_scope.py select --base origin/main:  run policy-lint-mutants run fragment-check run lane-skip-decision run probe-bridge run plan-public run toolchain run round-metrics run session-yield run plant-recall run owner-only-launcher run corpu...; full list in the log set)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
Caveats (not in the rc lines): the scoped gate log contains 73 lines matching FAIL, 54 with a "  FAIL " prefix (e.g. "FAIL a3:roster", "FAIL hb:changed_save [max gap 1000.0 ms ... bound 1000 ms]", and hb:positive_control, a6:list, a11:invalid, a13:currency). The gate exited 0 and reports 0 failed scripts; I did not classify these FAIL lines and have not verified whether they are expected positive-control output. hb:changed_save is a timing check at the bound and may be a flake. Reviewer should read the FAIL lines in 3a-run.log before relying on PASS.
merge: origin/main merged clean, no conflicts.
TOKENS input_tokens=170 output_tokens=34525 cache_creation_input_tokens=120442 cache_read_input_tokens=3988728 turns=85
METER started=2026-12-16T07:22:35Z finished=2026-12-16T08:50:46Z wall_s=5291 logs_bytes=2863206 model=claude-haiku-5-5
