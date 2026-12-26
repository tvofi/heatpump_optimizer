Two fixes reported by an outside user and one setup-text change, in one release: **why now** tells the real reason of a heating run, and a **held power-switch write** freezes a learner only for the samples it falls in. The combi tank help says which store the option is for.

## Why now

**Why now** tells the real reason of a heating run. Reported by an outside user.

An outside user's house heated early at a dear price, rightly: its upper floor would have fallen under its minimum the next day. Every row of **Why now** pointed to idle and the reason read "Keeping the house at target". The rows compared the house with its minimum *now* and never asked the plan.

After each solve `slot_drivers.judge_runs` takes a circuit's first run (the one going on, or the next) out of the plan, plays the rest without solving, and publishes what each term of the plan's own objective loses or saves. The minimum temperature is one row per zone, so the zone the run is for is the row that rises most. Room heating and hot water are judged apart; a step both run on carries both. The card reads: *Heating now so the upper floor stays above 18 °C at 14:00 tomorrow. Without this run the upper floor would be at 16.2 °C at 14:00 tomorrow, and its minimum is 18 °C.* A step no specific reason took and whose run is for a later minimum carries the new reason `later_floor` instead of `scheduled`, in the plan's slots, the reason sensors and the narrative, in all six languages.

**Repaired after the first review.** (1) A row's direction is now the sign of its own published cost, so a row is neutral only at a cost of 0.00; before, a share under 0.5 % of all rows read *no effect now*, and the minimum's penalty pushed the energy row under it (cost -137 in a cold two-zone house). (2) The floor carries `with_c`, the kept plan's own temperature at that time; where it is under the minimum (a pump too small for the day) the card says *Heating now so the upper floor falls less far below 18 °C*, and the reason label no longer says the minimum holds, on the card or on the Plan Narrative sensor (`entity.sensor.plan_narrative.state.later_floor`, now the card's wording in all six languages). (3) The Finnish sentences no longer put *kello* before a time that already carries *klo*.

An idle circuit gives its reason and no rows. What heating now would cost needs one more plan to be played, so this judgement does not give it for free and it is left out.

**The rows that go**, each a heuristic beside the objective:

| row | what it did | where its fact is now |
|---|---|---|
| price rank | ranked the step's price in the horizon | the reason `cheap_price`, unchanged; the run's bill is the energy row |
| comfort floor | the average room against mid-band now | the minimum row, per zone, over the whole plan |
| room lift | the lift over the half band | inside the minimum the plan holds; the reason `room_floor`, unchanged |
| mould guard | the guard's raise over the half band | inside the minimum the plan holds |
| away | how far the setback lowered the floor | inside the minimum the plan holds |
| forecast | weather now against the next 8 hours | inside the simulation; the reason `preheat_weather`, unchanged |

The inputs only those rows read go too: `SolveLimits.away_floor_drop_c`, `away.floor_drop_c`, three `_Horizon` arrays and two returns of `comfort_floor.raised_floor`.

**Touched in `optimizer.py`** (batch D2 rebuilds the solver beside this): `OptimizationResult`, `_Horizon` and `SolveLimits` (fields), `_build_result` (one argument), `optimize` (three arguments less), `_build_comfort_bounds` (returns the lift alone), `_solve_objectives` (the scalar `objective` names its terms and, asked with `scored=`, hands them out; same operands in the same order), `_optimize_space_only` and `_optimize_with_dhw` (score the shipped plan through the same objective; `arm_through`'s walk is now the closure `played`, moved whole).

**Rules and constants added**: no number. `NEUTRAL_BELOW_PCT` (0.5 %) is removed. New rules: a direction is the sign of the row's cost as published (to 0.01), so solver dust stays neutral; without it a real cost reads as nothing. The card picks the short sentence where the published `with_c` is under the published `limit_c`; without it the card promises a minimum the plan misses. One string key, `time.today`, gives a same-day time its clock word in the why-now sentences (Finnish *klo*); without it that sentence reads *(14.00)*. The run is `channel_heating_steps`, the plan's own running rule. "For a later minimum" means that row rises most, with no threshold.

**Combination matrix.** No setup is worse, because no plan, temperature, write or cost moves: the judgement reads a finished plan. That is measured to the last bit, so an independent plant would play the same schedule and read a difference of exactly 0 in every row.

| setups | rows | evidence |
|---|---|---|
| one zone; two zones; two zones with 500 L; two zone groups | 4 | `tests/features_surface.py`, one check over all rows: terms sum to the objective, rises equal the objective with and without the run, plan the same bits, zones named |
| valve and store, one and two zones; valve, store and a priced boiler; combi store; wood tank and coil | 5 | same check |
| hot water, one and two zones; part-load derate | 3 | same check, and the tank's own temperature |
| mould guard, confidence margin (and room lift, the same input), sun surplus, wood heat, fuse cap, pinned heating | 6 | same check |
| away with and without a return | 2 | `tests/features_actuation.py`: the minimum named is the setback's, and the configured one after a return |
| start price, power fee, price weight, on/off pump, mode leg minimums | 5 | same check |
| heating blocked or cooling (no space run) | 1 | own check: the blocked circuit has no account, hot water keeps its own |
| two zones in the cold, the energy row's share under 0.5 % | 1 | own check in `tests/features_surface.py`: the energy row points to idle |
| a pump too small for the coldest day | 1 | own check in `tests/features_surface.py` (`with_c` under the minimum) and `tests/card.mjs` (the sentence) |
| every golden scenario and the reported house | 51 | harness, 0 plans moved |
| the D12 pairwise rows: sensors present and absent, emitters, layouts, compressors, sources, languages | 73 | harness, 0 plans moved |
| more than two zone groups | 0 | stays as today: the objective scores the upper and lower zone only, so the account names those |

Alternatives: a row beside the six was refused, as it leaves five that point the wrong way. Re-deriving the terms outside `objective` was refused, as a second copy of the formula could drift. Judging every run of the plan was refused on cost; plans are re-solved long before the second run.

### The tank is walked alone where the house cannot move it

On the first join `tests/stress.py` failed its counted-calls check (`typical_slab/winter`, production calls 1.054x over a bound of 1.05x): the judgement's played plan walked the house with the hot-water tank on every plant. The tank is now walked alone unless the plant shares it (a combi store or a tank coil, `dhw_charges.tank_shared`, the two properties the joint walk already branches on); no threshold or option is added. The author reads 1.025x. No plan, reason or account moves: 50 solves that all have a hot-water run (own tank, combi store, wood-tank coil; with and without derate, outlet limit and humidity) differ in no result field but `solve_time_ms`, and the reviewer's 600 random plants read the tank the same to the bit. The 73 pairwise rows also read 0 differing, but none of them has a hot-water run.

## The learning freeze

**Learning freeze.** A power-switch write held back by the minimum run or pause froze every learner until two plan intervals after the last held attempt, although the write often lands minutes later. Now a learner's sample is refused where a held write overlaps it, from the first held attempt until the write lands or dies, and never after it.

**One general rule.** The freeze is judged by when the learner's own sample opened, not by a count of cycles. Each way the pump runs other than commanded (an early cut, a held write, a run the frost hold kept on) keeps one instant: the last time it did. A sample that opened at or before that instant is refused. One comparison (`drift.departed`) serves every learner and all three ways, so a missed reading, a failed solve and a failed cycle are the same case. Lead predictions are not a learner of a plant parameter (see "Since round 2").

**One sensor as both returns.** A repair notice (`return_sensor_shared`, all languages, listed in the README) when the pump return and the floor loop return name one entity on a plant with a buffer store or a throttling mixing valve. Never a refusal. Hot water alone no longer raises it: on a direct floor plant the tank takes the pump's water in turns and one sensor is right.

### Since round 2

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

### Rules and constants added

- `drift.departed(marks, since)`: refused if a mark's instant is not before the sample's start. Without it a freeze needs a duration or a count of cycles, which over-froze and then missed a longer sample. An unknown start is refused.
- `frost_hold.departures`: the three marks in the order the learners report them. Without it each learner would list them.
- `ArbiterState.held_at`, `CutoffState.cut_end`, `FrostRecord.ran_at`: the instants. While a hold or a cut is on, the instant is now.
- `ArbiterState.interval_from`: when the interval last closed opened, for an ask with no baseline of its own.
- A refused resume (`early_cutoff.allow_on`) extends the cut, because the pump is still kept off.
- No new constant, no setting, no exception for any learner. Removed: `IntervalMark`, both `freeze_reason` functions, `interval_cut`.

### Look-back of each learner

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

### Combination matrix of the freeze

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

**No worse setup.** The learning-freeze part touches no solver or plant model, so no independent-plant run was made. Lead sigma is a plan input (the comfort-floor margin with confidence margins on, and the tank's band), and it is touched by no rule of its own: predictions are filed, kept over a restart and scored as on main, and the frost-hold table above and the daily-held-write check read as with main's counts and as with no hold. What the diff can move is which samples are learned after a hold.

### Other changes a reviewer should see

- Diagnostics: the frost hold's `learners_frozen_until` is replaced by `last_held_run`; the cut-off's `interval_cut` by `cut_end`.
- `coordinator._store_admitted` moves to the `core` seam in `tests/seam_map.json`: its one caller, `_fold_flow_lift`, is there.
- `EntryConfig` gains the two return slots.

### Alternatives not taken

Remember the last N cycles' marks: N is a new constant, and a sample can span any number of cycles. Clear each baseline when a write is held: one branch per learner. Keep a list of hold spans: a sample ends now, so the last instant alone decides.

### Question answered

`floor_return_implausible` during a known hot-water run: no, not covered here. `slab_seed.judge` raises it on the level alone, also in a hot-water-only run.

## The combi tank help

Text only (`strings.json`, six translations, `docs/configuration.md`). The combi option reads the store as one mixed tank. Measured: rooms are held with the option to a top-to-bottom difference of about 7 K and are too cold at about 21 K; nothing is measured between. The text says that a separated combi tank, whose top is clearly warmer than its bottom (usually by more than 10 degrees), is set up as a hot water tank (upper part) and a buffer tank (lower part). It also drops the advice to average two probes. No code, option, default or solver input changes.

Release note:
- The combi tank setup help now says that a separated combi tank, whose top is clearly warmer than its bottom (usually by more than 10 degrees), should be set up as two tanks: the upper part as the hot water tank and the lower part as the buffer tank.

## Head

`1482198b4657f1c12480ac8984bd4d99700bf03b`: `1ef62960777c` below with `main` `bb113e71a625` (the v11.3.0 stamp) merged in, one merge commit. The one claim file resolves by the claim driver: this branch's `score_open` claim under `claims-for: 11.3.0`. The pull request's own patch is unchanged (`tools/audit/seat/review_carry.py` from `1ef62960777c`: CARRY).

`1ef62960777c0f0c0cce6fa9695e9cd6eab123a7`: `5fb7274c0567` below with batch F (`fdd988437eeb`) merged in, then one line, `seam_cut_total` 401 to 400 in `tests/structure_budgets.json` (measured on the joined tree; both parents hold 401), then batch F's repair `abdbc16458d5` merged in. The conflicts with F (`supply_hold.py`, the card, `tests/features_actuation.py`, `tests/features_inputs.py`, `tests/features_frozen_budgets.json`, `tests/seam_map.json`) keep both sides' changes; reviewed: merge, `probe/pre-batch-outside-F-8b9e5b88-local` and `probe/pre-batch-outside-F-bc3b69f9-local`; the head as named here: merge, `probe/pre-batch-outside-F-1ef62960-local`. This pull request stands on #4935 (batch F), which is merged.

`5fb7274c056762f4f5d487efa63cbc50039c9732`: a batch of three members, then the repair above and tests and ledger rows. In the two code parts below, "this head", "at this head" and "the last commit" mean the member's own head (9a1f7442 for why now, 72f45c77 for the freeze).

- `handoff/r12-outside-why-now` at 9a1f74428cbc8a21d7f2953cc1b7abbb9cd88af1 (reviewed: merge, `probe/pre-outside-why-now-9a1f7442-local`).
- `handoff/r12-outside-learn-freeze` at 72f45c779084bccc1449997c74662148807feb07 (see "Since round 2"; reviewed: merge, `probe/pre-outside-learn-freeze-72f45c77-local`).
- `handoff/r12-combi-layered-p0-text` at 9a4a86d05fd8d24143f2c5deebc6247d544ab89b, the combi tank help.
- The join of the first two, f0fca11d46be, was reviewed: merge, `probe/pre-batch-outside-f0fca11d-local`.

- The calls repair and its two checks, `2fee01b4ce21` and `9b78484b8963` (reviewed: merge, `probe/pre-batch-outside-9b78484b-local`).
- `main` `fa4cebecc866` and the round's tools batch (#4924 at `9cd84063b9e1`) are merged in.

Conflicts, all in the line cap of `tests/features_frozen_budgets.json`, resolved to the measured length.

## Mutation proof

Why now:

`PROOF later-floor-reads-scheduled: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`REASON_LATER_FLOOR` put back to `REASON_SCHEDULED` in `slot_drivers.mark_later_floor`).

Each repair put back, one at a time, at this head, fails its test (green without):
- direction by share again: `tests/features_surface.py`, 2 checks.
- the card always promising: `tests/card.mjs`, *a minimum the plan itself misses is not promised*.
- `with_c` replaced by the temperature without the run: `tests/features_surface.py`, 3 checks.
- *kello {when}* back in Finnish: `tests/card.mjs`, *in no language is the clock word doubled*.
- the sensor's old labels back (the seven strings as at 79ddea0d), at this head: `tests/card.mjs`, *the sensor's later-floor label is the card's, in every language*, 1 check red; green with the fix (`node tests/card.mjs` after `python3 tests/plan_view.py`).

On the first head, all 132 drawn mutants of the added production lines were run against the group's own checks. What those checks leave standing: `payload.py`'s TypedDict fields and docstrings, an unused import and `slot_drivers._drivers`' `or 1.0` (0 divided by anything is 0), none of which changes behaviour. `narrative.py`'s text table is pinned by the language parity checks. Two sites of the comfort floor are killed by `tests/features.py`'s R11-OUTSIDE-ROOMS-3B bounds checks instead: the unclipped 22.8 band, and the lift read per step under a mould floor.

The learning freeze:

The round-3 repair: the new lead check is red on a31ceba5 (the fix's revert) and green on this head. From round 2, each repaired path was reverted alone and run on the two new sections, and every one went red: the start dropped from each ask (standby, usage, draws, buffer, curve, the four asks of the accuracy pass, experiment), the comparison made strict, an unknown start let through, the default start, the end of a hold, a hold still on, a dead command, the end of a cut, a refused resume. That run was on a31ceba5; none of those lines changed since.
The repository's own proof on a31ceba5, `mutant_run.py --probe --diff 78bdf57886...HEAD` with `python3 tests/features_model.py`:

- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:661 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

The join and what followed:

- A check for the direction of a row whose cost is 0 was added; with the guard off it fails by name.
- The sites the diff adds are recorded in the mutation ledger under `killed_by`, each by a measured kill. Two are recorded as equivalent: `slot_drivers._direction`'s `cost > 0`, where the line above has already returned for a cost of 0, and `dhw_charges.planned_tank`'s shortcut guard, where walking the tank again without the part-load derate gives the same tank.

## Null control

- A house heating in a cheap hour keeps `cheap_price` (check in `tests/features_surface.py`).
- With the judgement replaced by nothing, every plan of the 23 house kinds is the same bits.
- The base tree on the reported house: every step of the run reads `scheduled`; this head reads `later_floor` for the upper zone (harness, `compare`).
- No golden's reason labels changed, so nothing is claimed there.

The rows without a hold in both tables above fold the same samples on 32ae616b, a9b97795 and this head (the reviewer's harness, arms B and D, both learners).

## Figures

Why now:

- 0 of 124 plans moved, base against head: 50 golden scenarios, the reported house and the 73 D12 pairwise rows. `python3 dev/audit/harnesses/r12_outside_why_now.py run OUT.json` in each tree, then `compare`.
- Added time 0.12 % of the solve over the 124 plans, at most 6.6 % in one (a solve of well under a second): the same `compare`, last line and last column. One played plan per circuit that heats.
- The terms miss the objective by at most 2.1e-16 of it: the same line.
- Golden drift, all fixtures, none unclaimed: `python3 tests/env_drift.py --all $(git merge-base origin/main HEAD)`.
- Architecture score dS +0.0000 (NULL): `python3 tools/audit/archscore/score.py --diff 04188eb4b5`.
- Structure: three rows down (`max_class_loc`, `max_method_loc`, `module_excess_loc`), none up: `python3 tests/structure.py`. The frozen feature script's line cap is recorded down with its deleted checks.

The last commit changes seven label strings and one check, no code and no plan input: the figures above that are not about those strings were measured before it.

The learning freeze:

- architecture score, `python3 tools/audit/archscore/score.py --diff 78bdf57886 HEAD`
- structure ratchet, `python3 tests/structure.py`; rows re-recorded with `--record`, all at or under main's
- frozen feature-test line count, `python3 dev/audit/harnesses/features_freeze.py --check`
- the new check imports `accuracy.LEAD_BUCKETS` for the longest lead, which also keeps the section's home seam in `features_model.py`

`Architecture score: dS +0.0006 IMPROVES` from 78bdf57886 (`coord_footprint` 2482 to 2481). No budget is raised. `_dhw_probe_temperature` keeps its joined form, behaviour as main's: split as on main the score reads -0.0006.

## Red checks

At `1482198b4657`, run outside CI: `tests/structure.py`, `tests/class_ratchet.py`, `tests/typing_ruler.py`, `tests/comment_ratchet.py`, `check_scopes.py` and `tests/env_drift.py --claims-only` exit 0. A box run of `tests/features_cycle.py`, `tests/features_actuation.py`, the mutation ledger check, the deep-link anchor self-test and `tests/entities.py` (`ciproxy/batch-outside-1482198b`) runs beside CI and is not read.

- `tests / fast`, `tests/stress.py`: `winter/tariff+cycle` and `winter/tariff+pv+cycle` are over their budget on the box. Paired with main `959b258ff49d` on one machine at `1ef62960777c`, three rounds, median CPU ratio new/old 0.746, 1.070 and 1.206 (shoulder, winter, winter with pv). The 1.206 is above the old tree's own three ratios (239.6 to 263.0 against a new median of 298.8), while the median CPU time of that scenario is lower on the new tree (6164 ms against 6630 ms) and the reference timing moves between rounds. Evaluation counts are equal and simulation counts within 0.004 % (`ciproxy/job-stress-pair-outside-1ef62960`).
- `tests / replay`: `cycle_cost` fails on `install-away.json` and `synthetic-dhw-only.json`, on main and on this branch. Paired at `1ef62960777c`, one run of each tree is read of six planned, too few to compare (`ciproxy/batch-outside-replay-1ef62960`).
- Instrument self-tests on `bc3b69f9c3e5`: 145 of 146 steps exit 0 (`ciproxy/batch-outside-f2-bc3b69f9`). The one red, `mutant-driver-anchors`, is the card anchors of #4935, repaired by `d678adf52766`, which is on main and in this head.
- `arch-score / arch-score`: on earlier heads it was cancelled at its time limit, because main's scorer did not end on batch F's modules. Batch F is on main, so this head gets a new run; it is not read.

At `1ef62960777c` the CODEOWNERS step of `governance / policy-docs` passes. `tests/stress.py` was red on the first join (above) and is repaired. The prediction and the green list below were run on the join f0fca11d46be. Predicted on it (`tools/pr/ci_predict.py`): `tests / mutation` only, by the added sites without a pin; the pins go in before the pull request opens or by `mutation-autofix` after it.

On the join, green: `tests/structure.py`, `tests/class_ratchet.py`, `tests/comment_ratchet.py`, `tests/typing_ruler.py`.

The combi tank help changes text only and claims no golden.

Red in the commits of batch F (#4935), which this head carries:

- `governance / policy-docs` at `fdd988437eeb`: `tests/solve_state.py` had no CODEOWNERS owner. Repaired in `abdbc16458d5`, carried here; cheaper detector: `codeowners_gap.py --check`, seconds in a checkout.
- `CodeQL` at `fdd988437eeb`: code-scanning alert 91 (js/incomplete-sanitization), `tests/card.mjs`. Repaired in `abdbc16458d5`, carried here; no cheaper detector exists in a branch: the query runs only in CI.
- `tests / nightly-status`: reads main's scheduled Nightly run 51873101764 (job `slow`, head `fa4cebe`), not a branch; no cheaper detector exists in a branch.

## Forward-carry

- `dev/audit/harnesses/mutant_run_diff_shards.py` stops with a TypeError at a `HAND-OWED` mutant, whose text is None, and loses the rest of its shard. Carry: dismissed: a one-line skip outside this group's scope, run here from a patched copy

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

## Approval

No policy file changes. Pending the approving review of `@tvofi` for the code-owned files in the diff. No approval is claimed here.

