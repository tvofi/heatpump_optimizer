Fix review: changes needed 9a5c29e58e436c1702d91cca118df9f8e354b911

Base: main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. "Before" below is 78d4d388f6d^1 (2ac50c3b08). One 4-core Linux box, OPENBLAS_CORETYPE=Haswell.
The code revert is sound. The branch is not mergeable yet: three gate scripts are red at this head, two of them by paperwork the revert owes in tests/, the third by a coverage floor that needs a decision.

| script at this head | result |
|---|---|
| tests/optimality.py | RED, 2 of 116 (main: 116 pass; before: 116 pass) |
| tests/env_drift.py --all against main | RED, 2 unclaimed drifts |
| tests/stress.py against main | RED, 7 of 140 |
| tests/features_plan.py | green, 702 (main: the two :11163 checks fail) |
| tests/guard_pins.py | green, 1029 |
| tests/doc_claims.py | green, 494 |

## Findings, worst first

1. tests/optimality.py:763 (`_CERT_CLAIMS`): the revert reopens the two gaps #5026 closed and does not restore their claims. #5026 deleted both entries because its continuation closed them.
   - `dhw|two|winter_moderate|winter_cold`: 0.9953 % (re-polish 0.4210 %), bar 0.1 %.
   - `dhw|two|winter_extreme|winter_cold`: 0.3707 % (re-polish 0.1518 %), bar 0.1 %.
   - See: `PYTHONPATH=tests:tests/hastub python3 tests/optimality.py`.
   - Fix, verified: harness/restore-claims.patch puts the two entries back word for word; all 116 checks then pass.
   Carry: #5026

2. tests/golden/claimed_drift.txt: two fixtures move against main with no claim, `valve_storage_flat_prices` (834 leaves) and `valve_storage_small_tank` (648 leaves). Ten more move that are declared may-drift.
   - See: `python3 tests/env_drift.py --all 5f85c2f1743fcf3e5db7ce83e10010721040c5d1`.
   - Both also move against the state before #5026 (as does one judged leaf of `valve_upper_direct_slab`), so "back to the old plans" is not a sufficient reason in the claim. I did not isolate whether the start anchor or another part of #5026 moves them.
   Carry: #5026

3. tests/stress.py cannot pass against main as the branch stands. Six of the seven failures follow from this diff:
   - Coverage: 18 of 54 scenarios are re-planned, so 36 are judged against a floor of 40; and 14 of 20 families against a floor of 15, in three checks.
   - Production calls: two checks (cold and warm) read more calls than the work counts vouch for. The totals fall, e.g. shoulder/cycle 2348017 against 3296265 (0.712x, vouched 0.669x).
   - The coverage failures remain against the state before #5026 (15 re-planned, 39 judged); the two production-call failures do not. So this is not a pure return to the old plans.
   - tests/stress.py has no environment switch for the floor. It asks for the pull request body to say how many plans moved and why; the code route is `coverage_floor_override` in the stress budget, which must cite a ruling. Which of the two applies is for the orchestrator or the owner.
   - The seventh, `light_new/winter` over its own cost budget, is not this branch: objective 32.249281 and 78890 work units are identical on main, before and head, and all three trees read over budget here (harness/light.txt).
   Carry: #5026

## The five questions

**1. True revert?** Yes for the search, with these differences left against the state before #5026:
- `_start_anchor` and its two uses are gone (question 2). This is the only one that changes the search.
- `len(moved) > 1` is dropped in `_with_continuation`. Equivalent: `lockstep.batch_scores` batches only when more than one distinct point is missing.
- `_deferred_energy_cost` loses the small-buffer special case. That is #5026's wanted part; it changes the settlement, not the search.
- Shorter docstrings, joined constants, reflowed calls.
I found nothing else lost in optimizer.py, from #5026 or from another merge.

**2. `_start_anchor`.**
- Added by eacf481480 (24 December, ADR-R12-052). Removed first by 444cffeedb (25 December, R12-SIMPLIFY-P08).
- Brought back on #5026's line by the merge 1402e9aa2a (29 December, Batch Q-AG into Batch I-2). d0ec43bfd3, which the commit message names, already had it from its parent.
- Main itself never lost it: it arrived with #4952 (9021428bab) and stayed until now. So this branch removes it from the shipped product for the first time, together with the old continuation; that pair has not shipped before.
- Nothing calls it. It kept the plan independent of where the two-floor reference opens (ADR-R12-052); #5026's new check asks for the opposite, that starts open on the booked reference.
- Is the removal safe with the OLD continuation? The round-12 judge measured it there: inside the null on all rows. I measured it again over 30 paired price draws with hot water (harness/draws.txt), head against head plus anchor, mean objective change per cell: two-floor combi -0.32, +0.05, -0.30 %; two floors +0.03, 0.00 %. Single draws reach -1.77 and +0.17 %; hot-water breach never rises. No systematic loss.

**3. What gets worse than on main.** 66 solves a tree, 24 h at 15 min (harness/matrix.txt). Objective in %, money in SEK a day after settlement, comfort in kelvin-hours under the floor summed over zones. "Worse" counts cells above 0.1 %.

| house | cells worse | objective mean / worst | money mean | comfort mean |
|---|---|---|---|---|
| one floor, with and without hot water | 0 of 6 | 0 / 0 | 0 | 0 |
| one-floor combi | 0 of 5 | 0 / 0 | 0 | 0 |
| two floors, no hot water | 0 of 10 | +0.03 / +0.09 | +0.03 | +0.01 |
| two floors, hot water | 8 of 10 | +0.48 / +1.34 | +0.30 | -0.02 |
| two-floor combi | 2 of 5 (1 better) | +0.28 / +1.61 | +0.60 | 0 |
| direct slab, no hot water | 0 of 5 | +0.01 / +0.04 | +0.04 | -0.02 |
| direct slab, hot water | 4 of 5 | +0.37 / +0.89 | +0.05 | -0.13 |
| two zone groups, no hot water | 5 of 5 | +1.04 / +1.83 | +0.33 | -0.67 |
| two zone groups, hot water | 1 of 5 | 0.00 / +0.11 | -0.17 | -0.02 |
| three zone groups, no hot water | 5 of 5 | +0.54 / +0.67 | +0.23 | -0.16 |
| three zone groups, hot water | 0 of 5 (3 better) | -0.17 / +0.04 | +0.04 | +0.04 |

- Hot water: the breach cost is unchanged in every cell. The lowest tank temperature moves only on two-floor combi (40.00 to 38.57 and 38.59 to 39.83 C).
- Largest money loss: two-floor combi, extreme prices, +6.32 SEK. That is one unperturbed solve. The same head with the anchor put back reads 0.97 better than main in objective there, yet over six perturbed draws of that day the anchor gives no gain. Read it as basin luck, not as a rate.
- The gap #5026 closed: `dhw|two|winter_extreme|winter_cold`, 0.3707 %, objective 131.357 at head. In the matrix the same day at a 17 C floor is +0.82 % and +1.34 SEK. `winter_moderate` is the larger one: 0.9953 %, +1.34 % in the matrix.
- What the revert buys: the two-floor solves without hot water take about half the time in the matrix. Those times were taken with other runs on the box, so take the evaluation counts from stress.py instead: winter/pv 1496 against 2734, winter/tariff+cycle 1994 against 4806.

**4. Tests.** No check that guarded something still true at this head is loosened, apart from note B. Expected values that changed:
- Continuation width 0.05 to 0.1 K, and with hot water no two-floor move at all instead of half the linear price: the values before #5026, which the code has again.
- Starts handed on: originals plus two becomes the two alone (features.py:72292, guard pins 5 and 4 to 2 and 2): the old continuation replaces the starts.
- `sb_calls` 0 to 1: the old form ranks with the batch scorer again.
- The work-limit check (`_wl_`) and the group check (`_nz_kept`) return as they were before #5026.
- The checks that go tested the shared continuation, its price share, and combi starts moved by it: code that is no longer there.
- features_plan.py:11163 is unchanged. It fails on main, passes here, and fails again when I put the anchor back.

**5. Guard pins and README row.** Pins: 1029 pass. Four mutants of the reverted lines (batch guard, one-zone guard, both returns) each turn guard_pins.py red (harness/mutants.txt). README row: right. #5026 removed `entity_registry_enabled_default` from the button, so it is enabled by default, and it is unavailable without a running collection. The re-rendered light setup-flow figure is legible and complete.

## Notes

A. Note: the commit message names d0ec43bfd3 as the commit that resurrected the anchor; it was the merge 1402e9aa2a.
   Carry: dismissed: wording only, recorded here
B. Note: #5026's check that an exception escaping the continuation leaves the true price behind goes with the revert, while both `finally` resets are still in the code (optimizer.py, `_with_continuation` and `_with_group_continuation`). By reading, no remaining features_plan check drives that path; I ran no mutant for it. The state before #5026 had none either.
   Carry: #5026
C. Note: tests/features_plan.py:13478 still exempts the name `_start_anchor`, which no longer exists.
   Carry: #5026
D. Note: the comment that explained the odd wrapper in `_with_group_continuation` ("its own function, or run_once answers the full price with these descents") is lost. The `_nz_kept` check guards the behaviour, but the line now looks removable.
   Carry: #5026
E. Note: the commit message gives the ftol gap as 2.403 %. Here it is 2.07 % (106.47 against 108.72), main 1.08 %; the bound is 1.03 %, so the check passes either way.
   Carry: dismissed: differs by kernel, check passes
F. Note: tests/structure.py reports two budgets improved and not recorded; it calls neither a violation.
   Carry: #5026
G. Note: docs/how-it-works.md:116 describes "one half-price continuation start". It fits neither main nor this head for two floors, and was the same before #5026.
   Carry: dismissed: predates this branch

## Not covered

- The whole suite, features.py, features_model.py, the mutation table and the red history of the branch (not read in this box).
- The join with handoff/r12-g2-ist-closures; tests/closures.json.
- Other BLAS kernels, closed loop over several days, valve modes other than none and smart write (in the matrix), and price draws for head against main: the table in question 3 is one draw a cell.
- The dark setup-flow figure.
- The harnesses in harness/ are this reviewer's own.
