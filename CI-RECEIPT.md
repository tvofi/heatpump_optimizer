PR: #pr-mm
Head: 7b54c19573e5ed71701ea52e1d919b754fb1765b
Status: PASS
Checks: merge_train,batch_build,roster_sync,plan_page,sweep,selftest_wiring,structure,closure_no_copies,policy_lint,rules_sync,brief_lint
Gate-Status: PASS
Selftest-Status: PASS
Main: b94d5b453d8fe8f802266602f403484c6741490f
Merge-Base: 0e416f880c488d0d67600b2907b38a4f490a7830

## Scoped CI Proxy Receipt (`r12-post1500-w3-ci-pr-mm-r3`)

- Ref: `refs/heads/handoff/r12-owner-merge-methods-r3`
- Head: `7b54c19573e5ed71701ea52e1d919b754fb1765b`
- Merge-Base with `origin/main`: `0e416f880c488d0d67600b2907b38a4f490a7830`
- `Gate-Status`: `PASS` (5/5 gate and policy checks passed)
- `Selftest-Status`: `PASS` (6/6 selftest/wiring checks passed; `1611` self-test assertions, `0` failed; `185` self-testing wired, `0` unwired)
- Overall `Status`: `PASS` (11/11 checks exited `0`)

## Selftest & Wiring Results (`Selftest-Status: PASS`)

| Check | Command | Exit Code | Verbatim Counts | Log |
|---|---|---|---|---|
| `merge_train` (`--self-test`) | `python3 tools/audit/seat/merge_train.py --self-test` | `0` | `merge_train self-test: 1002 checks, 0 failed` | `logs/merge_train.log` |
| `batch_build` (`--self-test`) | `python3 tools/audit/seat/batch_build.py --self-test` | `0` | `batch_build self-test: 158 checks, 0 failed` | `logs/batch_build.log` |
| `roster_sync` (`--self-test`) | `python3 tools/audit/seat/roster_sync.py --self-test` | `0` | `roster_sync self-test: 107 checks, 0 failed` | `logs/roster_sync.log` |
| `plan_page` (`--self-test`) | `python3 tools/audit/seat/plan_page.py --self-test` | `0` | `plan_page self-test: 174 checks, 0 failed` | `logs/plan_page.log` |
| `sweep` (`--self-test`) | `python3 tools/ci/sweep.py --self-test` | `0` | `sweep self-test: 170 checks, 0 failed` | `logs/sweep.log` |
| `selftest_wiring` (`--check`) | `python3 tools/audit/seat/selftest_wiring.py --check` | `0` | `selftest_wiring: 185 self-testing, 185 wired, 0 unwired`; `5 control(s) that need a run line, 0 without one`; `0 index gap(s)` | `logs/selftest_wiring.log` |

## Gate & Policy Lint Results (`Gate-Status: PASS`)

| Check | Command | Exit Code | Verbatim Counts | Log |
|---|---|---|---|---|
| `structure` | `PYTHONPATH=tests/hastub python3 tests/structure.py` | `0` | `30` `ok` lines; `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `closure_no_copies` | `python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `policy_lint` (`--budgets`) | `node tools/policy/policy_lint.mjs --budgets` | `0` | `always-loaded: ~3595 tokens, cap 3349 +band 500 = 3849`; `corpus: ~71436 tokens, cap 71488 +band 500 = 71988`; `role fixer ~6247 tokens, cap 5852 +band 500 = 6352`; `role record ~7128 tokens, cap 7405 +band 500 = 7905`; `role policy ~9858 tokens, cap 9958 +band 500 = 10458` | `logs/policy_lint.log` |
| `rules_sync` (`--check`) | `node tools/policy/rules_sync.mjs --check` | `0` | `RULES-SYNC ok: every generated rule is the generated form of its source` | `logs/rules_sync.log` |
| `brief_lint` | `node tools/policy/brief_lint.mjs` | `0` | `CARRY: 41 carry file(s) (dev/programme/carries/carry-<issue>.json)`; `TOTAL: 0 error(s) across 42 file(s)`; `FIXTURE ok: 13 error(s)` / `10 error(s)`; `COUNTS ok: 1 error(s) and 0 warning(s) on count-drift.json; 8 of 9 shared rule(s) run over a brief`; `CARRY ok: 10 error(s)`; `GUARD/EXCLUDE/LOCATE/ISSUELESS/ROSTER/CONTROL/LEGACY-CONTROL/LEGACY-LISTED-CLEAN/TREEREV/PLAYBOOK/REPIN ok` | `logs/brief_lint.log` |
