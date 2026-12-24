One owner for the peak charge's guard and excess rule, for the combi rule behind the hot-water charging offset, and for the number ranges the services take (R12-MOVE-M3-DUPLICATION, backbone M3, ADR-R12-042 as plan revision 15 cuts it). stacked on 18316ac139aae34ba22847e37cf577de8c60dd02 (batch C, `handoff-wip/r12-batch-c-close`), which merges first; until it does, this diff against main carries its changes too. No issue is filed for these findings, so this closes none.

**Prototypes.** Only P4 is built. The orchestrator's note of 2026-12-24 asked for the move onto batch C and for this cut. Plan revision 15 at `85eb16f2da` says the same, and was not reviewed when this was built. Dropped, with where each went:

| patch | why it is not in this diff |
|---|---|
| P1 | in the base as `coordinator._live_reader` |
| P2 | #4871 removes the pair it was cut for. #4871 is not in this base, so the pair still stands here. It was built and passed its checks on batch B (`duplication_copies` 5 to 4), then taken out |
| P3 | in the base as `inputs._begin_recorded` (`221809091e`) |
| P5 | in the base as `valve_store.buffer_loss_kw` and `floor_weighted_room` (`9eb038d0b8`, R12-SEAM-plant-laws) |
| P6 | in the base as the shared validators of `services.py` (#4694) |
| P7 | in the base as `wood_fuel._no_advice` (`9eb038d0b8`) |

P1's census spelling and the re-cuts of P1 and P5 have nothing left to apply to.

**P4** is plan/r12's `rev4_p4_tariff_rule.patch` as cut: `tariff._bills_nothing` is the guard and `tariff._billed_excess` the excess rule, and the scalar charge and `peak_cost_batch` both ask them. The logistic weights and the row filter of the first cut are in the base (`24dbb3def6`).

**D7-s3-02.** `ThermalParameters.from_config` read the stored combi switch; the refresh's correction read whether the tank is a combi store. `flow_lift.charge_offset_priors` now takes the plant and asks its `combi_tank_active` for both. A plant whose combi switch is on without a throttling valve, a large enough buffer or hot water loads with the separate tank's 10 K instead of 5 K.

**D7-s3-03.** Every number field that `apply_schedule`, `simulate_plan`, `assign_entity` and `set_thermal_parameters` share with the options pages takes `option_range` of its key, and `services.yaml` offers the same range. `buffer_cooling_rate` and `wood_price_sek_m3` keep their own rule: the first has no options field, the second's options maximum follows the instance's currency.

**The card and values already stored** (second round, the block on `554e1989a4`). The services refuse numbers that older versions stored, and the what-if panel sent every stored number back. It now records what each field held when it was filled in and sends only the fields that differ, in the what-if and in the save. Both services keep the stored value of a field that is absent. The alternative, clamping in the card, was refused: a day comfort of 14 °C and a day end of 0 are used as stored, so a clamp would change the plan unasked.

What a user sees change:

- For the release notes, in one sentence: the services `apply_schedule`, `simulate_plan`, `assign_entity` and `set_thermal_parameters` now refuse a number outside the range its options page offers, for example a day comfort temperature outside 16 to 26 °C, a target temperature outside 15 to 28 °C, a hot-water setpoint outside 40 to 65 °C, a day end hour outside 1 to 24, a silent power fraction outside 0.6 to 1 or a wood furnace efficiency outside 10 to 95 %, where most were accepted before. `docs/configuration.md` lists the ranges of `set_thermal_parameters`; it called the wider ones deliberate and now states the options pages'.
- Values already stored stay as they are and are used as before. The card no longer sends a setting the user has not changed, so a save leaves every other stored value alone, and a save with nothing changed says so and calls no service.
- A `silent_mode_power_fraction` under 0.6 is refused, not raised to 0.6; the field text says so in every language. A lower stored one runs at 0.6 as before, and the plan sensor now publishes 0.6 for it, so that is what the card shows.
- 00:00 picked as the end of the day is sent as hour 24. It was sent as 0, which the what-if priced as no comfort day at all and the save refused. A stored 24 is shown as 00:00; it was shown as 23:00, and the next save stored 23. A stored 0 is shown as an empty field with a note that no hour gets the day temperature, and stays 0 until the field is edited.
- A stored hot-water minimum over the ceiling is shown lowered, with a note. The note had promised that a save stores the lower value; it now says that only moving the slider does.

**D7-s1-07 is complete.** Its shared input reader is P1, its repeated literals are P6, P7 and the range table. The two parts the first round left out are built on the orchestrator's ruling of 2026-12-24: `thermal_model.step_humidity` and `mean_humidity` have public names, and the climate entity copies its attributes from three tables. Neither raises a structure metric.

Text rule: **D5-s4-11** is partly corrected here, in `services.py`. The what-if's wood efficiency now has a range and a 0.01 thermal mass is refused at the service; its other sentences (the wood price, the card's what-if fields) stay with its text group. No other finding on the carry list has a sentence this diff makes false.

No flow step function of R12-SEAM-config-flow-input is touched; `config_flow.py` is unchanged.

## Head

`6f7ec1d16af4f2e2b886cc91462fdfe4459bc0a8`, on 554e1989a404fdf810826d8fe07c01b9a665dadb (the first round's head), itself on 18316ac139aae34ba22847e37cf577de8c60dd02. Figures marked first round were taken at 554e1989a4 and not again; the rest at this head's content.

## Mutation proof

HAND-OWED: the changed lines are not one-to-one edits, so the old rule was put back by hand.

Second round, each on a copy of this content, by the what-if part of `node tests/card.mjs`; the unmutated copy fails 0:

- `WhatIfPanel.changes()` sending every field, the block itself: 22 red, among them "a day comfort of 14 °C: the save of any one change is taken and leaves every other stored value as it was".
- a stored day end of 0 read as 24 on any edit: 6 red. Shown as 00:00: 7 red.
- the fraction slider read on another field's edit: 1 red. The first silent row without the fraction shown beside it: 1 red. A refresh that leaves untouched fields stale: 1 red.
- the empty-period refusal on an untouched day: 2 red. A save with nothing changed that still calls: 6 red. No note for a stored minimum over the ceiling: 1 red.

First round:

- The offset asking the stored combi switch instead of `combi_tank_active`: `PYTHONPATH=tests/hastub python3 tests/features_model.py` turns "D7-s3-02: an inactive combi setting starts the hot-water charging offset where a separate tank does" red, 1 of 609.
- `custom_components/heatpump_optimizer/services.py`, `set_thermal_parameters` taking `dhw_setpoint` over a copied 30 to 75: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` turns "D7-s3-03: every number field a service shares with the options page takes exactly the options page's range" red, 1 of 1124.

`python3 tests/mutation_table.py --pin-killed --base 18316ac139aae34ba22847e37cf577de8c60dd02 --scripts tests/features_model.py --jobs 1` drove the 8 sites it adds in `flow_lift.py` and `tariff.py`: 8 pinned, 0 left. `python3 tests/mutation_table.py --pin-killed --base 554e1989a404fdf810826d8fe07c01b9a665dadb --scripts tests/features_surface.py --jobs 1`, second round: the 5 sites it adds in `silent_mode.py` and `climate.py` pinned, 0 left. The records of the lines it replaces are deleted, and the two of the renamed humidity helpers carry the new names. The two in `services.py` and `thermal_model.py` were pinned on batch B by the same command with `tests/features_surface.py` added. The records whose lines this diff removes are deleted, two of them triages that called the old scalar guard's mutants equivalent.

## Null control

The what-if part of this `tests/card.mjs` run against the unrepaired card of `554e1989a4`: 23 red, one or more for each stored value (fraction 0.4 beside an off row and beside a silent row, day comfort 14, day end 0, day start and end 0). The save of an ordinary entry, the control, passes there. The services refuse each of the three stored values when it is sent, by their own schemas.

First round. On the unmodified production code of batch B (4623d0edbe), where this was first built, the new range checks of `tests/features_surface.py` are red (the service ranges, the validators' ends, the thermal masses). A planted copy of an old range is seen by the range check. `python3 tests/env_drift.py --all 18316ac139aae34ba22847e37cf577de8c60dd02` exited 0: no golden scenario moves, and neither claim file differs.

## Figures

Second round.

- The reviewer's harness (the card insert and the schema judge on the ref `probe/pre-m3-duplication-554e1989-local`) at this content: 5 of 5 what-if calls are accepted with no stored value in them, and the save of an untouched panel makes no call. At `554e1989a4` it read 7 refused of 10 and one save that stored 24 for 0. Its reading of the stored values is as in its record: what the integration does with the stored values is unchanged.
- The climate attributes over 400 random payloads, two configurations, base card and this one: byte-identical JSON, 296919 bytes each. The payloads include none, an empty one and unmeasured temperatures.
- Architecture score against `554e1989a4`: dS +1.2224, `private_cross_module` 6 to 2: `python3 tools/audit/archscore/score.py --diff 554e1989a404fdf810826d8fe07c01b9a665dadb HEAD`.
- `python3 tests/structure.py`: `in_function_copies` 4 to 2 and `inherited_excess_loc` 891 to 846, re-recorded; nothing is raised.
- The scoped gate's selection against `554e1989a4`, 39 scripts by `python3 tests/closure.py select --diff 554e1989a404fdf810826d8fe07c01b9a665dadb`, 38 run one by one, 34 of them exit 0. `tests/features.py`, `tests/entities.py` and `tests/harness_headers.py` are red by the base's checks alone and `tests/stress.py` is red by the same one timing check as in the first round. `tests/card_drift.mjs` and `tests/card.mjs` were run again at this head, whose only later change is the place of a line break in the card's template; the rest ran on the content before it. Drift mode replaces `tests/golden.py` by `python3 tests/env_drift.py --all 554e1989a404fdf810826d8fe07c01b9a665dadb`, which exits 0, no golden scenario moves. `tests/features_surface.py`, `tests/features_model.py` and `tests/class_ratchet.py`, which the review had not finished, exit 0.
- `node tests/card_browser.mjs`, which no scope selects: all checks pass. Its save cells now change a field first, and two cells are new, the empty day and a save with nothing changed.
- `python3 tools/pr/ci_predict.py --base 18316ac139aae34ba22847e37cf577de8c60dd02`: no red predicted.
- `node tests/card_drift.mjs` against `554e1989a4` and against `origin/main`: exits 0 on both, so the markup of an ordinary install is byte-identical to the first round's in all 50 states and no claim is added.

First round. Base, then head.

- D7-s3-02, of 6 plants those whose loaded offset is not the one the plant's own store gives: 3, 0. The finding reads 3, and 0 with its perturbation. The plants cross the combi switch, the valve, the buffer size, hot water and the probe, and are `_CO_ROWS`: `PYTHONPATH=tests/hastub python3 tests/features_model.py`.
- D7-s3-03, number fields a service shares with the options page whose accepted range differs: 31, 0, counted over the schemas of `services.py` by same-named option key. The finding counted 30 of 43; the wood efficiency, which had no range, is the one more. The check in the tree compares the schema and the form, aliased fields included: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`.
- P4, the scalar and the batch charge: equal bit for bit on a priced bill, 0 on a bill with no price, a negative price or no finite threshold: `PYTHONPATH=tests/hastub python3 tests/features_model.py`.
- Architecture score: dS +2.8741, `duplication_copies` 4 to 3, no metric rises: `python3 tools/audit/archscore/score.py --diff 18316ac139aae34ba22847e37cf577de8c60dd02 HEAD`.
- `python3 tests/structure.py`: `duplication_copies` falls and is re-recorded; nothing is raised.
- The scoped gate's selection against 18316ac139aae34ba22847e37cf577de8c60dd02, 42 scripts by `python3 tests/closure.py select --diff 18316ac139aae34ba22847e37cf577de8c60dd02`, run one by one and not through `run.sh`, on that round's content. 41 were run and 37 exit 0. `tests/features.py`, `tests/entities.py`, `tests/stress.py` and `tests/harness_headers.py` do not; see Red checks. `tests/golden.py` was not run: drift mode replaces it by `env_drift.py --all`, which exits 0. `tests/stress.py` and `tests/harness_headers.py` ran after the rest, alone on the box.
- `tests/stress.py`, the lane the plan asks of P4: 135 of 136 checks pass. Against the base captured beside the run, no scenario's solver work, production calls or whole-solve CPU grew (54 of 54 scenarios and 20 of 20 families judged). The one red is under Red checks.
- `node tests/card_browser.mjs`, which no scope selects: all checks pass.
- `python3 tools/pr/ci_predict.py --base 18316ac139aae34ba22847e37cf577de8c60dd02`: no red predicted.

## Red checks

Three scripts are red at this head and at its base alike, by the same checks, in both rounds. This diff raises none of them; they belong to batch C. The cheaper detector is the script itself.

- `tests/features.py`: "#1523 class check", a stale disposition `_apply_split`. Read on both trees with `tools/audit/seat/features_block.py`.
- `tests/entities.py`, 8 of 3336 checks, the same 8 on both trees: `architecture.md`'s module map (no `zone_learning.py`), the unpinned-site cap (1136 against 779, equal on both), the features freeze and its two null controls, and the three N-confounded-learner checks (`_load_scalar_learners`).
- `tests/harness_headers.py`, 4 of 119, the same 4 on both: the same missing map row, read by `dev/audit/rounds/round4/D6/claims.py`.

Second round: `tests/stress.py` reads `light_new/winter` at 57.6 times the reference, the median of 3 re-solves 56.1 (48.7 to 58.7), inside the range the base alone gives below; this round changes no solver expression. First round: `tests/stress.py` was red by one timing check, "no scenario exceeds its own recorded cost by the budget factor": `light_new/winter` read 56.4 times the reference solve, against a budget of 55.0 (3 times the recorded 18.3). The base's own stress run did not report it, so it was timed directly: `build_case(season="winter", building="light_new")` in fresh processes, base and head in turn, 6 pairs, the median of 4 solves each. The median solve is 1.54 s on the base (1.41 to 1.62) and 1.59 s at the head (1.35 to 1.68). The reference solve moved between 23 and 37 ms, so the base alone reads 44 to 62 times in those pairs, on both sides of the budget. The scenario has no peak tariff, so P4 bills nothing in it. The solve is three times its recorded cost on both trees, which is batch C's to re-record or explain. No cheaper detector exists: the check is the timing itself.

Read against main, and so with the batches under this branch included, `tools/pr/prepr.sh` run scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, its log says the code steps were skipped) also refuses or flags these, each of which the base has already:

- `tests / mutation` (first round): 615 unpinned sites. Against 18316ac139aae34ba22847e37cf577de8c60dd02 this diff adds none, by `python3 tools/pr/ci_predict.py --base 18316ac139aae34ba22847e37cf577de8c60dd02`.
- `check scopes`: D5 `s2` holds 4607 units of 4500. The base holds 4596 and is refused too; this diff adds 11. The lines of `69b4891c` are already in the base, which has changed them since, so taking them again would undo batch C's own relief; `dev/audit/config/scopes.json` is not touched.
- `merged tree` (new in the second round, `origin/main` at 6f2a57ea02, 2026-12-24 19:09 UTC): `tests/structure.py` conflicts with main, which has moved on past the base. This group does not touch that file; the head stays on the moved base, as its brief asks.
- The two claim files differ from main through the base only.

Reds in the check history between main and this head, each on a commit of batch C only, none on a commit of this group; no cheaper detector is owed here:

- `arch-score / arch-score` (last at `e8f3eaaaa9`): this head scores dS +10.9143 against the merge base with main, no metric worse, by `python3 tools/audit/archscore/score.py --diff aae53e532b582dd033d663b92481ad5bc50d204c HEAD`.
- `tests / typing` (last at `24dbb3def6`): `tests/typing_ruler.py` exits 0 here.
- `governance / policy-docs` (last at `84c8c3bf4a`): `node tools/policy/policy_lint.mjs` exits 0 here.
- `governance / wave-script` (last at `ffe2a716c7`): this group changes no script of that lane, and it was not run here.

## Unpinned sites

None is this diff's: its 15 added sites, 10 in the first round and 5 in the second, are pinned in `tests/mutation_ledger/killed_by/`. The 615 that a comparison with main lists belong to the batches in the base.

## Approval

n/a: this diff changes no policy file. `dev/governance/dimensions/D15.md` differs from main through the base, whose own approval covers it.

## Forward-carry

- The reds of batch C listed above, `light_new/winter`'s cost in `tests/stress_budgets.json` included, are its closing seat's. Carry: dismissed: they are raised by the base and reported to the orchestrator with this handoff

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
