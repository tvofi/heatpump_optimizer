PR: #pr-mm
Head: 91b422493a83e98a7c5002629efe65fff1a6ef1a
Status: PASS
Checks: structure,closure_no_copies,policy_lint,rules_sync,brief_lint,selftest_wiring
bus-nonce: 91b42249
Gate-Status: PASS
Selftest-Status: PASS
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Merge-Base: 5316ce35843dce194572cc44c6ccf5796ab4b40a

## Scoped CI Proxy Receipt (`r12-post1500-w3-ci-pr-mm-r4`)

- Ref: `refs/heads/handoff/r12-owner-merge-methods-r4`
- Head: `91b422493a83e98a7c5002629efe65fff1a6ef1a`
- `bus-nonce`: `91b42249`
- Merge-Base with `origin/main`: `5316ce35843dce194572cc44c6ccf5796ab4b40a`
- `Gate-Status`: `PASS` (5/5 gate and policy checks passed)
- `Selftest-Status`: `PASS` (`selftest_wiring --check` passed; `185` self-testing wired, `0` unwired; `5` controls, `0` without run line; `0` index gaps)
- Overall `Status`: `PASS` (6/6 checks exited `0`)

## Check Results

| Check | Command | Exit Code | Summary | Log |
|---|---|---|---|---|
| `structure` | `python3 tests/structure.py` | `0` | `30` `ok` lines (`115 counting rules hold`); `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `closure_no_copies` | `python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `policy_lint` (`--budgets`) | `node tools/policy/policy_lint.mjs --budgets` | `0` | `always-loaded: ~3595 tokens, cap 3349 +band 500 = 3849`; `corpus: ~70469 tokens, cap 71488 +band 500 = 71988`; `role fixer ~6247 tokens, cap 5852 +band 500 = 6352`; `role record ~7128 tokens, cap 7405 +band 500 = 7905`; `role policy ~9858 tokens, cap 9958 +band 500 = 10458` | `logs/policy_lint.log` |
| `rules_sync` (`--check`) | `node tools/policy/rules_sync.mjs --check` | `0` | `RULES-SYNC ok: every generated rule is the generated form of its source` | `logs/rules_sync.log` |
| `brief_lint` | `node tools/policy/brief_lint.mjs` | `0` | `CARRY: 41 carry file(s) (dev/programme/carries/carry-<issue>.json)`; `TOTAL: 0 error(s) across 42 file(s)`; `FIXTURE ok: 13 error(s)` / `10 error(s)`; `COUNTS ok: 1 error(s) and 0 warning(s) on count-drift.json; 8 of 9 shared rule(s) run over a brief`; `CARRY ok: 10 error(s)`; `GUARD/EXCLUDE/LOCATE/ISSUELESS/ROSTER/CONTROL/LEGACY-CONTROL/LEGACY-LISTED-CLEAN/TREEREV/PLAYBOOK/REPIN ok` | `logs/brief_lint.log` |
| `selftest_wiring` (`--check`) | `python3 -I tools/audit/seat/selftest_wiring.py --check` | `0` | `selftest_wiring: 185 self-testing, 185 wired, 0 unwired`; `5 control(s) that need a run line, 0 without one`; `0 index gap(s)` | `logs/selftest_wiring.log` |
