Design review: approve 3047aee67ef61316321c0c2278324dca55604fb5

Seat: design-reviewer-r11-d12-wood-plant, round 2. Note at 3047aee67e, judged against origin/main 96ddd13eff. `git log 96ddd13eff..origin/main -- custom_components` is empty, so section 1's facts hold. Pull request 4067 is still at 58280d6ead and 4106 is still open, so W3d and W3a are written against live heads.

## Round-1 points, checked at this head

1. Resolved (W3c, row 17). The kind joins `_WIRING` beside `CONF_HEAT_CURVE_TARGET_KIND` (entry_config.py:477), so `FACTORY_KEPT` keeps it with the entity. `CONF_EXTERNAL_HEAT_ENABLED` ("external_heat_detection_enabled", const.py:345) is neither `_entity` nor wiring, so a reset drops it on every house. The note states this and carries the general flag-drop as proposed part C. After a reset the kind no longer falls back to wood, which was the defect. The surviving behaviour matches a wood house's.
2. Resolved (W6c, W6d, rows 18–19, Part A failing tests and mutation targets). `PumpElectricHeat.backup_heater` exists (pump_signals.py:166). `pump_signals.read` runs at coordinator.py:6611, before `_update_external_heat_detection` at 6643, so the flag and the observed cooling mode are both read before the detector runs that cycle, and no new read is needed. `FREEZE_COOLING` is set on observed cooling (pump_signals.py:546-551), so the claim that the freeze is unchanged holds.
3. Resolved (W3d, rows 12/12n). At 58280d6ead: `wood_settlement` returns `wood_heated` None without `wood_furnace_on` (wood_fuel.py:140-155). Booking reads `wood_heated is False` (ledger.py:390), and `FUEL_BASIS_META` is stamped only when it is not None (ledger.py:394). `applied_calibration` and `_fuel_columns` take one `wood_configured` (ledger.py:571, 585, 621). Splitting that parameter, and adding a second interval flag that the wood-free test also reads, gives the intended outcome: a kind-other month books `wood_free`, states its saving, has no `saving_wood_cost` and no `FUEL_BASIS_META`. Row 12 asserts this.
4. Resolved (W3e, rows 12/12n). The slot re-homes to `buffer_tank`, which `describe_setup` always marks present (topology.py:610). The card finds a box by `place` generically (heatpump-optimizer-card.js:4630), so no card change is needed. The null is the wood house's slot list, byte-identical.

The round-1 notes are answered: dr1-f by W6a (`reader.read` converts through `_value_in_model_units`, inputs.py:885-922; the threshold is at coordinator.py:5095); dr1-iv by invariant (iv) and row 20; dr1-w1b by W1b and row 8.

Owner D12 order: the matrix reaches buffer (rows 2, 5), secondary heat (14, 18), mixing valve and layout (1, 4, 6, 8, 9, 10), DHW (10, 11, 14), control surface (13, 15), optional probes present and absent (2, 3, 5, 6, 7), zones (folded one-zone 4-way, row 4), cooling (19), and external heat that is not wood (12, 17, 19). The null controls are rows 1, 12n, 16 and 17's null. Emitters are not reached. Sibling designs on the seam (`design/*` refs naming external_heat.py, wood_fuel.py or `CONF_EXTERNAL_HEAT`): r11-owner-heat-block, which leaves the override switch independent (its design.md:60); r11-outside-hybrid-source, whose overlap is refused by W3a and row 13; and r11-owner-wood-cost-saving, covered by W3d. EXTHEAT-OVERRIDE has merged (#3874). There is no second claim on the seam.

The vacuous probe was not run: this is a design and there is no head code. The pinned-mutant rule sits in section 8's last line for the fixer.

## Notes for the fixer (carried, not revise points)

- W6a's "with no unit, exactly 0 or 1 reads as a boolean" changes the null for a unitless temperature probe. Today a unitless flue probe reading 1.0 is not a fire, because it is not above 30. Under W6a it would read as a fire. A unitless value other than 0 or 1 is not stated either. Fix: pin unitless 0/1 as boolean only for a non-sensor domain, or for an entity with no history above 1, or state why the 1 °C case cannot arise, and add a unitless 1.0 and a unitless 45 to row 15. Carry: R11-D12-wood-plant (item dr2-w6a)
- W3e says `_place_home` gains the re-homing "for that one key". `_place_home(place, *, two_tank)` (topology.py:396) never sees the key or the config, and its result also feeds the `present` filter (topology.py:631). The re-homing needs the key and the predicate at both call sites, or a per-key step before them. Row 12 must assert both the slot's `place` and that the slot is kept. Carry: R11-D12-wood-plant (item dr2-w3e)
- The slot label stays "Stove or flue sensor" in three languages (heatpump-optimizer-card.js:92, 1017, 1890; topology.py:151) on a kind-other house where the sensor may be a solar collector. W5's string pass should give the slot a kind-neutral label or a label that follows the kind, with the card's string tables in the same change. Carry: R11-D12-wood-plant (item dr2-label)

## Decisions routed

None open. Part C (the one-zone two-tank variant, coil preheat, the DHW-only fire freezing the space learners, and the settings reset dropping the detection flag on every house) is proposed in the note for the orchestrator to cut. It does not gate this approval.

Seat tokens: the harness reports none for this seat.
