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

## Head

9a1f74428cbc8a21d7f2953cc1b7abbb9cd88af1, merge base with main `659aa761`. "Base" below is the first head's base, `04188eb4b5`.

## Mutation proof

`PROOF later-floor-reads-scheduled: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`REASON_LATER_FLOOR` put back to `REASON_SCHEDULED` in `slot_drivers.mark_later_floor`).

Each repair put back, one at a time, at this head, fails its test (green without):
- direction by share again: `tests/features_surface.py`, 2 checks.
- the card always promising: `tests/card.mjs`, *a minimum the plan itself misses is not promised*.
- `with_c` replaced by the temperature without the run: `tests/features_surface.py`, 3 checks.
- *kello {when}* back in Finnish: `tests/card.mjs`, *in no language is the clock word doubled*.
- the sensor's old labels back (the seven strings as at 79ddea0d), at this head: `tests/card.mjs`, *the sensor's later-floor label is the card's, in every language*, 1 check red; green with the fix (`node tests/card.mjs` after `python3 tests/plan_view.py`).

On the first head, all 132 drawn mutants of the added production lines were run against the group's own checks. What those checks leave standing: `payload.py`'s TypedDict fields and docstrings, an unused import and `slot_drivers._drivers`' `or 1.0` (0 divided by anything is 0), none of which changes behaviour. `narrative.py`'s text table is pinned by the language parity checks. Two sites of the comfort floor are killed by `tests/features.py`'s R11-OUTSIDE-ROOMS-3B bounds checks instead: the unclipped 22.8 band, and the lift read per step under a mould floor.

## Unpinned sites

The why-now span of `tests/features_surface.py` kills them (the first head's shard run; the two direction sites were re-run here); `mutation-autofix` records the pins.

- `custom_components/heatpump_optimizer/comfort_floor.py:41 CLAMP_DROP`: ` held: np.ndarray = np.minimum(low, high - 0.5)`: killed, pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/comfort_floor.py:42 RETURN_DEL`: ` return held`: killed, pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5076 RETURN_DEL`: ` return comfort_targets, temp_min_bounds, temp_max_bounds, li`: killed, pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5622 GUARD_OFF`: ` if scored is not None:`: killed, pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5629 RETURN_DEL`: ` return total`: killed, pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/slot_drivers.py:108 GUARD_OFF`: ` if required is None:`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:119 RETURN_DEL`: ` return terms[0]`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:157 GUARD_OFF`: ` if True not in heats:`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:160 RETURN_DEL`: ` return range(start, heats.index(False, start) if False in he`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:166 CLAMP_DROP`: ` short = floor - without_c - np.maximum(floor - with_c, 0.0)`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:180 GUARD_OFF`: ` if power is None or run is None:`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:189 BOOLOP`: ` _missed_floor(zone, kept, without, times, dt_hours) if term `: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:189 CMP_BOUND`: ` _missed_floor(zone, kept, without, times, dt_hours) if term `: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:190 RETURN_DEL`: ` return out`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:195 GUARD_OFF`: ` if why is None or why.floor is None:`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:198 BOOLOP`: ` REASON_LATER_FLOOR if reason == REASON_SCHEDULED and i in wh`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:205 GUARD_OFF`: ` if cost == 0:`: killed here by the direction check of `tests/features_surface.py`
- `custom_components/heatpump_optimizer/slot_drivers.py:207 CMP_BOUND`: ` return "run" if cost > 0 else "idle"`: killed here by the direction check of `tests/features_surface.py`
- `custom_components/heatpump_optimizer/slot_drivers.py:207 RETURN_DEL`: ` return "run" if cost > 0 else "idle"`: killed here by the direction check of `tests/features_surface.py`
- `custom_components/heatpump_optimizer/slot_drivers.py:218 RETURN_DEL`: ` return sorted(rows, key=lambda row: -abs(row["weight"]))`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:243 CMP_BOUND`: ` if i >= len(reasons):`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:243 GUARD_OFF`: ` if i >= len(reasons):`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:247 BOOLOP`: ` if why is not None and i in why.steps:`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:247 GUARD_OFF`: ` if why is not None and i in why.steps:`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:249 GUARD_OFF`: ` if why.floor is not None:`: drawn and killed on the first head's same line; `mutation-autofix` records the pin
- `custom_components/heatpump_optimizer/slot_drivers.py:252 RETURN_DEL`: ` return {"t": result.timestamps[i].isoformat(), "channels": c`: drawn and killed on the first head's same line; `mutation-autofix` records the pin

## Null control

- A house heating in a cheap hour keeps `cheap_price` (check in `tests/features_surface.py`).
- With the judgement replaced by nothing, every plan of the 23 house kinds is the same bits.
- The base tree on the reported house: every step of the run reads `scheduled`; this head reads `later_floor` for the upper zone (harness, `compare`).
- No golden's reason labels changed, so nothing is claimed there.

## Figures

- 0 of 124 plans moved, base against head: 50 golden scenarios, the reported house and the 73 D12 pairwise rows. `python3 dev/audit/harnesses/r12_outside_why_now.py run OUT.json` in each tree, then `compare`.
- Added time 0.12 % of the solve over the 124 plans, at most 6.6 % in one (a solve of well under a second): the same `compare`, last line and last column. One played plan per circuit that heats.
- The terms miss the objective by at most 2.1e-16 of it: the same line.
- Golden drift, all fixtures, none unclaimed: `python3 tests/env_drift.py --all $(git merge-base origin/main HEAD)`.
- Architecture score dS +0.0000 (NULL): `python3 tools/audit/archscore/score.py --diff 04188eb4b5`.
- Structure: three rows down (`max_class_loc`, `max_method_loc`, `module_excess_loc`), none up: `python3 tests/structure.py`. The frozen feature script's line cap is recorded down with its deleted checks.

The last commit changes seven label strings and one check, no code and no plan input: the figures above that are not about those strings were measured before it.

## Red checks

`none` predicted; `mutation` stays green with the sites above pinned by its autofix lane. The `plan-why` screenshots were regenerated at this head and are byte-identical; they show no driver rows, so no docs image is stale. The card state `score_open` moves on the hover text of the **Why now** header and is claimed in `tests/golden/card_claimed_drift.txt`. The body's red history was not read in this box; it is read once per head before the merge.
- `tests / mutation` at 8dd9bac60c14: red by construction on the site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- `dev/audit/harnesses/mutant_run_diff_shards.py` stops with a TypeError at a `HAND-OWED` mutant, whose text is None, and loses the rest of its shard. Carry: dismissed: a one-line skip outside this group's scope, run here from a patched copy

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
