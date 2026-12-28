PR: #4975
Head: 25ceff98af60903a0f2e9cbf63fe636879e120a2
Status: PASS
Checks: selftest_wiring,selftest_scope,selftest_scope_mutants,selftest_absorb,selftest_mutants,ci_predict,prelude
Main: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Gate-Status: PASS
Gate-Checks: selftest_wiring, selftest_scope, selftest_scope_mutants, selftest_absorb, selftest_mutants, ci_predict, prelude

## Delta Stand-In CI Receipt (`governance / instrument-self-tests`)

- Branch: `handoff/selftest-absorb` at `25ceff98af60903a0f2e9cbf63fe636879e120a2`
- Base: `origin/main` at `b1664ef07e3fa44f15db86339a46a1a063e71bfd` (merge-base `b4890a49eadbfa4738840c4523cfe221709d0b93`)
- Changed files (`merge-base...HEAD`): `M tools/ci/selftest_closures.json` (+26 insertions, 0 deletions; 18 steps updated)
- `selftest_scope select --base b1664ef07e3fa44f15db86339a46a1a063e71bfd`: `MODE: FULL -- every step runs (a gate file changed: ['tools/ci/selftest_closures.json'])` (145 gated steps)

## Verbatim Check Results

| Check | Command | Exit Code | Verbatim Tally | Log |
|---|---|---|---|---|
| `selftest_wiring` (`--check`) | `python3 -I tools/audit/seat/selftest_wiring.py --check` | `0` | `184 self-testing, 184 wired, 0 unwired`; `5 control(s) that need a run line, 0 without one`; `0 index gap(s)` | `logs/selftest_wiring.log` |
| `selftest_wiring` (`--self-test`) | `python3 -I tools/audit/seat/selftest_wiring.py --self-test` | `0` | `selftest_wiring self-test: 51 checks, 0 failed` | `logs/selftest_wiring.log` |
| `selftest_scope` (`select`) | `python3 -I tools/ci/selftest_scope.py select --base b1664ef07e3fa44f15db86339a46a1a063e71bfd` | `0` | `MODE: FULL -- every step runs (a gate file changed: ['tools/ci/selftest_closures.json'])` (145 steps) | `logs/selftest_scope.log` |
| `selftest_scope` (`static`) | `python3 -I tools/ci/selftest_scope.py static` | `0` | `selftest_scope static: 145 gated step(s), 0 problem(s)` | `logs/selftest_scope.log` |
| `selftest_scope` (`grows`) | `python3 -I tools/ci/selftest_scope.py grows --old <merge-base:tools/ci/selftest_closures.json> --new tools/ci/selftest_closures.json` | `0` | `selftest_scope grows: 0 read(s) of the old table the new one drops` | `logs/selftest_scope.log` |
| `selftest_scope` (`precheck`) | `python3 -I tools/ci/selftest_scope.py precheck --base b1664ef07e3fa44f15db86339a46a1a063e71bfd` | `0` | `selftest_scope precheck: the diff changes no gated step's own script` | `logs/selftest_scope.log` |
| `selftest_scope` (`--self-test`) | `python3 -I tools/ci/selftest_scope.py --self-test` | `0` | `selftest_scope self-test: 188 checks, 0 failed` | `logs/selftest_scope.log` |
| `selftest_scope_mutants` (`--self-test`) | `sh tools/ci/selftest_scope_mutants.sh --self-test` | `0` | `59` mutants, `SELFTEST-SCOPE MUTANTS: every mutant refused` | `logs/selftest_scope_mutants.log` |
| `selftest_absorb` (`--self-test`) | `python3 -I tools/audit/seat/selftest_absorb.py --self-test` | `0` | `selftest_absorb self-test: 117 checks, 0 failed` | `logs/selftest_absorb.log` |
| `selftest_mutants` (`--self-test`) | `python3 -I tools/audit/seat/selftest_mutants.py --self-test` | `0` | `selftest_mutants self-test: 103 checks, 0 failed` | `logs/selftest_mutants.log` |
| `ci_predict` (`--self-test`) | `python3 -I tools/pr/ci_predict.py --self-test` | `0` | `ci_predict self-test: 0 failed` (178 `ok` lines, 0 `FAIL`) | `logs/ci_predict.log` |
| `prelude` (`--self-test`) | `python3 -I tools/ci/prelude.py --self-test` | `0` | `prelude self-test: 181 checks, 0 failed` | `logs/prelude.log` |

- Totals: 877 checks/mutants (`51 + 188 + 59 + 117 + 103 + 178 + 181`), `0` failed, all exit codes `0`.
