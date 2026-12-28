PR: #4955
Head: 0caff3ef41cacea08aca974468025618b945546e
Status: PASS
Checks: tools/audit/regret_oracle.py --self-test, tests/harness_headers.py, tests/structure.py, tests/closure.py no-copies, tools/policy/policy_lint.mjs, tools/policy/policy_lint.mjs --budgets, tools/policy/brief_lint.mjs, tools/policy/rules_sync.mjs --check, tools/policy/check-wave-script.mjs, tools/audit/fold_ledger.py check, tools/audit/check_scopes.py --repo .
Main: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af
Gate-Status: PASS
Gate-Checks: tools/audit/regret_oracle.py --self-test, tests/harness_headers.py, tests/structure.py, tests/closure.py no-copies, tools/policy/policy_lint.mjs, tools/policy/policy_lint.mjs --budgets, tools/policy/brief_lint.mjs, tools/policy/rules_sync.mjs --check, tools/policy/check-wave-script.mjs, tools/audit/fold_ledger.py check, tools/audit/check_scopes.py --repo .

## Stand-In Scoped CI Receipt (PR #4955, r5)

- Branch: `refs/heads/handoff/r12-pr4955-r5`
- Head: `0caff3ef41cacea08aca974468025618b945546e`
- Base: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` (`origin/main`, merge-base `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`)
- Generated: `2026-12-28T17:11:10Z`
- Verdict: `PASS` (11 of 11 checks passed, 0 failed, 461s total)

## Check Results

| Check | Command | Exit Code | Elapsed | Verbatim Tally | Log |
|---|---|---|---|---|---|
| `tools/audit/regret_oracle.py --self-test` | `python3 -I tools/audit/regret_oracle.py --self-test` | `0` | `37s` | SELF-TEST passed (89 arms) | `logs/regret_oracle_selftest.log` |
| `tests/harness_headers.py` | `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/harness_headers.py` | `0` | `164s` | ALL 119 HARNESS HEADER CHECKS PASSED | `logs/harness_headers.log` |
| `tests/structure.py` | `PYTHONPATH=tests/hastub python3 tests/structure.py` | `0` | `36s` | STRUCTURE RATCHET PASSED (115 counting rules hold, 25 ratchet metrics within structure_budgets.json) | `logs/structure.log` |
| `tests/closure.py no-copies` | `python3 tests/closure.py no-copies` | `0` | `11s` | closure: no test file defines a symbol production also defines | `logs/closure_no_copies.log` |
| `tools/policy/policy_lint.mjs` | `node tools/policy/policy_lint.mjs` | `0` | `56s` | TOTAL: 0 error(s) across 58 policy file(s); FIXTURE ok: 98 error(s) hold 325 pins across 12 check classes | `logs/policy_lint.log` |
| `tools/policy/policy_lint.mjs --budgets` | `node tools/policy/policy_lint.mjs --budgets` | `0` | `0s` | always-loaded ~3595<=3849; corpus ~70378<=71988; role fixer ~6247<=6352; role record ~7128<=7905; role policy ~9858<=10458 | `logs/policy_lint_budgets.log` |
| `tools/policy/brief_lint.mjs` | `node tools/policy/brief_lint.mjs` | `0` | `120s` | TOTAL: 0 error(s) across 42 file(s); all brief_lint self-test fixtures passed | `logs/brief_lint.log` |
| `tools/policy/rules_sync.mjs --check` | `node tools/policy/rules_sync.mjs --check` | `0` | `0s` | RULES-SYNC ok: every generated rule is the generated form of its source | `logs/rules_sync_check.log` |
| `tools/policy/check-wave-script.mjs` | `node tools/policy/check-wave-script.mjs` | `0` | `4s` | 329 passed, 0 failed | `logs/check_wave_script.log` |
| `tools/audit/fold_ledger.py check` | `python3 -I tools/audit/fold_ledger.py check` | `0` | `1s` | fold_ledger: 88 classes, 1232 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 201 rca entries; 0 violation(s) | `logs/fold_ledger_check.log` |
| `tools/audit/check_scopes.py --repo .` | `python3 tools/audit/check_scopes.py --repo .` | `0` | `32s` | ok coverage tracked=23862 in_universe=2180 excluded=21682 unclassified=0; 0 harness citation gaps | `logs/check_scopes.log` |
