Group R12-OUTSIDE-REPORT-LEARN-WHY, part 1. Reported by an outside user.

**Learning freeze.** A power-switch write held back by the minimum run or pause froze every learner until two plan intervals after the last held attempt, although the write often lands minutes later. Now a learner's sample is refused where a held write overlaps it, from the first held attempt until the write lands or dies, and never after it.

**One general rule.** The freeze is judged by when the learner's own sample opened, not by a count of cycles. Each way the pump runs other than commanded (an early cut, a held write, a run the frost hold kept on) keeps one instant: the last time it did. A sample that opened at or before that instant is refused. One comparison (`drift.departed`) serves every learner and all three ways, so a missed reading, a failed solve and a failed cycle are the same case. Lead predictions are not a learner of a plant parameter (see "Since round 2").

**One sensor as both returns.** A repair notice (`return_sensor_shared`, all languages, listed in the README) when the pump return and the floor loop return name one entity on a plant with a buffer store or a throttling mixing valve. Never a refusal. Hot water alone no longer raises it: on a direct floor plant the tank takes the pump's water in turns and one sensor is right.

## Head

72f45c779084bccc1449997c74662148807feb07, merge base with main 381da76e. `git merge-tree` against `origin/main` is clean, so main is not merged in. The branch also carries batch D1 (32ae616b), which main has since taken by its own merge; the branch's own diff is `git diff 78bdf57886 HEAD`.

## Since round 2

**Ruling of the orchestrator:** lead sigma is not a parameter of the plant; it records how far the house lands from what the plan promised, and holds that recur are part of that, so holds do not freeze it (the rule "a learner whose sample reaches back over a hold is frozen" stays for every learner of a plant parameter).

- The `departures` argument of `score_lead_predictions` and the restart rule (`standing` in `from_dict`) are gone, with round 2's lead-prediction checks and the seam registry entry for the restart rule. `accuracy.py` is byte-identical to 78bdf57886. At the call sites the one difference from main is that the ask over the settled interval states that interval's start (`since=opened`). `frost_hold.departures` and `drift.departed` stay: `_tail_freeze` uses both for every learner.
- New check, "one held write a day leaves the 24 h lead bucket what it is with none", room and tank: on a31ceba5 both fail (`held 0, null 96`), on this head both pass.

The reviewer's `frost_leads.py` (verdict appendix, unchanged), room and tank counts alike, buckets 1, 3, 6, 12, 24 h. Every row of this head reads as on 381da76e in all printed fields:

| plant and plan | 381da76e | a31ceba5 | 72f45c77 | 24 h margin, 381da76e / a31ceba5 / head |
|---|---|---|---|---|
| frost hold, no meter, plan off 10 h a day | 839, 839, 839, 828, 812 | 719, 479, 120, 0, 0 | 839, 839, 839, 828, 812 | 0.35 / 0.15 / 0.35 K |
| frost hold, no meter, plan off 2 h a day | 1318, 1314, 1308, 1296, 1276 | 1258, 1134, 951, 591, 0 | 1318, 1314, 1308, 1296, 1276 | 0.35 / 0.22 / 0.35 K |
| frost hold, meter reads 0.02 kW while held | 1438, 1434, 1428, 1416, 1392 | the same | the same | 0.35 / 0.35 / 0.35 K |
| null: frost hold on, plan never off | 1438, 1434, 1428, 1416, 1392 | the same | the same | 0.35 / 0.35 / 0.35 K |
| null: frost hold off | 1438, 1434, 1428, 1416, 1392 | the same | the same | 0.35 / 0.35 / 0.35 K |

**Clock note of the verdict: left as it is.** `drift.not_ahead` at the comparison in `drift.departed` would not do it: it turns a mark that is ahead into "now", which is still after the sample's start, so the sample stays frozen; the stored instant would have to be rewritten, and `departed` is given no clock. 381da76e behaves the same.

## What the block asked, point by point

| point of the verdict on a9b97795 | repair | test (`tests/features_model.py`, "Each learner's look-back is its own sample's start") |
|---|---|---|
| buffer cooling folds over a held write after one unread cycle | asks from its own baseline's time | four rows: sensor read or unread for one cycle, with and without a hold |
| hot-water standby, the same | the same, for the standby rate, the usage hours and the draws | the same four rows, and the start each ask states |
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
- No new constant, no setting, no exception for any learner. Removed: `IntervalMark`, both `freeze_reason` functions, `interval_cut`.

## Look-back of each learner

| learner | its sample opens at | asks from |
|---|---|---|
| house heat loss, splits, solar aperture, internal gains, room-source coefficient, measured COP | the fabric interval last closed | that opening |
| heat-counter span | several closed intervals | every cycle's verdict, each from its own opening; the intervals join with no gap |
| buffer cooling | its last good reading | that time |
| hot-water standby, usage, draws | its last good reading | that time |
| accuracy rows, draw range, ceiling, defrost, flow lift, coupling share | the prediction being settled | that time |
| lead predictions, room and tank | not a learner of a plant parameter (ruling above): scored as on main | only the ask over the settled interval, as above |
| experiment | its last recorded sample | that time |
| curve comfort | the last closed interval | that time |
| frequency map, quiet comfort, setpoint override, drift watch | a point reading | the opening of the closed interval |

Not samples of the pump's heat, so not asked: the room source's own decay time, the external-heat detector's rates, the wood tank's anchor (its rate is folded only through an ask above).

## Combination matrix

Freeze, by what the plant has (no row depends on zones, emitters, heat sources, heating or cooling: the rule reads only the three instants and a time):

| plant | behaviour |
|---|---|
| no power switch | nothing can be held, cut or kept on: as before |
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

**No worse setup.** The diff touches no solver or plant model, so no independent-plant run was made. Lead sigma is a plan input (the comfort-floor margin with confidence margins on, and the tank's band), and it is touched by no rule of its own: predictions are filed, kept over a restart and scored as on main, and the frost-hold table above and the daily-held-write check read as with main's counts and as with no hold. What the diff can move is which samples are learned after a hold.

## Other changes a reviewer should see

- Diagnostics: the frost hold's `learners_frozen_until` is replaced by `last_held_run`; the cut-off's `interval_cut` by `cut_end`.
- `coordinator._store_admitted` moves to the `core` seam in `tests/seam_map.json`: its one caller, `_fold_flow_lift`, is there.
- `EntryConfig` gains the two return slots.

## Alternatives not taken

Remember the last N cycles' marks: N is a new constant, and a sample can span any number of cycles. Clear each baseline when a write is held: one branch per learner. Keep a list of hold spans: a sample ends now, so the last instant alone decides.

## Question answered

`floor_return_implausible` during a known hot-water run: no, not covered here. `slab_seed.judge` raises it on the level alone, also in a hot-water-only run.

## Mutation proof

The round-3 repair: the new lead check is red on a31ceba5 (the fix's revert) and green on this head. From round 2, each repaired path was reverted alone and run on the two new sections, and every one went red: the start dropped from each ask (standby, usage, draws, buffer, curve, the four asks of the accuracy pass, experiment), the comparison made strict, an unknown start let through, the default start, the end of a hold, a hold still on, a dead command, the end of a cut, a refused resume. That run was on a31ceba5; none of those lines changed since.
The repository's own proof on a31ceba5, `mutant_run.py --probe --diff 78bdf57886...HEAD` with `python3 tests/features_model.py`:

- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:661 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

## What was run

On this head: `features_model.py`, `features_actuation.py`, `features_inputs.py`, `structure.py`, `class_ratchet.py`, `comment_ratchet.py`, `typing_ruler.py` (with the pinned census), `features_freeze.py --check` and `frost_leads.py`, all green. `entities.py` is left to the batch. The other scripts named in round 2's body were not run again.

## Null control

The rows without a hold in both tables above fold the same samples on 32ae616b, a9b97795 and this head (the reviewer's harness, arms B and D, both learners).

## Figures

- architecture score, `python3 tools/audit/archscore/score.py --diff 78bdf57886 HEAD`
- structure ratchet, `python3 tests/structure.py`; rows re-recorded with `--record`, all at or under main's
- frozen feature-test line count, `python3 dev/audit/harnesses/features_freeze.py --check`
- the new check imports `accuracy.LEAD_BUCKETS` for the longest lead, which also keeps the section's home seam in `features_model.py`

## Architecture score

`Architecture score: dS +0.0006 IMPROVES` from 78bdf57886 (`coord_footprint` 2482 to 2481). No budget is raised. `_dhw_probe_temperature` keeps its joined form, behaviour as main's: split as on main the score reads -0.0006.

## Red checks

`mutation`: predicted red on the added sites below, which carry no pin yet. The cheaper detector is the prediction that named them (`tools/pr/ci_predict.py`); `mutation-autofix` pins them on the PR.
- `tests / mutation` at 72f45c779084: red by construction on the 18 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. The 21 pins of lines this diff deletes or rewrites are removed.

## Unpinned sites

- `custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/arbiter_record.py:156 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1221 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6090 RETURN_DEL`: pinned by `mutation-autofix`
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
