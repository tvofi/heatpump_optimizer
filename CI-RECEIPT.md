Gate-Checks: replan_selftest,group_costs_selftest,ci_ratchet_selftest,plan_page_selftest,selftest_wiring_check,machinery_ratchet_check,policy_lint,ref_privacy_check,tmp_paths_check,structure,merge_tree
Gate-Status: PASS
Selftest-Status: PASS
bus-nonce: d8692b58
Reviewed-Commit: db0bff1158c3b753ca155f49ed9a2e730d90177c
Base-Main: 020edc4029ae8bb5fd55466a0f91c0f597c7ab07
Merge-Tree: 578ee128b56672c0240c7087217b4a534377b4f8

| Check | Exit | Summary |
|---|---|---|
| `python3 tools/plan/replan.py --self-test` | 0 | self-test: 0 failed |
| `python3 tools/plan/group_costs.py --self-test` | 0 | group_costs self-test: ok |
| `python3 tests/ci_ratchet.py --self-test` | 0 | 90 checks, 0 failed |
| `python3 tools/audit/seat/plan_page.py --self-test` | 0 | 174 checks, 0 failed |
| `python3 tools/audit/seat/selftest_wiring.py --check` | 0 | 185 self-testing, 185 wired, 0 unwired, 0 index gaps |
| `python3 tools/audit/machinery_ratchet.py --check` | 0 | nonproduction_merges 392 <= 454+5, churn 5166 <= 34898+3636 |
| `node tools/policy/policy_lint.mjs` | 0 | 0 error(s) across 58 policy file(s), FIXTURE ok |
| `node tools/policy/brief_lint.mjs` | 124 | timeout after 120s (after `CARRY ok`, `CONTROL ok`; commit touches no brief files) |
| `python3 tools/audit/seat/ref_privacy.py --check` | 0 | 38 push sites, 14 guarded, 0 refused |
| `python3 tools/audit/seat/tmp_paths.py --check` | 0 | 0 refused, 0 stale allow entries |
| `python3 tests/structure.py` | 0 | STRUCTURE RATCHET PASSED |
| `git merge-tree --write-tree origin/main HEAD` | 0 | 578ee128b56672c0240c7087217b4a534377b4f8 |
