Fix review: blocked 44b614ca703cf10c3243c7a89ca3a541f2c69fce tests: tests/entities.py is red at the head, and merged into main ab7f45c2ad it turns five of main's checks red
pending-ci: gate

Round 1. Head measured: 44b614ca703cf10c3243c7a89ca3a541f2c69fce, base 381da76e7e8f303993c2fafa6b79775b8ae1e422, main ab7f45c2ad693af71ac60614e56cfc76a5e91581.

**The production change is sound as measured: no removed rule needs to come back.** Both blockers are in tests. The next round is the delta that repairs them.

## Blockers

### B1. The branch breaks the features freeze: tests/entities.py fails 2 of 3356 checks at the head

Refusal, same text in both checks: `seam: tests/features_inputs.py holds span 'R12-SEAM-inputs-freshness: every live input passes InputReader, and a lost one reads missing', whose home is tests/features_plan.py`.

`features_freeze.tree_refusals` on each tree: base 0, main 0, head 1, merged 1. So the branch causes it. The 68 added lines of fee-interval, scenario-row and series-reader checks sit inside that older span. Taking them out gives 0 refusals; giving them a section of their own in the same script leaves 1, with home `tests/features_plan.py`.

Repair: move the added checks to a section of their own in `tests/features_plan.py`. Do not pin the span in the manifest to get past the rule. The body's "all green" for the scoped gate does not hold for this head.

Carry: R12-SIMPLIFY-P07

### B2. The text merges cleanly into main, the tests do not

`git merge-tree --write-tree origin/main <head>` exits 0, with the ledger driver resolving `tests/structure_budgets.json`. This is therefore no conflict block and no block for being behind main: the merged tree was built and its scripts were run. Main alone passes all 1320 surface and all 48 cycle checks; the merged tree fails 4 and 1. Batch D's first part pinned the rules this branch removes:

| script | check | why it fails merged |
|---|---|---|
| features_cycle.py | a fee from an entity is unknown while the entity says nothing | calls the removed `coordinator._current_grid_fee_value` |
| features_surface.py | a part is priced at its own mean with the fee on top | expects one stretch without a surplus; there is now one per piece |
| features_surface.py | a mean is weighed by the hours; equal values are the mean themselves, over no time too | `_mean_of([0.1, 0.1], [0.0, 0.0])` raises ZeroDivisionError |
| features_surface.py | a price holds from its own quarter's start until the next | expects 0.285 h to the last bit, gets 0.28500000000000003 |
| features_surface.py | an interval's paid price is its parts' by the hours | builds `SettledPart` without `pieces`, now a required field |

Repair: merge main and move these pins to the rule that stays, keeping what each protects (an unreadable fee is unknown; an unknown part has no paid price). The zero-hours row needs a decision in the body: the case cannot be reached today, because `pairs_interval` admits only 0.05 h and more before both `interval_parts` calls. So the pin can go with that reason; no guard needs to be added.

Carry: R12-SIMPLIFY-P07

## Notes

N1. The judge asked for one answer when the fee entity cannot be read. The shown price is still empty while the plan runs on the fixed part. That is what main does, the body says so, and it marks the choice as pending owner confirmation. No setup gets worse.
Carry: R12-SIMPLIFY-P07

N2. L-FUEL stays in, against the judge's MERGE. Confirmed: with the two older marks not written, 4 surface checks fail, two of them on a month's label or row once its source is removed from the settings (the body says two D12 checks). Keeping them is right.
Carry: dismissed: the rows decide the label of a booked month

N3. `interval_fee` with an end before its start is no longer guarded. The only caller with an end is `price_steps`, whose ends always follow their starts.
Carry: dismissed: not reachable from any caller

N4. `fee_vector` over 192 steps, base to head on a loaded box: two rules 2.81 to 7.25 ms, nine rules 12.43 to 13.10 ms. Same direction as the body's figures.
Carry: dismissed: small beside one solve

## Each removed rule

| group | judged | measured |
|---|---|---|
| M35 walk over minutes | sound; the ends weigh by overlap as the judge required | 18000 comparisons, none over 1e-9: max 1.61e-15 at head, 4.83e-13 at base |
| M36 settled_fee | sound | a constant fee returns itself |
| M26 test for a number | sound; both callers pass finite floats | read |
| M55 one judgement of scenario rows | sound; the one changed result is disclosed | features_inputs.py |
| M57 snapshot_price | sound; absent is no fee, unreadable books nothing | mutants below |
| L-EXACT rounding arms | sound; the test for no value stays | 21808 booked values, max relative 1.5e-15, no label changed |
| a4 r35 to r37 | sound, see N1 | mutants below |

No threshold, gate or branch was added for a single case.

## Null control and combination matrix

- Plan input, 1536 steps per fee mode: none, fixed, entity and unreadable entity are the same bits; rules differ on 46 steps by at most 5.0e-16. Nothing further reaches a plan, so no row can get worse and a plant replay has nothing to measure.
- `env_drift.py --all` against the base: 57 scenarios, no unclaimed drift, no stale fixture. Claim files untouched.
- `generality_matrix.py`: 73 of 73 at both ends.
- My own harness (reviewer's, not the finder's): 240 intervals at half-second ends in each of six zones, among them Lord Howe's half-hour clock change, against brute counting: max 5.0e-16 at head, 9.0e-14 at base.

The judge's own `fee.py` calls `FeeRule.coverage`, which is gone, so it cannot run at the head. I used the fixer's `proof.py`, which counts seconds independently of both trees, beside my own harness.

## Mutation proof

Eight mutants of mine, all killed: overlap weight, minute range, plan fallback, unreadable read as zero and absent fee key (features_inputs.py or guard_pins.py), unknown mean (guard_pins.py), unpriced scenario (features_inputs.py), unknown fee in the backfill (features_surface.py).

## Other checks

- Head, run whole: features, surface, plan, cycle, inputs, guard_pins, doc_claims, structure, class_ratchet, comment_ratchet pass; entities fails (B1).
- Merged: features, plan, inputs, guard_pins, doc_claims, structure and class_ratchet pass; features_cycle and features_surface fail (B2); entities fails the same two checks as B1 and no other.
- VERSION, the manifest version and the release notes are untouched. Architecture score: dS +0.0000 NULL, as the body says.
- No pull request exists, so no CI run was read.

## The head moved during this review

handoff/r12-simplify-p07 is now at 01919f1c4fa74a330e47b730636ef557b10db859, a descendant holding main ab7f45c2ad and three test commits. This verdict names 44b614ca only and is no verdict on that head.

- Survives: every production figure above. The production patch is the same (`git patch-id` 9c97ea70df7f at both heads).
- Taken anew there: the freeze rule gives 0 refusals; features_cycle (48), features_surface (1320), features_inputs (289) and guard_pins (658) pass. So the measurements behind B1 and B2 no longer fail.
- Read there: the changed pins in features_cycle and features_surface still hold an unreadable fee as unknown and an unknown part as unpaid. The zero-hours row is gone; its reason belongs in the body.
- Not run there: entities, features, features_plan and my mutants. Those are for the delta review.
