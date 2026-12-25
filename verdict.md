Fix review: merge 4bdbb6b450cd75cd9cb71067c90e8c2675adc2f9
pending-ci: gate

The change from 21796090 (verdict: probe/pre-batch-tools-21796090-local) to this head. Four merges and two small commits. Each merged part has its own `merge` verdict at exactly the sha merged: batch D1 32ae616b, selftest-seat 7e9b1872, scan-coverage fedb7f04, ledgered survivors part 1 f4eb135a. Judged here is only the join. By reading and two static checks; no suite, no self-test and no ratchet was run by the reviewer.

## The hand edits

Every merge was made again with git and compared with the real one. Two hold hand edits, in six files; the other two are git's own result with the repository's merge drivers.

- `tests/entities.py`: the learner registry takes D1's renamed `_reanchor_heat_loss` and the batch's fuller guard list for `_record_accuracy`. Checked against the joined package: all 332 registry rows name a function that exists, and every guard text stands in its function.
- `tests/plants.py`: the import holds both sides' names; `tests/harness.py` defines both.
- `tests/features_frozen_budgets.json`: 105945, the exact length of the joined `tests/features.py`. Main has 106168.
- `r10_deeplink_mutants.py` and `r10_roster_sync_mutants.py`: exit codes and self-test of selftest-seat, selector and restore guard of scan-coverage. Both faults that the scan-coverage review found in the plain resolution are cured: the selector's exit code is kept as a number, so the row for an unknown name reads 2, and the guard is replaced by a stand-in during the self-test, so it answers in a modified tree. A new check pins that the guard is armed over every planted file, and only before a plant. The guard is armed after the unplanted run and before the first plant.
- `r10_seat_selftests_mutants.py`: byte-equal to the reviewed file of scan-coverage. The refusal that was dropped is the one `mutant_guard.select` makes.

## The workflow steps

`governance.yml` gains three steps and `nightly.yml` one, all as reviewed in selftest-seat. There is one `mutant_guard.py --self-test` step, as ruled.

## The two commits

- `scopes.json`: `tools/release/**` moves from D5 seat s10 to s5. Both seats carry the same four steps, so nothing leaves the examined set.
- `inherited_excess_loc` 767 to 768 is no raise: main has 810, and D1 at its reviewed head has 768. The integration at this head equals D1's but for one comment. The merge driver added the two parts' differences, 811 to 810 and 810 to 768, to a common base of 811 and got 767; selftest-seat's 810 was the measured value of main, not a saving of its own. The author reports 768 as measured; I did not run the measurement. No other structure row differs from D1's.

The head merges with main at the v11.1.1 stamp without a conflict.

## Findings

1. Note: closures-rerecord: `tools/ci/selftest_closures.json` still holds the reads of `mutant-driver-anchors` from before the join. Both drivers import `dev/audit/harnesses/mutant_guard.py` now, and the entry does not name it, so a later change of the guard alone would not start that step. `dev-controls` was recorded before the guard's self-test grew. The scan-coverage review asked for both to be recorded again. It does not turn this pull request red, because the changed workflow runs every step, and main's drift step repairs a missing read by its own bot. Better recorded with the closures that are ordered.
   Carry: R12-GOV-scan-coverage
2. Note: body-exactness: the body says that `ledger-growth` refuses "without a way round it". The code has two limits: a renamed policy file keeps its entry at the same or a smaller count, and with no merge base readable the check is skipped with a line. The owner approves on this text, so it should name both.
   Carry: dismissed: a sentence of the body, for its author

## Not run

- `tests/entities.py`, `tests/features.py`, the other suites, the instruments' self-tests (the two joined drivers' among them), `structure.py`, `class_ratchet.py`, `check_scopes.py`, and the recording of the closures at this head. The set of boxes is ordered.
- At 21796090 `tests/entities.py` passed whole, 3398 checks; the `features.py` and self-test boxes there were stopped and decide nothing.
- The 11092 inert reads from 99585f95 stay open until the closures box at this head is green.
  Carry: R12-CLASS-CLOSE-GOV

## Owner approval

The working-rule changes are those of the earlier verdict; this join changes none of them. They need the owner's approving review.
Carry: dismissed: a condition of the merge, not of the code
