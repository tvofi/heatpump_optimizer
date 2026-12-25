Fix review: merge 8e5be100040de2f2b2dafbce5ccebe17ddcdb9f8
pending-ci: gate

Round 2, delta review. Group R12-LEDGERED-SURVIVORS part 2. Read: `git diff 24e881b964 8e5be10004`, one line of `tests/features_model.py`. The rest of the first review (`cb53801f29`) stands; nothing re-opened it.

## The earlier finding: resolved

1. `test-copies-formula`, "a faster loss moves the rate by 2 %": the check now compares the learned rate with the value `0.40895077583784073`, no longer with an expression built on `_sm_loss`.
   Carry: dismissed: resolved at this head

   Measured with the reviewer's driver of round 1 (`mut.py`: the script cut at the end of the new section, one mutant per private copy), at both heads:

   | mutant | check at 24e881b9 | check at 8e5be100 |
   |---|---|---|
   | none (comment-only edit) | green | green |
   | the survivor, `dhw_learning.py` CONST f91e5d03 (`DHW_COOLING_ALPHA_UP = 0.04`) | red, 0.417902 | red, 0.417902 |
   | `DHW_COOLING_REFERENCE_DELTA` x 1.5 | **green** | **red**, 0.417426 |
   | loss linear in place of logarithmic | red | red, 0.408667 |
   | the rising branch reads `DHW_COOLING_ALPHA_DOWN` | red | red, 0.511885 |

   The third row is the block's own measurement, and it flips. The value is right by hand: 0.98 x 0.4 + 0.02 x ln(30/29) x 25, with 25 K the reference difference of `const.py` (45 less 20).
   The ledger's instrument agrees on the whole script: `mutation_table.py --anchor '<f91e5d03>' --scripts tests/features_model.py` reads 1 reproduced, 0 not reproduced, rc 0.
   `_sm_loss` stays in `_sm_at` alone, where it searches for an input on a bound, as the first verdict allowed.

## Head merged with main

`tests/mutation_table.py --scope changed --base origin/main`, run whole on a local merge of the head into main `381da76e` (v11.1.1; the merge is clean, no path conflicts): rc 0, `MUTATION TABLE PASSED`, 0 survivors of 8 evaluated. Its ratchet half reads 328 unpinned sites against 474 at main, "the ledger agrees with the deterministic inventory". Every baseline it finished was green and every null control survived. This closes note 2 of round 1.
On that merge `tests/features_model.py` run whole is rc 0 and `features_freeze.py --check` is rc 0; on the head alone `tests/features_model.py` is rc 0.

## Note, not blocking

2. Note: stale-body: the body's `## Head` section still names 24e881b9, and says the head contains main's tip; main has moved to 381da76e since. Name the reviewed head before the batch joins.
   Carry: R12-LEDGERED-SURVIVORS

## Not done here

The red history was not read in this box. No review packet was dispatched, so its closing self-audit was not run. The delta touches no production line, budget, ledger row, golden, claim, closure or version file, so the contract's other steps have no new object.
