PR: #4958
Head: 6b73fcb2e20dc88a1a3705f803138b2d07da1545
Status: FAIL
Checks: structure, closure-no-copies, guard-pins, features-model, features-plan, mutation-table-changed
Gate-Status: FAIL
Mutation-Check: python3 tests/mutation_table.py --base b1664ef07e3fa44f15db86339a46a1a063e71bfd FAIL

## Stand-In Scoped CI Receipt (`r12-post1500-w3-ci-4958-6b73fcb2`)

- Ref: `refs/heads/handoff/r12-pr4958-on-d2`
- Tested Head: `6b73fcb2e20dc88a1a3705f803138b2d07da1545` (parent: `f4c07fb250762703b5b09394260e68f88b897045`)
- Manifest Typo Note: `queue/r12-post1500-w3-ci-4958-6b73fcb2.json` listed non-existent head `6b73fcb2e20dd33dc56b4d2a3d9f1622e72c8a28` and non-existent ref `refs/heads/fix/r12-seam-solver-step-extract`; executed against the actual PR #4958 D2-rebased commit `6b73fcb2e20dc88a1a3705f803138b2d07da1545` on `refs/heads/handoff/r12-pr4958-on-d2`.
- Merge-Base (`git merge-base origin/main HEAD`): `b1664ef07e3fa44f15db86339a46a1a063e71bfd`
- Environment: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`
- Verdict: `FAIL` (5 of 6 checks passed; `tests/mutation_table.py --scope changed --base b1664ef07e3fa44f15db86339a46a1a063e71bfd --max 0` exited 1)

## Results

| # | Command | Exit | Summary | Log |
|---|---|---|---|---|
| 1 | `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` (18/18 budgets ok, 115 counting rules hold) | `logs/1_structure.log` |
| 2 | `python3 tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` | `logs/2_closure.log` |
| 3 | `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | 0 | `ALL 668 GUARD PIN CHECKS PASSED` | `logs/3_guard_pins.log` |
| 4 | `PYTHONPATH=tests/hastub python3 tests/features_model.py` | 0 | `ALL 768 FEATURE CHECKS (MODEL SEAM) PASSED` (incl. `ALL 38 PHYSICS METAMORPHIC ORACLES PASSED`) | `logs/4_features_model.log` |
| 5 | `PYTHONPATH=tests/hastub python3 tests/features_plan.py` | 0 | `ALL 663 FEATURE CHECKS (PLAN SEAM) PASSED` | `logs/5_features_plan.log` |
| 6 | `python3 tests/mutation_table.py --scope changed --base b1664ef07e3fa44f15db86339a46a1a063e71bfd --max 0` | 1 | `MUTATION TABLE REFUSED -- 544 unpinned site(s) against 247 at the ratchet base b1664ef07e3fa44f15db86339a46a1a063e71bfd, 529 of them added by this diff.` | `logs/6_mutation_table.log` |

## Mutation Failure Context

`6b73fcb2e20dc88a1a3705f803138b2d07da1545` is stacked on `f4c07fb250762703b5b09394260e68f88b897045` (`handoff/r12-pr4952-r9f`), which has not yet merged to `origin/main`. Running `mutation_table.py --scope changed` against `$(git merge-base origin/main HEAD)` (`b1664ef07e3fa44f15db86339a46a1a063e71bfd`) therefore evaluates the combined unmerged D2 stack diff rather than PR #4958's own delta over `f4c07fb250762703b5b09394260e68f88b897045`, yielding 544 unpinned sites vs 247 at the ratchet base.
