# verify-D12-1: round 13, D12, six findings

Harnesses: `v01_v02_dhw_off_day.py` (01, 02), `v71_toggle_off.py` (71), `v72_mutants.sh` (72), `v73_entity_fields.py` (73), `v74_real_ha_requirements.py` (74). Counts throughout; load1 is quoted, and no vote rests on a timing.

## D12-s1-01: verify, medium

- Number: 7. Metric: hours of a followed 24 h day at -12 degC mean in which the mapped hot-water set-point entity stands at 30 degC or lower, dhw_enabled false, duty control on.
- Method: V1: dhw_off_writes.py as its header says. V2: v01_v02_dhw_off_day.py, own closed loop (own prices, weather and a 200 L tank the pump heats by its set-point and whose sensor is fed back), sharing no code with the finder's.
- Reproduced: written 8 of 8 houses, perturbed 0; parked 9 h cold, 5 h mild, perturbed 0; null 0 and 0; load1 2.43, thread_factor 1.00
- Independent: 7 h at 30 degC or lower (-12 degC), 1 h (+3 degC), 23 h (-20 degC, double draws); perturbed 0 h in all three
- Attacks: What the house does wrong: on a pump that does heat a tank, duty control writes the tank's set-point although the option says hot water is not handled; the owner's 50 degC is replaced in 24 of 24 h (55 on idle steps, 30 or less while the house is heated). Consequence grows with cold and use: at -12 and +3 degC with 6 kWh/day drawn the tank never went under 40 degC (0 h, min 47.1); at -20 degC with 12 kWh/day drawn the set-point stood at 30 or lower for 23 h and the tank was under 40 degC for 18 h (min 23.1), against 0 h (min 48.2) with the perturbation. What stops it today: three non-default facts must meet (pump duty control, default off, set to control; the set-point mapped; hot water off), which is why it is not high. Null: duty off 0, observe 0, unmapped 0 writes. Not a grid artefact: 8 of 8 cells each write, dropping any leaves all. Same ignored option as D12-s1-02 and D12-s1-71, other modules; fixing one leaves the others. The finder's 9 h and my 7 h are the same metric on different weather and prices.
- Reachable: yes: real options flow offers dhw_setpoint_entity with no condition on dhw_enabled, and the write is an ordinary number.set_value; no stub divergence in tests/ha_contract.py touches it (read, not run on a real core)
- Class: P2 (one fact, a guard at one seam missing at its sibling: _row_mode reads dhw_enabled, desired does not)
- Seam rule: within pump_arbiter.py yes: it lists _dhw_write, _dhw_target, _dhw_gate_c and both bounded rows (13 lines); it does not list _row_mode, which the fix scope names, nor any write of an off part outside this file

## D12-s1-02: verify, low

- Number: 5. Metric: entity set-points, of 35..65 degC in 5 K steps (7), at which the repair dhw_setpoint_below_disinfection stands after one refresh with dhw_enabled false.
- Method: V1: dhw_off_repair.py as its header says. V2: the `repair` part of v01_v02_dhw_off_day.py, a sweep over the set-point with duty control off.
- Reproduced: raised 8 of 8 (observe) and 8 of 8 (control), Fix writes 60 in each; perturbed 0; null 0 and 0; load1 1.95, thread_factor 1.00
- Independent: 5 of 7 with the option off, 5 of 7 with the option never configured; perturbed 0 of 7
- Attacks: What the house does wrong: nothing by itself; the owner gets a standing repair about hot water they switched off, and its Fix writes 60 degC. What stops harm: the write needs the owner's press. Attack: the set-point field's own help text says a repair offers to raise it, so the owner was told; that text does not say it also holds with hot water off, while the option's text says the other fields only apply when it is on, and two sibling checks in the file read dhw_enabled. That keeps it low, not void. Hot water off gives the same 5 of 7 as hot water on, so the option has no effect at all. Null: unmapped 0; 60 and 65 degC 0. Overlaps D12-s1-71: gating legionella_cycle_active would only lower the floor here from the disinfection temperature to the hot-water minimum, not end the repair.
- Reachable: yes: evaluate() runs on every refresh with no condition, repairs are core Home Assistant; the stub's issue registry is marked unverified or simplified in tests/ha_contract.py, which does not affect whether the issue is asked for
- Class: P2 (two siblings in the same file carry the guard)
- Seam rule: yes: the grep lists all three checks and shows that only _dhw_start (137) and _dhw_maximum (229) read dhw_enabled

## D12-s1-71: weaken, low

- Number: 0. Metric: hours, of 10 after the hot-water option goes off in the middle of a real cycle, in which the disinfection switch still stands on; and available entities carrying a legionella/window/hold attribute with hot water off.
- Method: V1: h71 as its header says. V2/V3: v71_toggle_off.py: the integration opens the cycle itself, the option is switched off, a new coordinator loads the store, hourly refreshes; then every platform's entities are read.
- Reproduced: baseline_leaked_signals 4, perturbed 0, extra view fields 3, null control 1; load1 1.95, thread_factor 1.0010
- Independent: 0 of 10 h switch on after the option went off (gated 0, option kept on 2); 0 of 2 carrying entities available (option on 5 of 5); due_in_hours 15.0, gated none
- Attacks: The property is wrong as claimed (4 of 4 signals, to 0 when gated), but the consequence claimed for medium does not appear. The finder puts the running cycle in by hand and counts it as still active after one call; in a real life the shipped code turned the switch off at the first refresh and did not open another (0 of 10 h on, writes on, off), the same as with the property gated; with hot water kept on the same harness reopens it (2 of 10 h), so the harness can see it. A house that never had hot water: 0 switch writes in 12 refreshes. Entities: 0 of 2 carriers are available (has_hot_water also disables them by default), against 5 of 5 with hot water on. The hot-water planner is not reached with the option off (optimizer dispatch). The perturbation replaces the property by False, so its 0 follows by construction; my gated arm patches the real expression instead. What is left: false values in the coordinator's data and the golden fixtures (coord_minimal records cycle_active true beside dhw_enabled false), one log warning about a cycle that missed its temperature, and an input to the floor of D12-s1-02. Not separated: a switch that never reads back, and the opt-in elastic legionella branch of _dhw_plan_fields.
- Reachable: the flag yes, on every default install without hot water; the harm no: no wrong actuator state and no available entity in the real lifecycle
- Class: P2 (dhw_enabled is checked at five readers and missing at the others)
- Seam rule: partly: it lists every reader of the property, guarded and unguarded; it misses the window and hold fields of _dhw_view that the property text also names, and boost.py's reader of the due hours

## D12-s1-72: weaken, low

- Number: 2. Metric: suites, beside the matrix itself, that go red on the one-line production mutation the matrix misses (an internal_coil combi store silently planned as two tanks); and the matrix's own exit under it.
- Method: V1: h72 as its header says. V2: v72_mutants.sh, one-line production mutations of thermal_model.py `_combi_store_values` in scratch copies, run through generality_matrix.py --all and --houses, as shipped and with the axis mapped to `layered`; then features_dhw.py and features_model.py on the same mutant and on the unmutated copy.
- Reproduced: missed rows 36 (external_station 0 of 19, internal_coil 0 of 17), perturbed 0, null tank_in_tank 19 of 19; load1 1.95, thread_factor 1.0000
- Independent: mutant internal_coil: --all exit 0, --houses exit 0, with the proposed fix exit 0; 2 other suites red; mutants external_station and all-layered: --all exit 1, 28 failures; base and fix alone exit 0
- Attacks: The mapping is wrong as claimed: 36 rows named external_station or internal_coil run as two ordinary tanks and the matrix says 73 of 73. Production mutation it misses, file custom_components/heatpump_optimizer/thermal_model.py, the line `if combi_val not in const.COMBI_STORE_VALUES:` widened with `or (combi_val is layered and the tank type is internal_coil)`: --all exits 0 and --houses exits 0 with the base's own counts. Why low and not medium: (1) the matrix's separate combi plants do cover the layered store: the same mutation for external_station, or for every layered store, turns --all red (28 failures each); (2) the rest of the suite sees the missed one: features_dhw.py 2 of 217 fail (base 0 of 217) and features_model.py fails one check the base passes, so this is a hole in one instrument, not a suite gap; (3) no household effect. The proposed fix does not close it: with the axis mapped right the mutant still exits 0, because expected_refusals asks the mutated production property (params.one_store), and accepted rows fall from 11 to 7. The fix needs an assertion on one_store. The --all help text (24h/15m against 6 h / 30 min) is wrong as claimed. features_model.py stops later in both copies on a docs file the scratch copy lacks, so its later checks were not compared. Leave-one-out: each of the two presets is missed in full by itself (0 of 19, 0 of 17).
- Reachable: not a run-time path: a test instrument; the plant it skips is one a user can choose in the real options flow
- Class: N-vocabulary-drift (writer uses the tank presets' words, reader the store modes')
- Seam rule: yes within the file: the axis table, the writer, the refusal check, the right mapping at line 556 and the help text are all listed; it does not reach product_reads.py, whose combi_tank observable is the tank type alone

## D12-s1-73: verify, low

- Number: 3. Metric: non-required fields of config_flow.py whose selector is an entity selector (read from the syntax tree) without a present/absent axis in enumerate.population_axes.
- Method: V1: h73 as its header says. V2: v73_entity_fields.py reads the _F(...) calls by syntax tree and by selector, not by name ending; the perturbation widens the pattern in the population spec itself.
- Reproduced: omitted 3, perturbed 0; unwitnessable 41 levels on 10 axes, 38 with tank_volume mapped; load1 1.95, thread_factor 1.0000
- Independent: 3 of 67 fields, perturbed 0; 41 levels of which 35 documented
- Attacks: The same three fields by another route, of 67. What a developer meets: the census says 240 of 240 levels while three slots a user can map are never drawn; no household effect. The second half is mostly by design: of the 41 levels without a witness 35 belong to axes product_reads.py's own comment names as having no observable in the stub (language, units, Home Assistant versions, operation mode) and it prints `no witness` rather than claim them; only 6 (tank_volume, house_size) are not in that note. Null: 0 missing among fields ending in _ENTITY. Leave-one-out: each of the three is missing on its own. One loop-built field row is not read by my tree walk.
- Reachable: not a run-time path: an audit instrument; the three fields themselves are reachable in the real options flow
- Class: nearest I2 (a measured scope diverges from the real one); no class names a census that omits members
- Seam rule: yes for the three fields, but it is the finder's harness, a one-line name pattern: a field whose constant ends otherwise would escape it

## D12-s1-74: refute, low

- Number: 0. Metric: modules of the package failing to import in real Home Assistant 2026.12.4, in an environment that starts without paho-mqtt, after Home Assistant's own loader has handled the integration.
- Method: V1: h74 in stub mode and with --real. V2/V3: v74_real_ha_requirements.py on a real homeassistant==2026.12.4 without paho: bare import; the user config flow started through hass.config_entries; the same with mqtt taken out of after_dependencies.
- Reproduced: stub mode 11, perturbed 0, null 0 (load1 2.22); --real on 2026.12.4 11, perturbed 0, null 0 (load1 4.40); thread_factor 1.0000. 2025.6.0 was not re-run
- Independent: 0 through the loader; 11 bare; 11 with mqtt out of after_dependencies; load1 2.43, thread_factor 1.000
- Attacks: The 11 is real for a bare import and is not what an install does. Home Assistant resolves the requirements of an integration's after_dependencies as well as its dependencies before it imports it (homeassistant/requirements.py line 194): in the loader arm it asked for and installed paho-mqtt==2.1.0, the config flow opened its form and 0 of 159 modules failed. With mqtt removed from after_dependencies it installs no paho, the flow fails with UnknownHandler and 11 fail again, so the manifest line the finding calls insufficient is what makes the import work. mqtt needs not be set up or enabled for this. What is left: an install told to skip package installation, or one that cannot fetch the package, and a bare import in a developer's environment; not measured here beyond the bare arm. Harness note: as delivered h74 stops with a UnicodeDecodeError here, because the unpacked tree holds macOS `._*.py` files; it was run from a copy without them. http was marked as loaded for the flow in my harness, both arms alike.
- Reachable: no, through Home Assistant's loader on 2026.12.4; only by importing the package outside it or with package installation skipped or failing
- Class: not P11: real Home Assistant was asked and the oracle left out its loader; nearest none
- Seam rule: yes: the 5 module-level imports of after_dependencies (mqtt 1, recorder 4) are all listed
