PR: #pr-mm
Head: 3af4ce039cec4ba3e73fd24241c5c8b206b35889
Status: PASS
Checks: layout_guard,structure,closure_no_copies,sweep,merge_train,batch_build,roster_sync,postmerge,plan_page,selftest_wiring,policy_lint,rules_sync,brief_lint
Gate-Status: PASS
Selftest-Status: PASS
bus-nonce: 33bcec5748e483839ecdf4831f0bacfa
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Merge-Base: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af

## Scoped CI Proxy Receipt (`r12-post1500-w2-ci-pr-mm-r2`)

- Ref: `refs/heads/handoff/r12-owner-merge-methods-r2`
- Head: `3af4ce039cec4ba3e73fd24241c5c8b206b35889`
- Merge-Base with `origin/main`: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`
- `bus-nonce`: `33bcec5748e483839ecdf4831f0bacfa`
- `Gate-Status`: `PASS` (6/6 gate and policy checks passed)
- `Selftest-Status`: `PASS` (7/7 selftest/wiring checks passed; `1707` self-test assertions, `0` failed; `184` self-testing wired, `0` unwired)
- Overall `Status`: `PASS` (13/13 checks exited `0`)

## Gate & Policy Lint Results (`Gate-Status: PASS`)

| Check | Command | Exit Code | Verbatim Counts | Log |
|---|---|---|---|---|
| `layout_guard` | `python3 -I tests/layout.py --guard --base origin/main` | `0` | `layout: GUARD: 0 refusal(s) against 0a62438dcd9d` | `logs/layout_guard.log` |
| `structure` | `python3 -I tests/structure.py` | `0` | `30` `ok` lines; `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `closure_no_copies` | `python3 -I tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `policy_lint` (`--budgets`) | `node tools/policy/policy_lint.mjs --budgets` | `0` | `always-loaded: ~3595 tokens, cap 3349 +band 500 = 3849`; `corpus: ~71329 tokens, cap 71488 +band 500 = 71988`; `role fixer ~6247 tokens, cap 5852 +band 500 = 6352`; `role record ~7128 tokens, cap 7405 +band 500 = 7905`; `role policy ~9858 tokens, cap 9958 +band 500 = 10458` | `logs/policy_lint.log` |
| `rules_sync` (`--check`) | `node tools/policy/rules_sync.mjs --check` | `0` | `RULES-SYNC ok: every generated rule is the generated form of its source` | `logs/rules_sync.log` |
| `brief_lint` | `node tools/policy/brief_lint.mjs` | `0` | `CARRY: 41 carry file(s) (dev/programme/carries/carry-<issue>.json)`; `TOTAL: 0 error(s) across 42 file(s)`; `FIXTURE ok: 13 error(s)` / `10 error(s)`; `COUNTS ok: 1 error(s) and 0 warning(s) on count-drift.json; 8 of 9 shared rule(s) run over a brief`; `CARRY ok: 10 error(s)`; `GUARD/EXCLUDE/LOCATE/ISSUELESS/ROSTER/CONTROL/LEGACY-CONTROL/LEGACY-LISTED-CLEAN/TREEREV/PLAYBOOK/REPIN ok` | `logs/brief_lint.log` |

## Selftest & Wiring Results (`Selftest-Status: PASS`)

| Check | Command | Exit Code | Verbatim Counts | Log |
|---|---|---|---|---|
| `sweep` (`--self-test`) | `python3 -I tools/ci/sweep.py --self-test` | `0` | `sweep self-test: 169 checks, 0 failed` | `logs/sweep.log` |
| `merge_train` (`--self-test`) | `python3 -I tools/audit/seat/merge_train.py --self-test` | `0` | `merge_train self-test: 1002 checks, 0 failed` | `logs/merge_train.log` |
| `batch_build` (`--self-test`) | `python3 -I tools/audit/seat/batch_build.py --self-test` | `0` | `batch_build self-test: 158 checks, 0 failed` | `logs/batch_build.log` |
| `roster_sync` (`--self-test`) | `python3 -I tools/audit/seat/roster_sync.py --self-test` | `0` | `roster_sync self-test: 107 checks, 0 failed` | `logs/roster_sync.log` |
| `postmerge` (`--self-test`) | `python3 -I tools/audit/seat/postmerge.py --self-test` | `0` | `postmerge self-test: 97 checks, 0 failed` | `logs/postmerge.log` |
| `plan_page` (`--self-test`) | `python3 -I tools/audit/seat/plan_page.py --self-test` | `0` | `plan_page self-test: 174 checks, 0 failed` | `logs/plan_page.log` |
| `selftest_wiring` (`--check`) | `python3 -I tools/audit/seat/selftest_wiring.py --check` | `0` | `selftest_wiring: 184 self-testing, 184 wired, 0 unwired`; `5 control(s) that need a run line, 0 without one`; `0 index gap(s)` | `logs/selftest_wiring.log` |
