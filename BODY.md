Group R12-OUTSIDE-REPORT-LEARN-WHY, part 1. Reported by an outside user.

**Learning freeze.** A power-switch write held back by the minimum run or pause froze every learner until two plan intervals after the last held attempt, although the write often lands minutes later. Now a learner's sample is refused where a held write overlaps it, from the first held attempt until the write lands or dies, and never after it.

**One general rule.** The freeze is judged by when the learner's own sample opened, not by a count of cycles. Each way the pump runs other than commanded (an early cut, a held write, a run the frost hold kept on) keeps one instant: the last time it did. A sample that opened at or before that instant is refused. One comparison (`drift.departed`) serves every learner and all three ways, so a missed reading, a failed solve, a failed cycle and a prediction filed hours ago are the same case.

**One sensor as both returns.** A repair notice (`return_sensor_shared`, all languages, listed in the README) when the pump return and the floor loop return name one entity on a plant with a buffer store or a throttling mixing valve. Never a refusal. Hot water alone no longer raises it: on a direct floor plant the tank takes the pump's water in turns and one sensor is right.

## Head

a31ceba5b731e121c7322976317357964c9d0419, merge base with main 381da76e. `git merge-tree` against `origin/main` 659aa761 is clean, so main is not merged in. The branch also carries batch D1 (32ae616b), which main has since taken by its own merge; the branch's own diff is `git diff 78bdf57886 HEAD`.

## What the block asked, point by point

| point of the verdict on a9b97795 | repair | test (`tests/features_model.py`, "Each learner's look-back is its own sample's start") |
|---|---|---|
| buffer cooling folds over a held write after one unread cycle | asks from its own baseline's time | four rows: sensor read or unread for one cycle, with and without a hold |
| hot-water standby, the same | the same, for the standby rate, the usage hours and the draws | the same four rows, and the start each ask states |
| a lead prediction filed before a hold is scored after it | each prediction is a sample opened when it was filed; one a hold falls in is dropped at scoring | room and tank, each with its null; a hold that ended before the filing |
| `_pending_prediction` standing through a failed solve | every ask of the accuracy pass states that prediction's time | paired 0 with a hold, 1 without |
| an error between the cycle pass and the learners | an ask with no baseline of its own is judged from the opening of the interval the fabric learners last closed, which moves only when they run | a failed cycle between two closes |
| the frost hold's `ran_in`, and the early cut's two-cycle mark | both keep the instant and use the same comparison | each asked on both sides of its instant |
| found on the way: a system-identification experiment skips its step when a solve fails | asks from its last recorded sample | a hold since that sample, and its null |
| note 1, the notice on a direct floor plant with hot water | the hot-water condition is dropped, the text and docstring corrected | the matrix row below |

The reviewer's own harness (verdict appendix, unchanged), on this head: the two bold rows now read `frozen_at_60='supply_held'`, samples 0 to 0; all four null rows read as on both earlier trees; the "held write, no missed reading" rows still learn minutes 30 to 60 (0 to 1).

## Rules and constants added

- `drift.departed(marks, since)`: refused if a mark's instant is not before the sample's start. Without it a freeze needs a duration or a count of cycles, which over-froze and then missed a longer sample. An unknown start is refused.
- `frost_hold.departures`: the three marks in the order the learners report them. Without it each learner would list them.
- `ArbiterState.held_at`, `CutoffState.cut_end`, `FrostRecord.ran_at`: the instants. While a hold or a cut is on, the instant is now.
- `ArbiterState.interval_from`: when the interval last closed opened, for an ask with no baseline of its own.
- A refused resume (`early_cutoff.allow_on`) extends the cut, because the pump is still kept off.
- A restart with a power switch configured drops the unscored lead predictions: the instants are in memory, so what held the switch after the last save is unknown. Without a power switch nothing can be held and they stay.
- No new constant, no setting, no exception for any learner. Removed: `IntervalMark`, both `freeze_reason` functions, `interval_cut`.

## Look-back of each learner

| learner | its sample opens at | asks from |
|---|---|---|
| house heat loss, splits, solar aperture, internal gains, room-source coefficient, measured COP | the fabric interval last closed | that opening |
| heat-counter span | several closed intervals | every cycle's verdict, each from its own opening; the intervals join with no gap |
| buffer cooling | its last good reading | that time |
| hot-water standby, usage, draws | its last good reading | that time |
| accuracy rows, draw range, ceiling, defrost, flow lift, coupling share | the prediction being settled | that time |
| lead predictions, room and tank | their filing | that time, per prediction |
| experiment | its last recorded sample | that time |
| curve comfort | the last closed interval | that time |
| frequency map, quiet comfort, setpoint override, drift watch | a point reading | the opening of the closed interval |

Not samples of the pump's heat, so not asked: the room source's own decay time, the external-heat detector's rates, the wood tank's anchor (its rate is folded only through an ask above).

## Combination matrix

Freeze, by what the plant has (no row depends on zones, emitters, heat sources, heating or cooling: the rule reads only the three instants and a time):

| plant | behaviour |
|---|---|
| no power switch | nothing can be held, cut or kept on: as before, stored predictions included |
| `switch`, `climate` or `input_boolean` as power switch | held alike (existing checks) |
| frost hold on | a kept-on run freezes the samples it falls in |
| tank sensor, read every cycle, with and without a hold | 1 and 2 folded |
| tank sensor, unread for a cycle, with and without a hold | 0 and 1 folded |
| buffer sensor, read every cycle, with and without a hold | 1 and 2 folded |
| buffer sensor, unread for a cycle, with and without a hold | 0 and 1 folded |
| no tank or no buffer sensor | that learner never runs, as before |

Notice, one row each in `tests/features_inputs.py`:

| plant | pump and floor return the same entity | notice |
|---|---|---|
| direct floor, one zone or two | yes | silent |
| direct floor with hot water | yes | silent |
| buffer store, without and with hot water | yes | warned |
| mixing valve | yes | warned |
| store, valve and hot water, two sensors | no | silent |
| buffer store, no floor loop return, or neither return | n/a | silent |

**No worse setup.** The diff touches no solver, plan input or plant model, so no independent-plant run was made. What it can move is which samples are learned after a hold. **One cost to know:** on an install whose writes are held every day, a 24-hour lead prediction is rarely free of a hold, so the long lead buckets gather evidence more slowly than before. That follows from the rule; the alternative is to score them on intervals the plan did not run.

## Other changes a reviewer should see

- Diagnostics: the frost hold's `learners_frozen_until` is replaced by `last_held_run`; the cut-off's `interval_cut` by `cut_end`.
- `score_lead_predictions` takes a missing reading itself, so the caller no longer tests for one.
- `coordinator._store_admitted` moves to the `core` seam in `tests/seam_map.json`: its one caller, `_fold_flow_lift`, is there.
- `EntryConfig` gains the two return slots.

## Alternatives not taken

Remember the last N cycles' marks: N is a new constant and a long-lead prediction outlives it. Clear each baseline when a write is held: one branch per learner. Keep a list of hold spans: a sample ends now, so the last instant alone decides.

## Question answered

`floor_return_implausible` during a known hot-water run: no, not covered here. `slab_seed.judge` raises it on the level alone, also in a hot-water-only run.

## Mutation proof

Each repaired path was reverted alone and run on the two new sections; every one goes red and the clean run is green: the start dropped from each ask (standby, usage, draws, buffer, curve, the four asks of the accuracy pass, experiment), the comparison made strict, an unknown start let through, both lead scores without the marks, the prediction judged by its target instead of its filing, both restart rules, the default start, the end of a hold, a hold still on, a dead command, the end of a cut, a refused resume.
The repository's own proof, `mutant_run.py --probe --diff 78bdf57886...HEAD` with `python3 tests/features_model.py`:

- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:661 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

## What was run

On this head's production code: every feature seam script, `features.py`, `entities.py`, `class_ratchet.py`, `structure.py`, `typing_ruler.py`, `finite_boundary.py`, `edge.py`, `optimality.py` and `backtest.py`, green. On the head before the comparison moved from `learning_freeze.py` to `drift.py` (a move, no other production change): the other Python scripts the scoped gate names except `golden.py`, `stress.py` and `solar_alignment.py`, not run, and `arch_score.py` and `arch_score_head.py`, green; `arch_score.py` had not finished after 50 minutes in this box and `arch_score_head.py` not after 100 seconds, so neither has a result; `env_drift.py` in drift mode found no unclaimed drift. The card scripts and the ones named here are left to CI.

## Null control

The rows without a hold in both tables above fold the same samples on 32ae616b, a9b97795 and this head (the reviewer's harness, arms B and D, both learners).

## Figures

- architecture score, `python3 tools/audit/archscore/score.py --diff 78bdf57886 HEAD`
- structure ratchet, `python3 tests/structure.py`
- frozen feature-test line count, `python3 dev/audit/harnesses/features_freeze.py --check`

## Architecture score

`Architecture score: dS +0.0006 IMPROVES` from 78bdf57886. No budget is raised.

## Red checks

`mutation`: predicted red on the added sites below, which carry no pin yet. The cheaper detector is the prediction that named them (`tools/pr/ci_predict.py`, run by `prepr.sh`); `mutation-autofix` pins them on the PR. The red history of earlier commits was not read in this box.
- `tests / mutation` at a31ceba5b731: red by construction on the 22 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. The 17 pins whose lines this diff deletes are removed.

## Unpinned sites

- `custom_components/heatpump_optimizer/accuracy.py:286 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:535 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:535 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/arbiter_record.py:156 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1221 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6090 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8983 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:712 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:109 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:109 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:109 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:123 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:179 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:210 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:210 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:213 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/frost_hold.py:173 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/frost_hold.py:175 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:2368 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/setpoint_check.py:133 CMP_BOUND`: pinned by `mutation-autofix`

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
