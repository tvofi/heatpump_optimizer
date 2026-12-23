Stored options are parsed in one place, `EntryConfig`, and the coordinator builds its entity reader in one place, `_live_reader` (ADR-R12-002). Before this, the same stored value could read differently in two modules, a damaged choice option stopped setup, and a settings reset unhooked a room source and a combi tank.

Closes #4710
Closes #4689
Closes #4484
Closes #4505
Closes #4443
Closes #4704

- #4710: `price_model.pull_prices`, `hybrid_source`, `wood_fuel`, `grid_fee.GridFeeSchedule.from_config` and `quiet_windows` read their options through `EntryConfig.from_mapping`. A stored zero for `price_vat` or `hybrid_source_design_spread` reads as the default everywhere.
- #4689: `coordinator._live_reader(coord)` replaces the inline `entry_reader(...)` calls in coordinator methods. Two references stay: the module-level `_live_sensor_fields`, which has no coordinator, and the factory passed to `hybrid_source.step_price_field`, which now receives the clock itself and not a time already read.
- #4484: a choice option stored as a list or dict parses to its default and is repaired by the entry migration, with one log line.
- #4505: `price_source`, `tibber_token` and `weather_entity` are stored in `entry.data`. The entry minor version goes from 2 to 3 so that existing entries move. The options page no longer shows them. Their widgets are rows of a second table, `config_flow._SETUP_FIELDS`, read by the same `_prefill_row` as every other field, so each entity key has one declaration and `enumerate.py d1-inputs` counts the weather picker. The first screen, reconfigure and reauth ask what they asked before: the same markers, defaults, domain filters and selector types.
- #4443: a settings reset keeps each room source's kind and zone, the combi tank flag and type, and the buffer tank volume.
- #4704: `supply_hold`, `pump_arbiter` and `away` read on/off through `inputs.parse_bool`.

**Merge with main at a1e6856484 (#4811).** One conflict, in `wood_fuel._wood_override_fuel`. Both sides are kept: the stored price and efficiency come from `EntryConfig`, and every value, stored or overridden, passes `finite_float`, so a stored NaN, infinite, boolean or huge price gives no fuel. One assertion #4811 added is changed: it expected a missing stored efficiency to refuse the override; here it reads `EntryConfig`'s 75 % default, which is what `wood_fuel_ready` and the published view already read under #4710. `tests/structure_budgets.json` merged to the values measured on the merged tree.

**Earlier merge with main.** One conflict, in the coordinator's solve inputs: main's `quiet_windows.tighten_caps` composition is kept, and the hybrid forecast reads through `_live_reader`. The merge left three structure rows two lines over. They are paid by code: the humidity read uses `Reading.ok_value` where it had repeated that rule, and the hybrid forecast call is folded. No budget is raised. The checks this branch had added to the frozen `tests/features.py` are now in `tests/features_inputs.py`. No commit on main since the old fork point names any of the six issues, so none is dropped.

**Published output.** One golden moves: `config_flow`, claimed and re-recorded (it holds no floats). It only loses leaves: the three fields leave the options page. An install with no wood type still publishes a null wood efficiency, as on main; one with a wood type and no stored efficiency publishes the 75 % it is priced at, where main published null and no wood price.

**Not built.** Five findings the plan routes to this group: D17-s3-01, D12-s2-02, D10-s1-01, D10-s1-02 and D10-s1-04. The round-12 register holds their ids and classes and no finding text, and no named ref on origin was found to hold it. The round-11 findings that share four of the ids describe other defects, outside this seam. They stay with R12-SEAM-entry-config in the plan until the orchestrator names where the text is; `## Forward-carry` is `none` because the carry check knows no round-12 group.

**Behaviour per supported setup**

The reset cells are asserted in `tests/features_inputs.py` ("a settings reset keeps every supported setup's zones, tanks, combi store and room sources"). Parsing (#4710, #4484, #4704), data placement (#4505) and the reader (#4689) do not depend on the setup, except where a row says so.

| setup | settings reset on main | settings reset here |
|---|---|---|
| no DHW | topology kept | same |
| one zone | topology kept | same |
| one zone, room source | room source's kind dropped, its entities unread | kept |
| several zones, room source | kind and zone dropped, its entities unread | kept |
| combi tank, one zone or several | combi flag, type and buffer volume dropped, combi store inactive | kept, active |
| separate tanks | buffer volume back to its default | kept |
| hybrid | the source's enable switch returns to off, its entities kept | same; its cost, capacity and design spread now parse alike in every reader (#4710) |

## Head

be7ecaf658efca6b2afed3dab41202993a2c879c

## Mutation proof

`mutant_run.py --probe --diff origin/main...HEAD`:

- `PROOF custom_components/heatpump_optimizer/entry_config.py:340 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/hybrid_source.py:524 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/supply_hold.py:162 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`

By hand, for the added lines of #4443: deleting `CONF_DHW_COMBI_TANK_ENABLED`, `CONF_DHW_COMBI_TANK_TYPE`, `CONF_BUFFER_TANK_VOLUME`, `CONF_ROOM_SOURCE_A_KIND` or `CONF_ROOM_SOURCE_A_ZONE` from `entry_config._WIRING`, one at a time, each turns the settings-reset check red and names the setups that moved. Publishing the efficiency without its wood type turns the wood view check red, and both edits of the quiet-hours fraction bound (`quiet_windows.py:445`) turn `tests/manual_plan.py` red.

For the setup-only field rows, `tests/config_flow_steps.py` at this head is run on the production files of f8c046b00e, where the weather picker sat in a plain dict: 1 of 1033 checks fails, "every entity picker the setup flow renders is a registry row's, the weather one a weather picker", with `loose=['weather_entity']`; here all 1033 pass. For the merge, reading the stored wood price in `_wood_override_fuel` without `EntryConfig` and `finite_float` stops `tests/features_inputs.py` with a `TypeError` on a text price.

## Null control

Unmodified main is 7aaeca63f4714c93fc586e68efb0b3bde8ec762a. With this branch's settings-reset check run on it, five of the eight setups move, and no DHW, one zone and hybrid do not. The on/off, wood and choice checks added beside it fail there too; the choice check stops with the `TypeError` of #4484.

For the first screen, the marker, default, selector type and selector config of all five credential fields were dumped at main, at f8c046b00e and here: the three dumps are byte-identical (md5 6ea3f0ef76e9587afdb6166fdcb1273a). `enumerate.py d1-inputs` prints the same list at main's c2f41ca8ac and here.

Finders' harnesses, main then this branch, taken at 3d77c9a95c (the later commits touch the setup field table, `_wood_override_fuel` and tests only):

- #4484 `entry_choice.py` (sha1 0169183e6fc98815b7bd42b8583e01882ab227d1), all six stored versions: failed setups 120 then 0 of 132; its control 0 then 0.
- #4689 inline `entry_reader(` lines in the coordinator: 10 then 2 (the helper's own and `_live_sensor_fields`). The finder's `m7_prototype.py` (sha1 78b7a1a62d75123c2525a07e00f0266f7d204fc2) scores a patch that no longer applies to main, so it gives no prototype score; its null arm reads `duplication_copies` 9 then 8.
- #4704 `M8-B_parse_agreement.py` (sha1 38dd86d4f64ce6d38a68cc2bc4dbcae40261ad60) stops here on `hybrid_source._finite`, which the fix deletes. A copy without that one probe (sha1 9ddc5e4b57cff57f4e559c21c93b69532e81aba8) reads on/off disagreements 14 then 0 and hybrid cost 2 then 0. Its families outside this issue are flat: number text 4, units 12, instants 3, comparable 3, number only 1.
- #4710 `M8-D_config_reads.py` (sha1 c190993ebb2281b5b3a15e1b9cc283547a11c492): disagreements 23 then 0; null disagreements 0 then 0.
- #4505 `B_data_options.py` (sha1 eeff7100c36dee056a31784db91a52a60bd816a0): required keys stored in options 3 then 0.
- #4443 `factory_reset_e2e.py` (sha1 bf734e8825ff931736114d05c519c093416a7b83): wiring lost 3 then 0; null wiring lost 0 then 0. It also reads one learned value surviving a reset, 1 then 1, which this group does not touch.

## Figures

- `python3 tests/entities.py`
- `python3 tests/features.py`
- `python3 tests/features_inputs.py`
- `python3 tests/features_model.py`
- `python3 tests/block_duty.py`
- `python3 tests/config_flow_steps.py`
- `python3 tests/typing_ruler.py`
- `python3 tests/structure.py`
- `python3 tests/env_drift.py --all origin/main`
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +1.5177 IMPROVES`
- `python3 -I tools/audit/enumerate.py --self-test`: refuses config_flow.py:1216 at f8c046b00e, passes with 167 arms at c2f41ca8ac and here
- `python3 tests/wood_advisor.py`
- Siblings: the enumerator refuses the first entity selector outside an `_F` row and passes here, so none is left. The weather picker is the only entity selector this pull request had moved out of a row; the price source select and the token text field moved with it and are rows again too.

## Unpinned sites

The edited `_prefill_row` line is pinned in this diff, killed by `tests/config_flow_steps.py`.

- custom_components/heatpump_optimizer/__init__.py:208 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/away.py:199 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/away.py:207 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3655 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3655 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:2812 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:9539 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/entry_config.py:121 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/hybrid_source.py:219 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:2232 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/quiet_windows.py:445 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/quiet_windows.py:445 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/supply_hold.py:154 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/supply_hold.py:162 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/wood_fuel.py:187 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/wood_fuel.py:188 CMP_BOUND*2: pinned by mutation-autofix

## Red checks

- `governance / instrument-self-tests`, step "Show the self-tests outside tools/audit/seat/ refusing their own fixtures", red at f8c046b00e: `enumerate.py --self-test` refused config_flow.py:1216, an entity selector outside an `_F` row. Repaired here. Cause: moving the three credential fields off the options page put their widgets in a plain dict, which the entity census does not read. Process state (c): the handoff process was followed and did not show it. `ci_predict.py`'s step replay, which reaches this step by the file name `enumerate.py` carries, runs only with `--record-self-tests`, and a scoped prepr does not pass that. Cheaper detector: `python3 tools/audit/enumerate.py d1-inputs`, seconds, on any diff to `config_flow.py`; and the new check in `tests/config_flow_steps.py`, which the scoped gate already selects.
- `tests / mutation`: red until the sites under `## Unpinned sites` are pinned. `python3 tools/pr/ci_predict.py --base origin/main` names them before the push.
- `tests/stress.py`: passes here, 133 of 133, the sweep at 66.55x against its 68.54x budget. At 3d77c9a95c it read 71.06x to 73.42x on another machine, where unmodified main read 70.73x and 73.91x, so CI's machine may land on either side; no cost is attributed to this branch.
- All 83 `instrument-self-tests` steps `tools/ci/selftest_scope.py select --base origin/main` names (main at a1e6856484) pass on 39021e80f0; the two commits after it only re-pin one mutant in the ledger.
- Every other script the scoped gate names passed on 39021e80f0 or on this head; `tests/golden.py` is replaced by `tests/env_drift.py --all` under the drift gate.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
