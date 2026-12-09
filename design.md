# R11-OUTSIDE-HYBRID-SOURCE-P2: the priced source in the objective, and its options (architect note, round 3)

Designer seat. Base 436c55a4913155fc251a3926521774a4dda3fc29; no predecessor handoff head (`after` is empty). Round 2 was 2c2350fbf1 at base 8ce7daeccd; the production diff between the two bases is `optimizer.py` only (`git diff --stat 8ce7daeccd 436c55a491 -- custom_components`: 28+/30-, `_resolved_runs` / `_lbfgsb_run`, #4180), a site this note cites by no line, so every coordinator, learning_freeze and dhw_learning line below is measured at 436c55a491. This round answers design-verdict 64957b693e (`revise 2c2350fbf1 class-open`): point 1 by adopting the parent's D8 kind for kind (section 4a, and section 6's owner decision now lists every site D8 reaches, with no narrowing settled); point 2 (a) to (d) in section 4a's per-site table, the walk widened to the reviewer's enumerator in section 5; fixer notes dr2-probe and dr2-nounit in section 3a. Round 2 answered design-verdict 6c1c4dc7fe (round-1 points 1 and 2, fixer notes dr1-bench and dr1-proto); those answers stand. Part 1 merged as #4106. Parent design: design/r11-outside-hybrid-source 4f7c96badd (verdict b1dd93f5df); its D1 to D9, invariants (i) to (vii) and saving decision (a) stand. Request: issue 4001 by Markus8510, read as data; credit Markus8510 and issue 4001 in every commit message and body. No finder harness: outside request. The reporter's attached document (comment 2026-12-02 20:29Z) returns 403 to this seat; the owner's reply of 2026-12-03 09:24Z states the two requests, and section 3 builds them from that text.

## 1. What holds at the base

- The source field is `WeatherSeries.second_source`, a `SecondSource` (`valve_store.py`), copied by `from_horizon`; `source_steps` and `source_track` give the per-step source and its track. Nothing passes one yet: `git grep -n second_source -- custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/coordinator.py custom_components/heatpump_optimizer/dhw_planner.py` prints nothing.
- Arms (carries 1dbaf4b7, 1f71bcea): `arm_through` scores each arm with `objective`; `_lowest_arm` ships the lower by `_better_objective`. The fuel goes inside `objective` and `_cost_terms_batch`, never after `_lowest_arm`. Control: `tests/features_plan.py` "the branched solve scores the operand and the unpriced arm exactly as each runs alone".
- COP (carries 2ac4c7cc, 98dbea8f): pump heat is priced by the kernel through `params.cop_map`: `compute_cop` at the step's flow, `marginal_cop` for stored heat. Part 2 adds no COP law. The terminal cap compares the source's cost with `_refill_price` over `marginal_cop` at the buffer's end temperature (with `_refill_law`'s derate); the diagnostics' pump heat cost is price over `compute_cop(outdoor, humidity, flow_temp=planned tank)`, derated by `wood_fuel._derated`. `lift_factor` is the COP watch's normaliser (`_watch_lift`, its only caller), not a price: multiplying `compute_cop(flow_temp=…)` by it would count the lift twice. Part 3 pins the watch's divisor unchanged by source delivery.
- Detector: `_external_heat_config` enables `ExternalHeatDetector` only under `wood_furnace_on`, and D7 refuses the mode with the wood group, so on a valid hybrid configuration the detector is off with no code.
- Cooling: the optimizer has no cooling physics; under `pump_arbiter.cooling_mode` the plan is let go.

## 2. Part 2, owner `optimizer.py`

- `ForecastSeries` and optimizer's `_Horizon` gain two optional fields: the `SecondSource` and a per-step cost (money per kWh of heat). None is off.
- `_horizon_weather` puts the source into the `WeatherSeries`. `_compute_baseline_power` clears it on entry, the one exclusion (parent D3).
- `objective`: fuel = Σ cost × source track × dt from the trajectory it already simulates, in the same summand and weight as `energy_cost`. `_cost_terms_batch` reads the batch source key in the same addition order, bit for bit per row.
- `_terminal_cost` and `_terminal_cost_batch` cap a kWh's refill value at the source's cost when the source is available at the last step.
- `_replay_end_state` passes the step's source to `simulate_step` as it passes `external_heat_kw`.
- `OptimizationResult` gains the fuel cost (never in `predicted_cost`) and the source kW schedule; None when off.
- `dhw_planner.py`'s `_Horizon` Protocol (dhw_planner.py:317) does not gain the fields: nothing in `dhw_planner.py` reads the source (the grep above), and pricing pump hot water against it is the parent's part 5. Part 2's pin: that grep still prints nothing at its head. (Fixer note dr1-proto.)

Flow: `SolveInputs` → `_horizon_weather` → `_solve_space` / `arm_through` → `objective` (fuel inside) → `_lowest_arm` → result; every other simulation of the shipped plan reads the same weather (invariant vii).

Lost: fuel added after `_lowest_arm`. The arms would rank on electricity and publish electricity plus fuel; the control check fails by construction.

## 3. Part 3, owner: new module `hybrid_source.py` (no Home Assistant imports); `coordinator.py`, `config_flow.py`, `switch.py` call it

The parent's part 3 unchanged (options, D7 refusals, entity reads, `_replay_step`'s interval replay, the freeze row, the hot-water flag, payload block, sensor, `describe_setup`, `docs/configuration.md`), plus the reporter's two requests (carries 9a8aed07, the issue-4001 requirement). The integration commands no boiler.

- **Boiler on/off** (`HybridSourceSwitch`, `_KeyedSwitch`, key `hybrid_source`). Off is a definite "not available": the series is None, the solve is today's arithmetic, no freeze row. Availability = this flag AND the availability entity when one is mapped.
- **Manual control** (`HybridManualSwitch`, key `hybrid_manual`). On suspends the mode: no series, fuel or block; every solve is the mode-off solve bit for bit. Nothing models the boiler then, so the freeze row treats it as unknown availability (section 4).
- Both switches exist only when the mode is configured. Cooling resolves the source unavailable, reason `cooling`.

**State owner (verdict point 2).** No switch restores itself (no `RestoreEntity` under custom_components); the pattern is `AwaySwitch` → `async_set_away` → `away.persist_override` → the module's own store. The two flags follow it exactly:
- Owner: `hybrid_source.py` holds `HybridFlags(enabled: bool, manual: bool)` and the store helpers `persist_flags` / `restore_flags`, written through `store.save_held` and read through `store.load_mapping`, as `away.py` does.
- Store: one new entry in `store.DOMAINS`, `"hybrid_source": {"enabled": _FLAG, "manual": _FLAG}`; the loader's domain check, `_NEWER_ON_DISK` and the bad-read prelude apply unchanged.
- Writer: one coordinator method, `async_set_hybrid_source(enabled=None, manual=None, *, refresh=True)`, the only writer, registered `"core"` in `tests/seam_map.json` beside `async_set_away`. The switches call it and hold no state; `is_on` reads `coordinator.hybrid_flags`. No second write path exists into state another module owns.
- Restore: `async_setup` awaits `restore_flags` only when the mode is configured.
- Defaults: fresh install, and a store that predates the key or is missing, unreadable or newer: `enabled=True`, `manual=False`, so a configured mode runs on its availability entity alone, as round 1's switch-less part 3 would. A mode that is unconfigured neither reads nor writes the store (null: no `hybrid_source` file is created).

Lost: one three-state select (auto, on, off). `select.py` does not exist at the base; a new platform and its golden entity lists would be needed. Lost: `RestoreEntity` on the switches; it would be the only restoring entity and the coordinator would read state from the entity layer, the reverse of every other switch.

## 3a. Part E, owner `external_heat.py`: the external-heat reading by unit (brief carries 0(1) and 1, row 15)

`_external_heat_override` (coordinator.py:5079, reading `CONF_EXTERNAL_HEAT_ENTITY` and returning `probe.value > 30.0` at :5124) tests any number above 30.0 as a flue temperature, and `ExternalHeatConfig.override` makes a False authoritative: a boiler power sensor reads 12 kW as off and 31 W of standby as on. Part E moves the interpretation into a pure function `external_heat.reading_of(value, unit)`, `_external_heat_override` only passing the state's `unit_of_measurement` (fixer note dr2-probe):
- a temperature unit, or no unit with a value outside {0, 1}: the flue test as today (> 30 °C, °F converted);
- a power unit: `inputs.normalize_power_kw(value, unit)` (inputs.py:365) gives kW; on above `EXTERNAL_HEAT_POWER_ON_KW` = 0.1 (100 W: above the reported 31 W standby, below any firing boiler's minimum modulation), in `const.py`; a power unit `normalize_power_kw` returns None for is the unreadable branch below;
- no unit and value in {0, 1}: off / on;
- an energy or other unit: ignored, the warning already logged for an unreadable probe.

No unit and a wattage outside {0, 1} (fixer note dr2-nounit): it cannot be told from a unitless flue probe, which the null control must read as today, so it takes the flue branch. Pinned by test: unitless 1200 reads on, unitless 12 reads off, each exactly as at the base; `docs/configuration.md`'s external-heat paragraph says a power sensor must carry its unit. Lost: logging it as unreadable, which would break every unitless flue probe at the base.

Null: a °C flue probe on a wood install reads exactly as at the base (goldens byte-identical). Hot file `coordinator.py` is a single call-site line. Lost: an option asking the user for the probe kind; the unit is already on the state, and an option adds a config-flow step every install answers.

## 4. D12 matrix (`python3 -I tools/audit/enumerate.py d12-cells`); each row's behaviour is pinned by a test of the part named

| axis, level | behaviour | part |
|---|---|---|
| null: mode unconfigured, every cell | plans, payload, entity set, freeze reasons byte-identical; goldens byte-identical; no store file | 2, 3, E |
| layout single_tank_valve, two_zone_mode off/on/auto | priced; zero capacity = off bit for bit | 2 |
| layout no_valve, valve_upper_direct_slab, two_tank_4way, slab_shunt | refused with an error key each; a stored mode inert, reason published | 3 |
| wood tank entities present (wood group) | refused with the mode; detector stays off | 3 |
| emitter floor / radiators | spread option drives W; both priced | 2 |
| tank_volume min/default/max; buffer temp present/absent | store share from the modelled tank; absent uses the state estimate | 2 |
| combi_tank each level; DHW entities present/absent | hot-water figure unchanged or the moved figure named (n3); flag owner/not owner | 2, 3 |
| mixing_valve_mode each; valve_write_target flow/indoor | source kWh with and without the hold-candidate pass (n1) | 2 |
| compressor_modulation each | zero steps on source-cheaper hours reach the pump as today's zero steps | 2, 3 |
| climate cells | cooling: unavailable, reason `cooling`; others priced | 3 |
| control surface: pump switch present/absent; heat_curve_target_kind; ECL110 MQTT; pump_duty_mode; operation_mode | the mode changes only the schedule; a hybrid zero step writes what today's writes; observe/off write nothing | 3 |
| cost entity absent/fresh/stale; availability entity absent/on/off/unknown/stale | number / entity / number; always / on / off / frozen-unavailable ×2 | 3 |
| switches: enabled on/off × manual on/off; store fresh / predating / unreadable | off: today's plan, no freeze; manual: mode-off plan, frozen as below; defaults `True`/`False` | 3 |
| CONF_INDOOR_TEMP_ENTITY present / absent | present: every site of section 4a over it behaves as its row (D8: refused while the source delivers, manual is on, or availability is unknown/stale); absent: no `<problem>:<key>` reason (absent keys never enter `Facts.unusable`), the room-reading learners learn nothing as today (`learner_room_unread`), and the hybrid row still freezes the space-heat sites | 3 |
| CONF_POWER_ENTITY present / absent | present: :1139 CEILING admitted; :9771 and :5290 refused; :1270 raised but read by `_freq_fold_blocked` only for a `:` reason, so the kW-per-Hz map folds as at the base; :9764 refuses the defrost settle (:9854) while delivering; absent: ceiling, map and defrost learn nothing as today | 3 |
| CONF_OUTDOOR_TEMP_ENTITY present / absent | :975, :5290, :5645, :5799, :10809 refused by the hybrid row; :9391 raises it (snapshot health, section 4a); absent adds no sensor reason and the hybrid row still applies | 3 |
| CONF_THERMAL_POWER_ENTITY present / absent | :5290, :5645, :5799 refused; present makes :5290 `METERED_SPACE_HEAT`, refused under D8 as `SPACE_HEAT` is | 3 |
| two_zone_mode on × CONF_LOWER_FLOOR_TEMP_ENTITY present / absent (verdict 2a) | present: the lower-floor coefficient (:5799-5801, `SPACE_HEAT` over indoor, outdoor, lower floor, thermal power) refused while delivering, manual or unknown/stale; absent, or two_zone off: :5797 returns before the predicate, as at the base | 3 |
| CONF_BUFFER_TANK_TEMP_ENTITY present / absent | :5543 (kindless, so `ROOM_AIR`) refused while delivering, manual or unknown/stale, which covers the parent's r6 buffer refusal; absent: the buffer learner learns nothing as today | 3 |
| CONF_DHW_TEMP_ENTITY present × hot-water flag owner / not owner (verdict 2c) | `PLANT` (:9924, dhw_learning.py:442): refused while the modelled source charge into the DHW tank is above zero (owner and delivering), so not owner never refuses it; `TANK_DRAW` (dhw_learning.py:447, :474): refused while the source owns hot water and is available, admitted when not owner or unavailable; `charge_open` at :474 unchanged and ranked before the hybrid row | 3 |
| CONF_DHW_TEMP_ENTITY absent | `PLANT` and `TANK_DRAW` sites are not reached (no reading), as at the base; the flag is still offered and changes only the plan | 3 |
| configured key unusable (any of the seven) | `<problem>:<key>` wins: `_shared` runs before `_ADDITIVE`, where the hybrid rows sit after `away_recovery`, so they never mask a sensor reason | 3 |
| `Sample.DELIVERED_RATIO` (:9740-9741) | admitted: it skips `_shared` and no hybrid row lists its kind | 3 |
| `Sample.CEILING` (:1139) | admitted under every switch state: no hybrid row lists its kind | 3 |
| CONF_AWAY_PRESENCE_ENTITY present / absent | away resolution and its recovery estimate (`_recovery_off_loop` → `away.estimate_recovery_hours`) unchanged by the mode, pump-only; part 3 prints the recovery hours with and without the source on one fixture (n6) and passes no capacity | 3 |
| CONF_HOLIDAY_CALENDAR_ENTITY present / absent | feeds `holiday_dates`, not `resolve`; the mode reads neither, plan byte-identical to mode-off on holiday days apart from the source's own pricing | 3 |
| CONF_EXTERNAL_HEAT_ENTITY present, °C flue / W or kW power / 0-1 numeric / absent | flue as today; power on above 100 W; 0/1 as off/on; absent as today. `external_heat_kw` unchanged by the hybrid mode; docs say not to map the boiler there | E, 3 |
| generic external source on a non-wood install (brief carry 0(3), row 12) | `wood_heated` is None (coordinator.py:9890, `wood_furnace_on` false), `ledger.py` books no wood-free row, `topology.py` draws no wood tank, `saving_includes_wood` false, the detector (sized by `wood_tank_volume_l`) off; null on a wood install: each unchanged | 3 |
| supply temp present/absent; valve outlet, floor return, flow meter, heat energy, thermal power present | `_watch_lift` divisor unchanged. The outlet, return and flow learners call no freeze predicate (section 4a's enumerator), so no hybrid row reaches them; part 3's synthetic season prints each one's fit with and without source delivery, and a fit that moves is a stop back to the designer, not a silent row | 3 |
| PV surplus, grid fee, capacity tariff, price_source | fuel term independent of `_energy_cost_fn`'s split | 2 |
| language en / de / sv | part 3's switch, sensor and error keys land in `strings.json` and all three of `translations/en.json`, `de.json`, `sv.json`; `tests/features_surface.py` and `tests/entities.py`'s catalogue checks read each | 3 |
| surface card | part 3 changes no card code: the block is read by the sensor and diagnostics; `tests/card.mjs` renders a payload with the block equal to one without. The card's fuel display lands with part 4's saving | 3 |
| surface blueprints (five) | none reads a hybrid key; `notify_wood_cheaper_window.yaml` reads the wood alert, off on a hybrid install by D7 | 3 |
| docs/setup.md supported-installs (brief carry 2) | the mode adds an install gate, so part 3 regenerates the block with `python3 -I tools/audit/enumerate.py d12-installs --markdown` in the same pull request | 3 |

The remaining `d12-cells` sensor levels are closed by one line: part 3's new code reads the mode's two entities and, through `learning_freeze.reason`, the seven keys the predicate's callers pass (CONF_INDOOR_TEMP_ENTITY, CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_BUFFER_TANK_TEMP_ENTITY, CONF_DHW_TEMP_ENTITY; section 4a's enumerator); `git grep -n -o "CONF_[A-Z_]*" -- custom_components/heatpump_optimizer/hybrid_source.py` at part 3's head prints only the mode's keys, and no other key reaches its rows.

## 4a. The freeze rows are D8's, site by site (verdict points 1 and 2)

Round 2's rows admitted COMFORT, OCCUPANCY and every kindless call; that narrowed the parent's D8 (design/r11-outside-hybrid-source 4f7c96badd, design.md:37-40) without saying so. This round withdraws the narrowing: part 3's rows are D8 as written, and any narrowing is an option inside section 6's owner decision, not a settled row.

Rows in `learning_freeze._ADDITIVE`, after `away_recovery`, reading `Facts` only (new fields filled by `_freeze_facts` from `hybrid_source.py`; no call site changes, so the injected `DhwProfileLearner._frozen` (dhw_learning.py:177), bound to `_learning_frozen` at coordinator.py:3780, reaches them unchanged):
- `hybrid_source` on `ROOM_AIR`, `OCCUPANCY`, `COMFORT`, `SPACE_HEAT`, `METERED_SPACE_HEAT`: raised while the executed interval's modelled source heat is above zero, manual is on, or availability is unknown or stale (carry r2).
- `hybrid_store_charge` on `PLANT`: raised while the modelled source charge into a store is above zero (carry r6).
- `hybrid_owns_dhw` on `TANK_DRAW`: raised while the source owns hot water and is available.
- Not listed: `CEILING`, `DELIVERED_RATIO`. Mode off or enabled off: every field false, reasons byte-identical to the base.

Enumerator (the reviewer's, read with continuation lines): `git grep -n -E "_learning_frozen\(|learning_freeze\.reason\(|self\._frozen\(" -- custom_components` at 436c55a491. boost.py:523 is a definition and :3493 fills `Facts.boost`; neither is a call.

| site | keys | kind | under D8 while delivering / manual / unknown or stale |
|---|---|---|---|
| coordinator.py:975 | outdoor | SPACE_HEAT | refused |
| :1139 `_ceiling_frozen` | power | CEILING | admitted |
| :1202-1203 span close | none, `Facts()` | SPACE_HEAT, evidence `unplanned_charge` | the hybrid rows read facts only, so with empty `Facts()` they cannot raise here (verdict 2d); its cycles' facts are already ANDed into `clean` (the comment at :1201), so the hybrid rows reach the span through its cycles, so a span holding one hybrid-frozen cycle closes not clean. Pinned by that test |
| :1270 `_freq_fold_blocked` | power | ROOM_AIR (kindless) | raised; the caller blocks only on a `:` reason, so the compressor's kW-per-Hz map folds as at the base. Pinned: the map folds on a delivering interval |
| :5290 | power, outdoor, thermal power | SPACE_HEAT / METERED_SPACE_HEAT | refused |
| :5543 buffer cooling | buffer temp | ROOM_AIR (kindless) | refused |
| :5645-5647 house replay (verdict 2b) | indoor, outdoor, thermal power | SPACE_HEAT | refused |
| :5799-5801 lower floor (verdict 2a) | indoor, outdoor, lower floor, thermal power | SPACE_HEAT | refused |
| :8999 | indoor | COMFORT | refused |
| :9194, :10733 | indoor | OCCUPANCY | refused |
| :9391 `_inputs_unhealthy` | indoor, outdoor, power | ROOM_AIR (kindless) | raised: snapshot health (:1506, :9416) reads the day unhealthy, so a day with source delivery is no rollback point, as a ventilation day is at the base (ventilation is a `ROOM_AIR` refusal in `_shared`). Pinned, and named in section 6 |
| :9740-9741 | none | DELIVERED_RATIO | admitted |
| :9764 | power | ROOM_AIR (kindless) | refused: the defrost settle (:9854) skips the interval |
| :9771 | power | SPACE_HEAT | refused |
| :9783 accuracy scoring | indoor | ROOM_AIR (kindless) | refused: the lead-prediction score skips the interval |
| :9924 DHW probe | dhw temp | PLANT | refused under a source store charge only |
| :10809 | indoor, outdoor | SPACE_HEAT | refused |
| dhw_learning.py:442 standby | dhw temp | PLANT | refused under a source store charge only |
| dhw_learning.py:447, :474 draws | dhw temp | TANK_DRAW | refused while owner and available |

The parent's "COP sample kept" (D8, `Sample.PLANT`) holds: no COP learner calls with `PLANT`. The COP-adjacent calls in the tree are kindless (:1270, :9764), so D8's `ROOM_AIR` refusal reaches them; :1270's caller ignores it, :9764's does not. Whether to admit :9764 is one of section 6's options.

## 5. Evidence, by file

- **Part 2.** Failing test in `tests/features_plan.py`: pump off where price over COP is above the cost, on below. Measured claim in `dev/audit/harnesses/r11_outside_hybrid_source.py` (new arm): plan total ≤ pump-never and ≤ the request's rule. Nulls: None reproduces every `tests/golden/` fixture; cost zero gives zero pump kWh; the reference with the mode on equals mode off on both solve paths and `reference_day`; each invariant (vii) check. Arms: the control check, plus a mode-on row. A map-on fixture whose terminal cap moves when the map moves. Mutation targets: the fuel term in each twin, the terminal cap, the replay's source argument, the clearing line. Solver work (carry 39b32c0d; fixer note dr1-bench): `dev/audit/harnesses/r11_solve_cost_sweep.py` at the merge base and the head, mode off, zero differing scenarios as the null; then a mode-on arm reported beside the base.
- **Part E.** Failing test in `tests/features.py`: a kW sensor at 12 reads on, at 0.031 off; a 0/1 numeric reads off/on. Null: the °C flue rows of the existing external-heat tests pass unchanged. Mutation targets: the unit branch, the 100 W comparison, the {0, 1} test.
- **Part 3.** Failing test in `tests/features.py`: the manual switch on gives the mode-off plan sha. A test per section-4 row marked 3; the freeze arm on a synthetic season walking every site of section 4a's table (the reviewer's enumerator: `_learning_frozen(`, `learning_freeze.reason(` and the injected `self._frozen(`, continuation lines read) per key present/absent/unusable × source delivering/manual/unknown/stale/off (r2) × hot-water flag owner/not owner for the DHW sites, asserting each row's cell, the span-close test of :1202, the map fold at :1270 and the snapshot-health day at :9391, and mode-off reasons byte-identical to the base. The store: fresh, predating, unreadable and newer files restore the defaults; a toggle persists across a reload through `async_set_hybrid_source`; mode unconfigured writes no file. Churn arm (r1). `tests/config_flow_steps.py` per D7 refusal, the wood group included. `tests/golden/config_flow.json` moves and is claimed in `tests/golden/claimed_drift.txt` for the `VERSION` current at build; any other moving fixture is a stop back here. Mutation targets: the availability AND, the manual bypass, the cooling guard, each hybrid row's place in `_ADDITIVE` and its kind set (dropping any one kind, or adding CEILING or DELIVERED_RATIO, fails a 4a cell), the store-charge and owner-available conditions, the restore defaults.

## 6. Hot files, serial position, routed decisions

- Parts 2 and E in parallel (`optimizer.py`; `external_heat.py` plus one `coordinator.py` line), then part 3 (`coordinator.py`, `config_flow.py`, `switch.py`, `store.py`, `learning_freeze.py`, `tests/seam_map.json`). One owner each.
- New files (`hybrid_source.py`, tests) are classified in a closure or on `tests/closure.py`'s INERT list.
- Structure ratchet: `module_excess_loc` and `class_excess_loc` count `optimizer.py` and `coordinator.py`; pay by a move inside the part, or ask for the raise before pushing.
- decision: owner, open from the parent. D8 as the parent wrote it, which part 3 builds: every site section 4a marks refused idles while the source delivers, manual is on, or availability is unknown or stale. That includes, beyond the house-response learners: the comfort and occupancy learners (:8999, :9194, :10733), the defrost settle (:9764/:9854), the lead-prediction accuracy score (:9783), the buffer cooling learner (:5543), and snapshot health (:9391), so a delivering day is no rollback point. Options the owner may rule instead, none settled by this note: (i) admit COMFORT and OCCUPANCY (they learn the occupant's set-points and presence, not the house's response); (ii) admit the kindless pump-side calls :9764 and :9391 by giving them a kind the hybrid rows do not list. Either is one kind set in `learning_freeze.py` and leaves parts 2 and E unchanged; the fixer builds D8 as written unless the approving verdict quotes a ruling for (i) or (ii).
- decision: owner. "Turn off the boiler automation" is read as suspending the mode, because the integration commands no boiler; boiler actuation would be a new group.

## Carries

- R11-OUTSIDE-HYBRID-SOURCE-P4's pin of the hybrid D7 refusal with the wood group (its carry 1199c51d) moves to part 3; P4 cites part 3's test. Carry: R11-OUTSIDE-HYBRID-SOURCE-P4 (item p2-w6a)
- Part 3 prints `away.py`'s recovery over-estimate with the source and passes no capacity; whether to pass it is decided on that number. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2 (item n6)
- The card's fuel display lands with the saving. Carry: R11-OUTSIDE-HYBRID-SOURCE-P4 (item p2-card)
- Parent notes n1 to n5, r1 to r4 and r6 to r7 bind the fixer of each part as written there. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2 (items n1-n5, r1-r7)
- Brief carries 0, 1 (13a438b3) and 2 (21c7c415) are answered by part E and section 4's rows. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2 (items 13a438b3, 21c7c415)
- Fixer notes dr2-probe (`_external_heat_override`, `inputs.normalize_power_kw`, 0.1 kW) and dr2-nounit (unitless wattage takes the flue branch, pinned) bind part E's fixer as section 3a states them. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2 (items dr2-probe, dr2-nounit)
- The outlet, return and flow learners call no freeze predicate; part 3 prints their fit with and without source delivery, and a moving fit returns to the designer. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2 (item dr3-loop)

Seat tokens: the harness reports none for this seat.
