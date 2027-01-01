"""Builds REPORT.json and REPORT.md. Run: python3 build_report.py"""
import json, pathlib
D = pathlib.Path(__file__).parent
V = []
def v(id, vote, severity, value, metric, method, attacks, rep, ind, reach, cls, seam):
    V.append(dict(id=id, vote=vote, severity=severity, value=value, metric_definition=metric, method=method, attacks=attacks, reproduced=rep,
                  independent_value=ind, reachable=reach, **{"class": cls}, seam_rule_enumerates=seam))
v("D12-s1-01", "verify", "medium", 7,
  "hours of a followed 24 h day at -12 degC mean in which the mapped hot-water set-point entity stands at 30 degC or lower, dhw_enabled false, duty control on",
  "V1: dhw_off_writes.py as its header says. V2: v01_v02_dhw_off_day.py, own closed loop (own prices, weather and a 200 L tank the pump heats by its set-point and whose sensor is fed back), sharing no code with the finder's.",
  "What the house does wrong: on a pump that does heat a tank, duty control writes the tank's set-point although the option says hot water is not handled; the owner's 50 degC is replaced in 24 of 24 h (55 on idle steps, 30 or less while the house is heated). Consequence grows with cold and use: at -12 and +3 degC with 6 kWh/day drawn the tank never went under 40 degC (0 h, min 47.1); at -20 degC with 12 kWh/day drawn the set-point stood at 30 or lower for 23 h and the tank was under 40 degC for 18 h (min 23.1), against 0 h (min 48.2) with the perturbation. What stops it today: three non-default facts must meet (pump duty control, default off, set to control; the set-point mapped; hot water off), which is why it is not high. Null: duty off 0, observe 0, unmapped 0 writes. Not a grid artefact: 8 of 8 cells each write, dropping any leaves all. Same ignored option as D12-s1-02 and D12-s1-71, other modules; fixing one leaves the others. The finder's 9 h and my 7 h are the same metric on different weather and prices.",
  "written 8 of 8 houses, perturbed 0; parked 9 h cold, 5 h mild, perturbed 0; null 0 and 0; load1 2.43, thread_factor 1.00",
  "7 h at 30 degC or lower (-12 degC), 1 h (+3 degC), 23 h (-20 degC, double draws); perturbed 0 h in all three",
  "yes: real options flow offers dhw_setpoint_entity with no condition on dhw_enabled, and the write is an ordinary number.set_value; no stub divergence in tests/ha_contract.py touches it (read, not run on a real core)",
  "P2 (one fact, a guard at one seam missing at its sibling: _row_mode reads dhw_enabled, desired does not)",
  "within pump_arbiter.py yes: it lists _dhw_write, _dhw_target, _dhw_gate_c and both bounded rows (13 lines); it does not list _row_mode, which the fix scope names, nor any write of an off part outside this file")
v("D12-s1-02", "verify", "low", 5,
  "entity set-points, of 35..65 degC in 5 K steps (7), at which the repair dhw_setpoint_below_disinfection stands after one refresh with dhw_enabled false",
  "V1: dhw_off_repair.py as its header says. V2: the `repair` part of v01_v02_dhw_off_day.py, a sweep over the set-point with duty control off.",
  "What the house does wrong: nothing by itself; the owner gets a standing repair about hot water they switched off, and its Fix writes 60 degC. What stops harm: the write needs the owner's press. Attack: the set-point field's own help text says a repair offers to raise it, so the owner was told; that text does not say it also holds with hot water off, while the option's text says the other fields only apply when it is on, and two sibling checks in the file read dhw_enabled. That keeps it low, not void. Hot water off gives the same 5 of 7 as hot water on, so the option has no effect at all. Null: unmapped 0; 60 and 65 degC 0. Overlaps D12-s1-71: gating legionella_cycle_active would only lower the floor here from the disinfection temperature to the hot-water minimum, not end the repair.",
  "raised 8 of 8 (observe) and 8 of 8 (control), Fix writes 60 in each; perturbed 0; null 0 and 0; load1 1.95, thread_factor 1.00",
  "5 of 7 with the option off, 5 of 7 with the option never configured; perturbed 0 of 7",
  "yes: evaluate() runs on every refresh with no condition, repairs are core Home Assistant; the stub's issue registry is marked unverified or simplified in tests/ha_contract.py, which does not affect whether the issue is asked for",
  "P2 (two siblings in the same file carry the guard)", "yes: the grep lists all three checks and shows that only _dhw_start (137) and _dhw_maximum (229) read dhw_enabled")
v("D12-s1-71", "weaken", "low", 0,
  "hours, of 10 after the hot-water option goes off in the middle of a real cycle, in which the disinfection switch still stands on; and available entities carrying a legionella/window/hold attribute with hot water off",
  "V1: h71 as its header says. V2/V3: v71_toggle_off.py: the integration opens the cycle itself, the option is switched off, a new coordinator loads the store, hourly refreshes; then every platform's entities are read.",
  "The property is wrong as claimed (4 of 4 signals, to 0 when gated), but the consequence claimed for medium does not appear. The finder puts the running cycle in by hand and counts it as still active after one call; in a real life the shipped code turned the switch off at the first refresh and did not open another (0 of 10 h on, writes on, off), the same as with the property gated; with hot water kept on the same harness reopens it (2 of 10 h), so the harness can see it. A house that never had hot water: 0 switch writes in 12 refreshes. Entities: 0 of 2 carriers are available (has_hot_water also disables them by default), against 5 of 5 with hot water on. The hot-water planner is not reached with the option off (optimizer dispatch). The perturbation replaces the property by False, so its 0 follows by construction; my gated arm patches the real expression instead. What is left: false values in the coordinator's data and the golden fixtures (coord_minimal records cycle_active true beside dhw_enabled false), one log warning about a cycle that missed its temperature, and an input to the floor of D12-s1-02. Not separated: a switch that never reads back, and the opt-in elastic legionella branch of _dhw_plan_fields.",
  "baseline_leaked_signals 4, perturbed 0, extra view fields 3, null control 1; load1 1.95, thread_factor 1.0010",
  "0 of 10 h switch on after the option went off (gated 0, option kept on 2); 0 of 2 carrying entities available (option on 5 of 5); due_in_hours 15.0, gated none",
  "the flag yes, on every default install without hot water; the harm no: no wrong actuator state and no available entity in the real lifecycle",
  "P2 (dhw_enabled is checked at five readers and missing at the others)",
  "partly: it lists every reader of the property, guarded and unguarded; it misses the window and hold fields of _dhw_view that the property text also names, and boost.py's reader of the due hours")
v("D12-s1-73", "verify", "low", 3,
  "non-required fields of config_flow.py whose selector is an entity selector (read from the syntax tree) without a present/absent axis in enumerate.population_axes",
  "V1: h73 as its header says. V2: v73_entity_fields.py reads the _F(...) calls by syntax tree and by selector, not by name ending; the perturbation widens the pattern in the population spec itself.",
  "The same three fields by another route, of 67. What a developer meets: the census says 240 of 240 levels while three slots a user can map are never drawn; no household effect. The second half is mostly by design: of the 41 levels without a witness 35 belong to axes product_reads.py's own comment names as having no observable in the stub (language, units, Home Assistant versions, operation mode) and it prints `no witness` rather than claim them; only 6 (tank_volume, house_size) are not in that note. Null: 0 missing among fields ending in _ENTITY. Leave-one-out: each of the three is missing on its own. One loop-built field row is not read by my tree walk.",
  "omitted 3, perturbed 0; unwitnessable 41 levels on 10 axes, 38 with tank_volume mapped; load1 1.95, thread_factor 1.0000",
  "3 of 67 fields, perturbed 0; 41 levels of which 35 documented",
  "not a run-time path: an audit instrument; the three fields themselves are reachable in the real options flow",
  "nearest I2 (a measured scope diverges from the real one); no class names a census that omits members",
  "yes for the three fields, but it is the finder's harness, a one-line name pattern: a field whose constant ends otherwise would escape it")
v("D12-s1-74", "refute", "low", 0,
  "modules of the package failing to import in real Home Assistant 2026.12.4, in an environment that starts without paho-mqtt, after Home Assistant's own loader has handled the integration",
  "V1: h74 in stub mode and with --real. V2/V3: v74_real_ha_requirements.py on a real homeassistant==2026.12.4 without paho: bare import; the user config flow started through hass.config_entries; the same with mqtt taken out of after_dependencies.",
  "The 11 is real for a bare import and is not what an install does. Home Assistant resolves the requirements of an integration's after_dependencies as well as its dependencies before it imports it (homeassistant/requirements.py line 194): in the loader arm it asked for and installed paho-mqtt==2.1.0, the config flow opened its form and 0 of 159 modules failed. With mqtt removed from after_dependencies it installs no paho, the flow fails with UnknownHandler and 11 fail again, so the manifest line the finding calls insufficient is what makes the import work. mqtt needs not be set up or enabled for this. What is left: an install told to skip package installation, or one that cannot fetch the package, and a bare import in a developer's environment; not measured here beyond the bare arm. Harness note: as delivered h74 stops with a UnicodeDecodeError here, because the unpacked tree holds macOS `._*.py` files; it was run from a copy without them. http was marked as loaded for the flow in my harness, both arms alike.",
  "stub mode 11, perturbed 0, null 0 (load1 2.22); --real on 2026.12.4 11, perturbed 0, null 0 (load1 4.40); thread_factor 1.0000. 2025.6.0 was not re-run",
  "0 through the loader; 11 bare; 11 with mqtt out of after_dependencies; load1 2.43, thread_factor 1.000",
  "no, through Home Assistant's loader on 2026.12.4; only by importing the package outside it or with package installation skipped or failing",
  "not P11: real Home Assistant was asked and the oracle left out its loader; nearest none",
  "yes: the 5 module-level imports of after_dependencies (mqtt 1, recorder 4) are all listed")
exec((D / "vote72.py").read_text())
order = ["D12-s1-01", "D12-s1-02", "D12-s1-71", "D12-s1-72", "D12-s1-73", "D12-s1-74"]
V.sort(key=lambda x: order.index(x["id"]))
(D / "REPORT.json").write_text(json.dumps({"unit": "verify-D12-1", "votes": V}, indent=1, ensure_ascii=False) + "\n")
md = ["# verify-D12-1: round 13, D12, six findings", "", "Harnesses: `v01_v02_dhw_off_day.py` (01, 02), `v71_toggle_off.py` (71), `v72_mutants.sh` (72), `v73_entity_fields.py` (73), `v74_real_ha_requirements.py` (74). Counts throughout; load1 is quoted, and no vote rests on a timing.", ""]
for x in V:
    md += [f"## {x['id']}: {x['vote']}, {x['severity']}", "", f"- Number: {x['value']}. Metric: {x['metric_definition']}.", f"- Method: {x['method']}", f"- Reproduced: {x['reproduced']}", f"- Independent: {x['independent_value']}",
           f"- Attacks: {x['attacks']}", f"- Reachable: {x['reachable']}", f"- Class: {x['class']}", f"- Seam rule: {x['seam_rule_enumerates']}", ""]
(D / "REPORT.md").write_text("\n".join(md))
