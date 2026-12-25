Group R12-OUTSIDE-REPORT-LEARN-WHY, part 1. Reported by an outside user.

**Learning freeze.** A power-switch write held back by the minimum run or pause froze every learner until two plan intervals after the last held attempt, although the write often lands minutes later. Now a learner is frozen for every cycle interval the hold overlaps, from the first held attempt until the write lands or dies, and for none after it. The frost hold's "the held pump may have run" freeze used the same span function and the same reasoning, so it follows the same rule. `freeze_span` is deleted.

**One sensor as both returns.** A repair notice (`return_sensor_shared`, all languages, listed in the README) when the pump return and the floor loop return name one entity on a plant with a buffer store, a throttling mixing valve or hot water. A repair notice because that is how the integration already reports a stored-configuration fault (`setpoint_check`); no new mechanism, never a refusal.

## Head

a9b977959cc3f3bc0fd3e84bb45ed77583ac1aa1, on batch D1 (32ae616b) merged with main at 381da76e. `origin/main` moved to ab7f45c2 during the work; `git merge-tree` against it is clean.

## Rules and constants added

- `IntervalMark` (`arbiter_record.py`): two booleans, "the open interval" and "the one just closed", rolled once per cycle by `supply_hold.cycle_pass` before any learner asks. Without it a freeze needs a duration, which is what over-froze.
- A hold still open when the cycle rolls is carried into the new interval (`held.supply_held`). Without it a write held across a replan would free the interval it lands in.
- The return-sensor notice condition: same entity, and (throttling valve, or buffer volume at least `BUFFER_STORE_MIN_VOLUME`, or hot water on). Each puts water between the pump and the floor. No new constant.
- No new setting, no per-learner exception.

## Look-back of each learner

A sample may only be folded if no interval it spans had a held write.

| learner | baseline its sample is differenced against | spans |
|---|---|---|
| house heat loss, splits, solar aperture, internal gains | `_last_house_sample`, replaced every cycle, frozen or not | one cycle interval |
| buffer cooling | `_last_buffer_temp_sample`, replaced every cycle | one |
| DHW standby, usage, draws | `last_temp_sample`, replaced before the freeze check; falls held back were each admitted by their own interval's freeze | one |
| accuracy pairing, draw range, defrost | `_pending_prediction`, replaced every cycle | one |
| measured COP rows | each row passed its own interval's freeze before it was held | one per row |
| heat-counter span | longer than one cycle; spoiled by any cycle whose verdict was frozen, so an exact per-interval verdict spoils it for a hold anywhere in it | the span |
| lead-prediction scores | a prediction filed hours earlier, scored against the room now | **can reach over a hold. Not covered, before or after**: the old rule caught it only when scored within two intervals of the hold, the new one within the interval in force |

Restart during a hold: the marks are in memory, as every baseline above is, so no sample after a restart reaches back over the hold. A switch that never follows: the write lands, the hold ends, nothing further is frozen. A fault hold that leaves an OFF also sets `supply_held`, so its intervals are now marked too (a fault already freezes through the pump signals).

## Combination matrix

Freeze: it reads only whether a write was held or a held pump ran, so it does not depend on zones, emitters, valves, stores, heat sources, heating or cooling, or any optional sensor. Rows that differ are the actuators: with no power switch no write is ever held and nothing is marked (unchanged from before); a `climate` or `input_boolean` target is held like a switch (existing checks).

Notice, one row each in `tests/features_inputs.py`:

| plant | pump and floor return the same entity | notice |
|---|---|---|
| direct floor, one zone, no hot water | yes | silent |
| direct floor, two zones | yes | silent |
| buffer store | yes | warned |
| mixing valve | yes | warned |
| hot water | yes | warned |
| store, valve and hot water, two sensors | no | silent |
| no floor loop return | — | silent |
| neither return | — | silent |

Zones, emitter kind, heat sources, cooling and wood stay out of the condition: none of them alone puts water between the pump and the floor loops. A plant whose hot water goes through a diverter while the pump feeds the floor directly is warned; the text says it may then ignore it.

**No worse setup.** Neither change touches the solver, a plan input or the plant model. Without a held write every learner sees what it saw before, and without a shared return no notice exists; the golden run in drift mode passed with no claim. What the freeze change can move is which samples after a hold are learned: intervals that ran as commanded. No independent-plant cost run with held writes was made.

## Other changes a reviewer should see

- Diagnostics: the frost hold's `learners_frozen_until` is replaced by `learners_frozen` and `last_held_run`.
- `EntryConfig` gains the two return slots; a comment there is shortened to pay the class-size ratchet.
- `tests/features.py` loses its old two-interval checks, the new ones live in the seam scripts, and `tests/features_frozen_budgets.json` `lines` is recorded down.

## Mutation proof

`mutant_run.py --probe --diff 78bdf57886...HEAD`, each green on the head and on an inert edit:

- `PROOF held-write-unmarked`, `open-hold-not-carried`, `held-mark-never-rolled`, `frost-mark-never-rolled`: killed by `tests/features_actuation.py`
- `PROOF frost-run-unmarked`: killed by `tests/features_surface.py`
- `PROOF valve-ignored`, `store-ignored`, `dhw-ignored`, `same-entity-ignored`: killed by `tests/features_inputs.py`

The failing test came first: before the fix the 14:17 to 14:25 hold froze the 15:17 replan in three of its rows.

## Null control

The same day with no held write reads no freeze at any replan, on the base and on this head. The freeze verdict is the only thing the learners read from the gate, so their samples are identical.

## Figures

- architecture score, `python3 tools/audit/archscore/score.py --diff 78bdf57886 HEAD`
- structure ratchet, `python3 tests/structure.py`
- frozen feature-test line count, `python3 dev/audit/harnesses/features_freeze.py --check`

## Architecture score

`Architecture score: dS +0.0000 NULL` from 78bdf57886.

## Red checks

`mutation`: predicted red on the added sites below, which carry no pin yet. The cheaper detector is the prediction that named them (`tools/pr/ci_predict.py`, run by `prepr.sh`); `mutation-autofix` pins them on the PR. The eight pins whose lines this diff deletes are removed. The red history of earlier commits was not read in this box.
- `tests / mutation` at a9b977959cc3: red by construction on the 4 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

- `custom_components/heatpump_optimizer/frost_hold.py:172 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/frost_hold.py:180 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:123 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/setpoint_check.py:133 CMP_BOUND`: pinned by `mutation-autofix`; its killing check is the boundary row in `tests/features_inputs.py`

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
