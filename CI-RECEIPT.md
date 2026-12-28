PR: #4963
Head: 46fe951478a9be25b0ec75f7da5e8c6f8ce9552d
Main: 555db4e38bb400f5d30012912511ef78b0aa6c05
Golden-Ref: 555db4e38bb400f5d30012912511ef78b0aa6c05
Status: PASS
Gate-Status: PASS
Gate-Checks: tests/structure.py, tests/closure.py selftest, tests/closure.py no-copies, tools/audit/classes/p11_write_record.py --controls, tools/policy/policy_lint.mjs --budgets, tools/policy/rules_sync.mjs --check, tools/policy/brief_lint.mjs
Selftest-Status: PASS
Selftest-Checks: tools/audit/seat/closeout.py --self-test, tools/audit/seat/cloud_relay.sh --self-test

## Scoped CI Receipt

- Branch: `refs/heads/fix/r12-batch-tools-6`
- Head: `46fe951478a9be25b0ec75f7da5e8c6f8ce9552d`
- Merge-base with `origin/main` (`0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`): `555db4e38bb400f5d30012912511ef78b0aa6c05`
- `custom_components/` touched in `555db4e38bb400f5d30012912511ef78b0aa6c05...46fe951478a9be25b0ec75f7da5e8c6f8ce9552d`: none
- Date (UTC): `2026-12-28`

| # | Class | Command | Exit | Duration | Summary |
|---|---|---|---|---|---|
| 1 | gate | `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | 141s | `STRUCTURE RATCHET PASSED` (30 `ok` lines) |
| 2 | gate | `PYTHONPATH=tests/hastub python3 tests/closure.py selftest` | 0 | 10s | `ALL 137 closure shrink pins PASSED` |
| 3 | gate | `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` | 0 | 20s | `closure: no test file defines a symbol production also defines` |
| 4 | selftest | `python3 -I tools/audit/seat/closeout.py --self-test` | 0 | 3s | `closeout self-test: 61 checks, 0 failed` |
| 5 | selftest | `bash tools/audit/seat/cloud_relay.sh --self-test` | 0* | ~11m | `cloud_relay self-test: 601 checks, 0 failed` (601 `ok`, 0 `FAIL`, 0 `not ok`) |
| 6 | gate | `python3 -I tools/audit/classes/p11_write_record.py --controls` | 0 | 5s | `p11_write_record alias_controls: 10 checks, 0 failed`; `RESULT controls_classes=1 failed=0` |
| 7 | gate | `node tools/policy/policy_lint.mjs --budgets` | 0 | 1s | `always-loaded: ~3595 tokens, cap 3349 +band 500 = 3849`; `corpus: ~71139 tokens, cap 71488 +band 500 = 71988`; `role fixer ~6247/6352`; `role record ~7128/7905`; `role policy ~9858/10458` |
| 8 | gate | `node tools/policy/rules_sync.mjs --check` | 0 | 0s | `RULES-SYNC ok: every generated rule is the generated form of its source` |
| 9 | gate | `node tools/policy/brief_lint.mjs` | 0 | 361s | `files=44 errs=0 warns=7` (outside fixtures); `CARRY ok`, `CONTROL ok`, `LEGACY-CONTROL ok`, `LEGACY-LISTED-CLEAN ok`, `TREEREV ok`, `PLAYBOOK ok`, `REPIN ok` |

### Notes

- Check 5 (`*`): the outer shell wrapper hit its execution timeout before recording `$?`, while the `cloud_relay.sh --self-test` child continued to completion and wrote `cloud_relay self-test: 601 checks, 0 failed` as its final line (`601` `ok` lines, `0` `FAIL` lines, `0` `not ok` lines). Exit code `0` follows directly from `tools/audit/seat/cloud_relay.sh` lines 2775 (`echo ...; [ "$bad" = 0 ]`) and 2779 (`self_test; exit $?`).
- Check 6: located at `tools/audit/classes/p11_write_record.py` (no file exists at `tools/audit/seat/p11_write_record.py`).
