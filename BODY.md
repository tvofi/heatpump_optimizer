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
- #4704: `pump_arbiter` and `away` read on/off through `inputs.parse_bool`. The supply switch has one reading, `pump_arbiter.supply_on`, over the three domains its slot accepts: a `switch` or `input_boolean` is a flag, and a `climate` is on in every HVAC mode but `off`.

**Repair of the first review (blocked at bc7a794f6e, class-open).**

- The minimum run was lost for a `climate` supply switch in `cool`, `auto`, `heat_cool`, `dry` or `fan_only`, because `inputs.parse_bool` knows only `heat`. `inputs.reads_on` now holds the rule and `supply_on` applies it. `supply_hold._held_for`, the block's mark (`block_link`), `pump_arbiter._pump_off` and `frost_hold.gate` all read it; `supply_hold.switch_reads_on` is gone.
- What changes for a user against main: a full block over a cooling `climate` now records the ON it owes, so the supply comes back when the block ends. The early cut-off now also cuts a `climate` in `heat`; it compared with `on` and never did. It still leaves every other climate mode alone, because the pump may be cooling there.
- #4710's rule is `M8-D_config_reads.py --enumerate`. Every read it returned that parsed a stored value now goes through `EntryConfig`: the thermal model's single fields, the setup view, away, presets, the Modbus pre-fill, the process view, the quiet-window specs and the scenario check. So do three service reads the rule does not see, because it does not know the receiver name `stored`. What it still returns is listed under `## Figures`.
- The thermal model's numeric table (`_tabled_values`) still reads stored numbers raw, and the rule does not return it: its keys are built by name. `entry_config.number_repairs` stores every non-number as what the parse reads, so the two agree on any number but 0. They differ on 0 for two keys. A `dhw_tank_volume` of 0 is no tank to the model and the default to `EntryConfig`, on main as here. A nominal COP of 0 stays 0 in the model and is now the default in `EntryConfig`, whose one reader of it, the Modbus pre-fill, already used the default on main. Sending the table through `EntryConfig` was tried and refused: it gave an install with a 0 l tank a default one, and `tests/cycle_lane.py` caught the second solve. A check in `tests/features_surface.py` now pins the 0 l case.
- Two stored values change meaning, neither reachable from a selector: a wood tank volume of 0 is the default in every reader, and the process view no longer draws a room probe stored as a lone text, which the solve never read. `tests/features_surface.py`'s check of that view is changed to say so; it had asserted the lone text drawn, while `tests/features.py` asserts that `EntryConfig` reads it as no probe.
- Alternatives refused: adding the climate modes to `parse_bool`, because every flag slot shares that vocabulary and `auto` or `dry` from a status sensor would then read as yes; and putting main's comparison back in `_held_for` alone, because the other readers would keep their own.
- The row in `docs/configuration.md` no longer lists price source and weather on the Sensors and entities page.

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

Supply switch, per domain the slot accepts, two minutes into a state (asserted in `tests/block_duty.py`, each state in four spellings):

| supply switch | plan OFF on main | at the blocked head | here |
|---|---|---|---|
| none configured | nothing written | same | same |
| `switch` or `input_boolean`, on | held | held | held |
| `climate` in heat | held | held | held |
| `climate` in cool, auto, heat_cool, dry, fan_only or an unknown mode | held | written at once | held |
| any domain, unavailable or unknown | not held | same | same |

## Head

`27de281a295b5c6eab9898dc1331e1bb68c5778d`, on `92f5094d8d119d2f7345235b01cc74578d380115`, the batch restack of this pull request.

The repair's code is `7b686564d131a90edfc7981746d272fdf66d5a00`; after it come the mutation-ledger rows, a test-stub repair, a merge of origin/main `96384820e3c22d90f23537ab177ff84b990ac895` (clean under the repository's merge drivers; it brings no production change and no file the repair touches) and a rename of one test constant. The scoped scripts ran at the stub repair, `9954ac84af`; `tests/entities.py`, `tests/class_ratchet.py`, `tests/features_surface.py`, `tests/block_duty.py` and `tests/structure.py` ran again on the merge. The first review measured `bc7a794f6e0d47b29be54d0de6f8d6f1a351cb35`.

## Mutation proof

**The repair**, each edit made by hand on its code commit, one at a time, with the script that goes red. An inert edit (a pair of brackets in `_held_for`) stays green.

- `tests/block_duty.py`, "every reader of the supply switch agrees on every state of every domain the slot accepts": `_held_for` by main's rule (the reviewer's survivor); `_held_for` by a bare `parse_bool` (the regression); `reads_on` treating a climate as a flag; `reads_on` treating an unavailable state as a mode; the frost gate comparing with `"off"`; the block's mark comparing with `"on"`; the cut-off cutting any running mode.
- `tests/features_surface.py`, "every reader of a parsed number reads what EntryConfig reads": the setup view's tank volume, the away temperature and the silent-window spec read raw, one at a time; and the wood volume and nominal COP parses put back to `finite_float`. In the same script, "a stored hot water volume of 0 is no tank to the model": the numeric table read through `EntryConfig`.

At the blocked head `92f5094d8d`'s production code, the reviewer's probe loses the minimum run in five climate modes; here in none.

**Before the repair**, `mutant_run.py --probe --diff origin/main...HEAD`, taken at the head the first review measured:

- `PROOF custom_components/heatpump_optimizer/entry_config.py:340 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/hybrid_source.py:524 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

By hand, for the added lines of #4443: deleting `CONF_DHW_COMBI_TANK_ENABLED`, `CONF_DHW_COMBI_TANK_TYPE`, `CONF_BUFFER_TANK_VOLUME`, `CONF_ROOM_SOURCE_A_KIND` or `CONF_ROOM_SOURCE_A_ZONE` from `entry_config._WIRING`, one at a time, each turns the settings-reset check red and names the setups that moved. Publishing the efficiency without its wood type turns the wood view check red, and both edits of the quiet-hours fraction bound (`quiet_windows.py:445`) turn `tests/manual_plan.py` red.

For the setup-only field rows, `tests/config_flow_steps.py` at this head is run on the production files of f8c046b00e, where the weather picker sat in a plain dict: 1 of 1033 checks fails, "every entity picker the setup flow renders is a registry row's, the weather one a weather picker", with `loose=['weather_entity']`; here all 1033 pass. For the merge, reading the stored wood price in `_wood_override_fuel` without `EntryConfig` and `finite_float` stops `tests/features_inputs.py` with a `TypeError` on a text price.

## Null control

Reviewer's probe `climate_switch.py` (sha1 4d07c78c48d4b850c5c2b0ac69ba100d00ec6c4c on the verdict's ref): `min_run_lost` 0 on main, 5 at the blocked head. It calls `supply_hold.switch_reads_on`, which this repair deletes, so here it runs with that one call replaced by `pump_arbiter.supply_on` (sha1 19beb069754e6f689ce30817a9b1271abffdd175): 0. Its controls, `switch` on and off and `climate` heat and off, read the same at all three.

Reviewer's probe `residual_reads.py` (sha1 742914b57a5aace667dbaab341e22faafdcfc178): residual disagreements 2 at the blocked head, 0 here. `M8-D_config_reads.py` at this head: disagreements 0, null disagreements 0.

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
- `python3 tests/features_surface.py`
- `python3 dev/audit/harnesses/features_freeze.py --check`
- Supply-switch seams: the `supply_switch_reading` entry of the P2 owners registry in `tests/entities.py` returns every read of the slot's key or its state object. `supply_on` and `supply_switch` own the reading. The others ask whether a switch is configured, name the entity a write goes to, take the state's age, or (the early cut-off) ask whether the pump runs for heat; each has its reason in the entry. A planted second reading is refused.
- Its input domain: `tests/block_duty.py` drives every domain in `setup_slots.ASSIGNABLE_KEYS` over its states, each in four spellings (as written, upper case, title case, padded); a domain the slot gains without a row there stops the script.
- Option seams: `python3 M8-D_config_reads.py --enumerate`, 48 reads on main at the first review, 33 at the blocked head, 16 here:
  - 13 truth tests, not a parse: `assistant.build_page_gates` (`pv_enabled`), `flow_meter._separated`, `topology._combi_store_probed`, `topology.rank_sensor_gaps`, `process_plant._add_dhw`, `scenario_offer.validate_scenario_input` and `run_options_scenario_step` (`scenario_savings_enabled`), `wood_fuel.wood_fuel_ready`, `thermal_model.learner_room_unread`, `ThermalParameters.from_config` (`heat_pump_supply_temp_entity`) and three in `thermal_model.probe_install`. `tests/entities.py` asserts that a truth test on a stored flag or entity slot answers what its parse does.
  - `thermal_model.probe_install`'s compressor frequency pair, the same truth test joined by `or`.
  - `quick_setup.stored_answers` (`buffer_tank_volume`) asks whether a volume was ever recorded. An unreadable one is no answer there, where the parse is its default.
  - `repairs._offer_schema` (`scenario_entity`) reads what the repair form submitted, not a stored option.
- The `option_reparse` entry beside it refuses a new number parse, or a new `or default` used as a value, of any option `EntryConfig` declares; a planted one is refused.
- `python3 tools/audit/archscore/score.py --diff 92f5094d`: `Architecture score: dS +0.0000 NULL` for the repair alone

## Unpinned sites

The eight sites this repair adds are pinned in this diff by `tests/mutation_table.py --pin-killed --base 92f5094d`, with no survivor. The sites `ci_predict.py --base origin/main` still names were there at the batch restack the repair starts from:

- custom_components/heatpump_optimizer/config_flow.py:3992 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:1248 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:1248 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/sensor.py:1411 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1218 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1218 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1221 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1223 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1378 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1378 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1434 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1448 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1478 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1481 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1481 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1493 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1625 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1630 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1679 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1680 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1682 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1692 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1692 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/topology.py:1619 RETURN_DEL: pinned by mutation-autofix

## Red checks

- First review, `class-open`, on no red check. Process state (c): the handoff process was followed and its evidence did not show the defect. The check added for #4704 drove `switch.*` ids only, and called `switch_reads_on` rather than the gate that uses it. Cheaper detector: the census in `tests/block_duty.py`, which takes its domains from `setup_slots.ASSIGNABLE_KEYS` and adds about 0.1 s to a script the scoped gate already runs, and the two P2 owners entries, which refuse a second reading in `tests/entities.py`.
- `tests/class_ratchet.py` was red at the restack base on `N-swallowed-failure`, as unmodified main then was, with the same set of seams. Main has repaired it since; it passes on the merge in this head.
- `tests/features.py`, "the HASTUB_TZ subprocess suite passed", was red at the restack base: a stub in `tests/dst_checks.py` lacked the `mode` and `action` that `pump_arbiter._leased` now asks. Neither main nor this pull request's own earlier head has either half; two pull requests below it in the batch each bring one. This head gives the stub both fields, and it passes.
- `tests/harness_headers.py`: one row, the CPU bound of `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` (240 s). On this machine it takes 256 s here and 268 s at the restack base, so the machine is over it, not the diff.
- `tests/stress.py`: 132 of 133. The sweep's cost relative to the machine is over its 68.54x budget here on both trees: 71.00x at the restack base, 70.93x and 72.05x at two heads of this repair, the last with another job running beside it. No cost is attributed to this diff; CI's machine decides.
- `tests / typing`: cancelled at adf2db0b14, not failed; the run was superseded. `tests/typing_ruler.py` passes at this head with no mypy error. No cheaper detector exists for a cancelled run.
- `governance / instrument-self-tests`, step "Show the self-tests outside tools/audit/seat/ refusing their own fixtures", red at f8c046b00e: `enumerate.py --self-test` refused config_flow.py:1216, an entity selector outside an `_F` row. Repaired here. Cause: moving the three credential fields off the options page put their widgets in a plain dict, which the entity census does not read. Process state (c): the handoff process was followed and did not show it. `ci_predict.py`'s step replay, which reaches this step by the file name `enumerate.py` carries, runs only with `--record-self-tests`, and a scoped prepr does not pass that. Cheaper detector: `python3 tools/audit/enumerate.py d1-inputs`, seconds, on any diff to `config_flow.py`; and the new check in `tests/config_flow_steps.py`, which the scoped gate already selects.
- `tests / mutation`: red until the sites under `## Unpinned sites` are pinned. `python3 tools/pr/ci_predict.py --base origin/main` names them before the push.
- `tests/stress.py`, before the repair: 133 of 133, the sweep at 66.55x against its 68.54x budget. At 3d77c9a95c it read 71.06x to 73.42x on another machine, where unmodified main read 70.73x and 73.91x, so CI's machine may land on either side; no cost is attributed to this branch.
- Before the repair: all 83 `instrument-self-tests` steps `tools/ci/selftest_scope.py select --base origin/main` names (main at a1e6856484) pass on 39021e80f0; the two commits after it only re-pin one mutant in the ledger.
- Before the repair: every other script the scoped gate names passed on 39021e80f0 or on the head after it; `tests/golden.py` is replaced by `tests/env_drift.py --all` under the drift gate.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

