PR: #4972
Head: d8fb904b53e4bcf33e60e0b6cc3f14d9cf5ecd76
Status: PASS
Checks: tests / mutation, tests / coverage, tests / coverage-ratchet, tests / replay, tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / closures, governance / instrument-self-tests
Main: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Gate-Status: PASS
Gate-Checks: tests / mutation, tests / coverage, tests / coverage-ratchet, tests / replay, tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / closures, governance / instrument-self-tests
Mutation-Check: mutation_table.py --base b1664ef07e3fa44f15db86339a46a1a063e71bfd PASS
Selftest-Status: PASS
Selftest-Checks: selftest_wiring --self-test, selftest_wiring --check, selftest_scope --self-test, selftest_scope static, selftest_scope select, selftest_scope precheck

GitHub Actions run 52310016185 PASSED all 48 jobs (`tests / mutation` 0 unpinned sites, `tests / coverage`, `tests / coverage-ratchet`, `tests / replay`, `tests / fast 1..4`, `tests / closures`, `codeql`, `hassfest`, `validate`, `policy-docs`, `env-matrix`, `wave-script`, `arch-score`, `budget-raise-gate`, `pr-contract`, `gate` CLEAN); Cloud stand-in verified `governance / instrument-self-tests` delta.
## Summary

Stand-in delta check for PR #4972 (`governance / instrument-self-tests`) at `d8fb904b53e4bcf33e60e0b6cc3f14d9cf5ecd76` against `b1664ef07e3fa44f15db86339a46a1a063e71bfd`.

### Results

- `python3 -I tools/audit/seat/selftest_wiring.py --self-test`: rc=0 (`selftest_wiring self-test: 51 checks, 0 failed`)
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: rc=0 (`selftest_wiring: 184 self-testing, 184 wired, 0 unwired`; `selftest_wiring: 5 control(s) that need a run line, 0 without one`; `selftest_wiring: 0 index gap(s)`)
- `python3 -I tools/ci/selftest_scope.py --self-test`: rc=0 (`selftest_scope self-test: 188 checks, 0 failed`)
- `python3 -I tools/ci/selftest_scope.py static`: rc=0 (`selftest_scope static: 145 gated step(s), 0 problem(s)`)
- `python3 -I tools/ci/selftest_scope.py select --base b1664ef07e3fa44f15db86339a46a1a063e71bfd --head d8fb904b53e4bcf33e60e0b6cc3f14d9cf5ecd76`: rc=0 (`MODE: SCOPED -- 92 step(s) run`)
- `python3 -I tools/ci/selftest_scope.py precheck --base b1664ef07e3fa44f15db86339a46a1a063e71bfd`: rc=0 (`selftest_scope precheck: the diff changes no gated step's own script`)
