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

What a user sees change:

- An automation that sends a number outside the options page's range is refused, where most were accepted before. `docs/configuration.md` called the wider ranges deliberate; it now states the options pages' ranges. Values already stored are not touched.
- A `silent_mode_power_fraction` under 0.6 is refused, not raised to 0.6; the field text says so in every language.
- The card's what-if sends an end of day of 00:00 as hour 24. It sent 0, which the what-if priced as no comfort day at all and the save refused. A stored 24 is shown as 00:00; it was shown as 23:00, and the next save stored 23.

**D7-s1-07 is built in part.** Its shared input reader is P1, and its repeated literals are P6, P7 and the range table. Two parts are not built, because ADR-R12-042 does not name them: public names for `thermal_model._step_humidity` and `_mean_humidity`, which `tools/audit/archscore/ABOUT.md` calls the metric's cheapest move and not a decoupling, and the attribute loop in `climate.py`, a file outside this group's list. Whether they are wanted is the orchestrator's ruling.

Text rule: **D5-s4-11** is partly corrected here, in `services.py`. The what-if's wood efficiency now has a range and a 0.01 thermal mass is refused at the service; its other sentences (the wood price, the card's what-if fields) stay with its text group. No other finding on the carry list has a sentence this diff makes false.

No flow step function of R12-SEAM-config-flow-input is touched; `config_flow.py` is unchanged.

## Head

`554e1989a404fdf810826d8fe07c01b9a665dadb`, on 18316ac139aae34ba22847e37cf577de8c60dd02.

## Mutation proof

HAND-OWED: the changed lines are not one-to-one edits, so the old rule was put back by hand at this head.

- The offset asking the stored combi switch instead of `combi_tank_active`: `PYTHONPATH=tests/hastub python3 tests/features_model.py` turns "D7-s3-02: an inactive combi setting starts the hot-water charging offset where a separate tank does" red, 1 of 609.
- `custom_components/heatpump_optimizer/services.py`, `set_thermal_parameters` taking `dhw_setpoint` over a copied 30 to 75: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` turns "D7-s3-03: every number field a service shares with the options page takes exactly the options page's range" red, 1 of 1124.

`python3 tests/mutation_table.py --pin-killed --base 18316ac139aae34ba22847e37cf577de8c60dd02 --scripts tests/features_model.py --jobs 1` drove the 8 sites it adds in `flow_lift.py` and `tariff.py`: 8 pinned, 0 left. The two in `services.py` and `thermal_model.py` were pinned on batch B by the same command with `tests/features_surface.py` added. The records whose lines this diff removes are deleted, two of them triages that called the old scalar guard's mutants equivalent.

## Null control

On the unmodified production code of batch B (4623d0edbe), where this was first built, the new range checks of `tests/features_surface.py` are red (the service ranges, the validators' ends, the thermal masses). A planted copy of an old range is seen by the range check. `python3 tests/env_drift.py --all 18316ac139aae34ba22847e37cf577de8c60dd02` exits 0 at this content: no golden scenario moves, and neither claim file differs.

## Figures

Base, then head.

- D7-s3-02, of 6 plants those whose loaded offset is not the one the plant's own store gives: 3, 0. The finding reads 3, and 0 with its perturbation. The plants cross the combi switch, the valve, the buffer size, hot water and the probe, and are `_CO_ROWS`: `PYTHONPATH=tests/hastub python3 tests/features_model.py`.
- D7-s3-03, number fields a service shares with the options page whose accepted range differs: 31, 0, counted over the schemas of `services.py` by same-named option key. The finding counted 30 of 43; the wood efficiency, which had no range, is the one more. The check in the tree compares the schema and the form, aliased fields included: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`.
- P4, the scalar and the batch charge: equal bit for bit on a priced bill, 0 on a bill with no price, a negative price or no finite threshold: `PYTHONPATH=tests/hastub python3 tests/features_model.py`.
- Architecture score: dS +2.8741, `duplication_copies` 4 to 3, no metric rises: `python3 tools/audit/archscore/score.py --diff 18316ac139aae34ba22847e37cf577de8c60dd02 HEAD`.
- `python3 tests/structure.py`: `duplication_copies` falls and is re-recorded; nothing is raised.
- The scoped gate's selection against 18316ac139aae34ba22847e37cf577de8c60dd02, 42 scripts by `python3 tests/closure.py select --diff 18316ac139aae34ba22847e37cf577de8c60dd02`, run one by one and not through `run.sh`, on this content bar the mutation records, which were added while they ran; `tests/entities.py` and the two leased scripts ran at this head. 41 were run and 37 exit 0. `tests/features.py`, `tests/entities.py`, `tests/stress.py` and `tests/harness_headers.py` do not; see Red checks. `tests/golden.py` was not run: drift mode replaces it by `env_drift.py --all`, which exits 0. `tests/stress.py` and `tests/harness_headers.py` ran after the rest, alone on the box.
- `tests/stress.py`, the lane the plan asks of P4: 135 of 136 checks pass. Against the base captured beside the run, no scenario's solver work, production calls or whole-solve CPU grew (54 of 54 scenarios and 20 of 20 families judged). The one red is under Red checks.
- `node tests/card_browser.mjs`, which no scope selects: all checks pass.
- `python3 tools/pr/ci_predict.py --base 18316ac139aae34ba22847e37cf577de8c60dd02`: no red predicted.

## Red checks

Three scripts are red at this head and at its base alike, by the same checks. This diff raises none of them; they belong to batch C. The cheaper detector is the script itself.

- `tests/features.py`: "#1523 class check", a stale disposition `_apply_split`. Read on both trees with `tools/audit/seat/features_block.py`.
- `tests/entities.py`, 8 of 3336 checks, the same 8 on both trees: `architecture.md`'s module map (no `zone_learning.py`), the unpinned-site cap (1136 against 779, equal on both), the features freeze and its two null controls, and the three N-confounded-learner checks (`_load_scalar_learners`).
- `tests/harness_headers.py`, 4 of 119, the same 4 on both: the same missing map row, read by `dev/audit/rounds/round4/D6/claims.py`.

`tests/stress.py` is red at this head by one timing check, "no scenario exceeds its own recorded cost by the budget factor": `light_new/winter` read 56.4 times the reference solve, against a budget of 55.0 (3 times the recorded 18.3). The base's own stress run did not report it, so it was timed directly: `build_case(season="winter", building="light_new")` in fresh processes, base and head in turn, 6 pairs, the median of 4 solves each. The median solve is 1.54 s on the base (1.41 to 1.62) and 1.59 s at the head (1.35 to 1.68). The reference solve moved between 23 and 37 ms, so the base alone reads 44 to 62 times in those pairs, on both sides of the budget. The scenario has no peak tariff, so P4 bills nothing in it. The solve is three times its recorded cost on both trees, which is batch C's to re-record or explain. No cheaper detector exists: the check is the timing itself.

Read against main, and so with the batches under this branch included, `tools/pr/prepr.sh` run scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, its log says the code steps were skipped) also refuses or flags these, each of which the base has already:

- `tests / mutation`: 615 unpinned sites. Against 18316ac139aae34ba22847e37cf577de8c60dd02 this diff adds none, by `python3 tools/pr/ci_predict.py --base 18316ac139aae34ba22847e37cf577de8c60dd02`.
- `check scopes`: D5 `s2` holds 4605 units of 4500. The base holds 4596 and is refused too; this diff adds 9. The lines of `69b4891c` are already in the base, which has changed them since, so taking them again would undo batch C's own relief; `dev/audit/config/scopes.json` is not touched.
- The two claim files differ from main through the base only.

## Unpinned sites

None is this diff's: its 10 added sites are pinned in `tests/mutation_ledger/killed_by/`. The 615 that a comparison with main lists belong to the batches in the base.

## Approval

n/a: this diff changes no policy file. `dev/governance/dimensions/D15.md` differs from main through the base, whose own approval covers it.

## Forward-carry

- The two unbuilt parts of D7-s1-07: the names in `custom_components/heatpump_optimizer/thermal_model.py` and the loop in `custom_components/heatpump_optimizer/climate.py`. Carry: dismissed: ADR-R12-042 does not name them, unless the orchestrator rules them in
- The reds of batch C listed above, `light_new/winter`'s cost in `tests/stress_budgets.json` included, are its closing seat's. Carry: dismissed: they are raised by the base and reported to the orchestrator with this handoff

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
