Fix review: blocked 0f3081820b69d24cf996e7f2ba3a0cce78627712 class-open: axis d12 unenumerated (e.g. emitters: a zone's emitter radiators or floor; DHW: combi type tank_in_tank, external_station, custom; DHW: separate plus wood coil)

bus-nonce: 0ed7179827527bdbe13db4dcc688e65f

Round: first review of #4331 (R11-OWNER-SETUP-PROCESS-VIEW, part P1), at head 0f3081820b69d24cf996e7f2ba3a0cce78627712, against design f60a68b943 section 1 (verdict 62e1ec56).

## Block

The body's `## D12 matrix` lists the rows below as driven by the block (P1-a, the exchanger check, the pipe-graph check), and the round note requires each reachable row's behaviour to be tested. These rows are reachable, and `plant` publishes a different value for each one. No check in the killing script `tests/features_surface.py`, and no committed `coord_*` golden, reads that value. P1-a asserts only part presence and the pipe graph. The exchanger check reads only the default `internal_coil`. The goldens have no combi tank, no wood coil, and `emitter: None` on every zone.

- emitters: `_add_parts` sets `emitter=zone_emitters.get(zone)` (process_plant.py:207). At the head, two zones with `CONF_UPPER_EMITTER=radiators` and `CONF_LOWER_EMITTER=floor` publish `('upper_zone','radiators'), ('lower_zone','floor')`. Mutating the line to `emitter=None` leaves `ALL 785 FEATURE CHECKS (surface) PASSED`.
- DHW, combi type: `_combi_type` (process_plant.py:71) sets `variant`. At the head, `tank_in_tank` publishes `variant: tank_in_tank`. Mutating the line to always return `DEFAULT_DHW_COMBI_TANK_TYPE` leaves the script green.
- DHW, separate plus wood coil: `wood_coil=p.dhw_coil_active` (process_plant.py:184). At the head, the two-tank cell with `CONF_DHW_WOOD_COIL_ENABLED` publishes `wood_coil: True`. Mutating it to `False` leaves the script green.

The repair is a check on each published field at each level of these rows: the emitter per zone at both answers, the variant for every combi type, and `wood_coil` true and false. The tests-only pin delta already planned can carry these checks.

## Findings

- Survivor: process_plant.py:207 `emitter=zone_emitters.get(zone)` -> `emitter=None` is not killed by tests/features_surface.py or any coord_* golden (all goldens carry emitter None). Carry: R11-OWNER-SETUP-PROCESS-VIEW
- Survivor: process_plant.py:71 `_combi_type` returning the default for every type is not killed (no check reads a non-default combi variant; no golden has a combi tank). Carry: R11-OWNER-SETUP-PROCESS-VIEW
- Survivor: process_plant.py:184 `wood_coil=p.dhw_coil_active` -> `False` is not killed (no check or golden reads wood_coil true). Carry: R11-OWNER-SETUP-PROCESS-VIEW
- Survivor: process_plant.py:192 the room heat source's `host="upper_zone"` -> `host="heat_pump"` is not killed: P1-a checks only that the host is a part, and no golden has a room_heat_source. Carry: R11-OWNER-SETUP-PROCESS-VIEW
- Equivalent site: process_plant.py:113 `any(dst == "mixing_valve" for src, dst in b.edges if src == tank)` replaced by `True` survives. On two_tank_4way, `layout_edges` always draws both tanks into the mixing valve, so the clause is redundant there. Either delete it or record it as an equivalent mutant in survivor triage. Carry: R11-OWNER-SETUP-PROCESS-VIEW
- Survivors of features_surface.py that a golden should kill: L160 `wood_boiler` host, L161 the `pump_boiler` role, L186 the `pump_dhw` host and L194 the pv host. Each changes a part field that `coord_all_features.json` or `coord_dhw.json` commits. I did not run `tests/golden.py` against these mutants: one run did not finish within 220 s on this 4-core container. The pin fixer should confirm golden.py kills each one, or pin it in features_surface.py. Carry: R11-OWNER-SETUP-PROCESS-VIEW

## Notes

- Note: design-departure: the function lives in a new `process_plant.py` and is called from `describe_setup`, where section 1 names `topology.py` as its home. The contract (a pure function over config, called from `describe_setup`) holds, and the body gives `module_excess_loc` at its cap as the reason. I judge it not architecture-unsound. Carry: dismissed: contract kept, placement justified by the ratchet
- Note: design-departure: buffer absence reads "no probe and the default volume" instead of "volume key not stored". I verified the premise: the `CONF_BUFFER_TANK_VOLUME` row (config_flow.py:1798) defaults to `DEFAULT_BUFFER_TANK_VOLUME` and is not in `_ABSENT_IS_NOT_DEFAULT`, so it is in `_ABSENT_FALLBACKS`. The body discloses the consequence (a real 35 L tank with no probe reads absent). It is display-only and writes nothing to an actuator. Carry: dismissed: forced by the options flow's stored-state invariant, disclosed

## Evidence

- Killing check at the head: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` gives `ALL 785 FEATURE CHECKS (surface) PASSED`, matching the body (ev/features_surface_head.txt).
- Targeted mutants: ev/mut_driver.py applies one textual mutant, runs tests/features_surface.py, then restores. All 9 mutants survived (ev/mutants.txt). Control mutant: L182 `exchanger="coil"` -> `"jacket"` is KILLED, `1 of 785 FEATURE CHECKS (surface) FAILED`, so the driver does detect a kill.
- Goldens: I read the `plant` in each of the six coord_* fixtures at the head. None has a combi tank or wood_coil true, and every zone has emitter None.
- Body's mutation claim (140 drawn, 0 survived, by mutant_run.py) not re-run. mutant_run's operator set does not draw the field-value mutants above, so a run with no survivors does not show these fields are tested.
- Vacuous probe (round note): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- Claims: `env_drift.py --all` against 1a50e099de prints `NO UNCLAIMED DRIFT: 57 scenario(s)` and `NO STALE FIXTURE: 57 committed fixture(s)` (ev/env_drift_tail.txt).
- VERSION, manifest version and RELEASE_NOTES.md are untouched in the three-dot diff.
- Merge: `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge_tree.txt).
- CI: GitHub `gate` and `tests / mutation` are red, and classify prints `WAIT ... pending: gate red: none` (rc 3, ev/classify.txt). The cloud CI ref ciproxy/4331-0f308182 reads `VERDICT: PASS` at this head (ev/ciproxy_RESULT.md). The body's `## Red checks` answers `tests / mutation`. The block does not rest on CI.
- Not re-derived: the body's 46-site unpinned list, the archscore dS, and the structure and doc_claims figures. figure_lint in the packet resolved 8 of 8 commands.
- Finder's harness: none named (owner feature). The design's acceptance items moved to P2 are carried in the body.
