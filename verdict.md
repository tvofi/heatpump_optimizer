Fix review: revise 23c0e5d806812b2b3b3c8511c2fee276bf193818

Target: refs/heads/handoff/r12-plant-cells-tagging
Head: 23c0e5d806812b2b3b3c8511c2fee276bf193818
Merge-base(origin/main, HEAD): 5611498b4ebc778f4cd4d701c5237d5a0f93e474
origin/main observed: 5058e9d1086f91df5e33afec140ce3120f1197e2
Diff: tests/card.mjs (+2/-2), tests/features_surface.py (+104), tests/plant_cells.py (+128/-6)
Forbidden files (VERSION, manifest.json, RELEASE_NOTES.md, *_budgets.json): untouched
Body ref refs/heads/handoff-body/r12-plant-cells-tagging: absent on origin

Blockers:
1. mutation-vacuous (room_source_refused untested): tests/plant_cells.py lines 176, 180, 238-239 add room_refusals, *sorted(room_refusals.values()), and tags.add("room_source_refused"). Zero of the 992 cells trigger room_source.refusal, and the null control at tests/features_surface.py:10079-10090 perturbs stale_stored_layout, combi_needs_store, and hybrid_refused while omitting room_source_refused. Both M4_drop_room_refusals and M21_drop_room_source_refused_tag survive (0 failed). Add a null-control check that drops a required entity/probe from a room-source config and asserts room_source_refused tag, options_valid is False, and options_invalid_reasons includes room_source_needs_input (and valid remains True).
2. mutation-vacuous (unchecked tags and missing exclusivity): tests/features_surface.py:10023-10036 claims two-axis tags and validity match production predicates across 992 cells, but _exp_flags checks only 12 of the 38 emitted tags and does not assert mutual exclusivity for buffer_* or single_zone/two_zone. 15 additional tag/exclusivity mutants survive (0 failed): M10_drop_dhw_jacket_tag, M11_drop_vvc_tag, M12_drop_cooling_tag, M13_drop_pv_tag, M14_drop_dhw_wood_coil_tag, M15_drop_tanks_joined_tag, M16_drop_emitter_tags, M17_add_wrong_buffer_tag, M18_drop_single_zone_tag, M22_drop_dhw_tag, M23_drop_rooms_tag, M24_drop_meter_sees_dhw_tag, M25_drop_cop_sensor_tag, M26_drop_pump_max_outlet_tag, M27_drop_valve_tag. Assert the full expected tag set (or check all emitted tag families and single-membership invariants on buffer_* and single_zone/two_zone).
3. predicate-divergence (tests/plant_cells.py):
   - Line 223 checks `if cfg.get(c.CONF_ROOM_TEMPERATURE_ENTITIES): tags.add("rooms")`, disagreeing with process_plant.py:377 (`EntryConfig.from_mapping(config).room_temperature_entities`, tested at tests/features_surface.py:10091-10094). On `{CONF_ROOM_TEMPERATURE_ENTITIES: "sensor.r1"}`, classify_cell emits "rooms" while plant["rooms"] is []. Use `if st["plant"]["rooms"]:`.
   - Line 166 computes `stored_key = str(stored_layout) if stored_layout is not None else None`, disagreeing with thermal_model.py:412 (`elif self.topology_layout_override and ...`), which treats "" as unset. On `{CONF_TOPOLOGY_LAYOUT: ""}`, classify_cell emits valid=False, stored_layout="", and stale_stored_layout. Use `str(stored_layout) if stored_layout else None`.

Verified clean / re-derived:
- Population: 992 = 22 (d12-installs) + 896 (cartesian 4x2x2x7x4x2) + 74 (minimal and two tank x (1 + 36 toggles)); 0 duplicate labels.
- Regimes: no_valve=494, single_tank_valve=344, two_tank_4way=126, valve_upper_direct_slab=28 (sum 992); matches ThermalParameters.topology_layout and setup_topology["layout"] on all 992 cells.
- Validity: valid=239 / invalid=753 (layout_invalid_for_plant=305, combi_needs_store=136, both=312); options_valid=235 / options_invalid=757 (+hybrid_needs_valve=2, +hybrid_two_tank=2). Matches const.topology_layout_valid directly on all 992 cells.
- "two tank + room heat": intentionally retained as the sole non-cartesian stale_stored_layout cell (exact check `"/zones=" not in label` over all 96 non-cartesian cells). Stored topology_layout="two_tank_4way" with wood_furnace_enabled=False gives wood_tank_configured=False and resolves to regime="single_tank_valve"; describe_setup output is identical across all keys when CONF_TOPOLOGY_LAYOUT is omitted.
- Closures: all 7 scripts in tests/closures.json referencing tests/plant_cells.py already include hybrid_source.py, room_source.py, and wood_fuel.py.
- tests/card.mjs: node --check OK; stale hardcoded 972 replaced with pvCells.length; 0 remaining 972/992 literals in tests/card.mjs, tests/features_surface.py, tests/plant_cells.py.
- Checks run at 23c0e5d806812b2b3b3c8511c2fee276bf193818:
  - tests/plant_cells.py: exit 0, 992 cells
  - features_surface.py slice (R12-OWNER-PROCESS-FLOW-OVERHAUL §6 + R12-PLANT-CELLS-TAGGING): 4/4 PASS baseline; 15/32 mutants killed, 17/32 survived
  - tests/structure.py: STRUCTURE RATCHET PASSED
  - dev/audit/harnesses/features_freeze.py --check: FEATURES FREEZE: HOLDS (0 refusal(s))
  - tools/audit/seat/ref_privacy.py --check: 0 refused
  - tools/audit/seat/tmp_paths.py --check: 0 refused, 0 stale allow entries

Notes:
- Note: non-cart-predicate: tests/features_surface.py:10054 uses `"/" not in _lbl`, which misclassifies 15 non-cartesian labels containing "/" (`d12-installs E + on/off switch`, 3 `tanks .../.../... L`, 4 `emitters .../...` x 2 bases). All 15 are valid today so `_pv_stale_non_cart` is unaffected; prefer `"/zones=" not in _lbl`.
- Note: vvc-config-vs-part: on `minimal + vvc pump`, classify_cell emits `vvc_pump` even though `pump_dhw` is absent from `plant["parts"]` (dhw_enabled=False). Consistent with config-level `hybrid_source`, unlike `combi_requested`/`combi_active` and `dhw_wood_coil_requested`/`dhw_wood_coil`.
- Note: schema-name: commit implements two-axis tags (`REGIMES`, `tags`, `valid`/`invalid_reasons`, `hybrid_refusal`, `options_valid`/`options_invalid_reasons`), not a literal `realism_tier` field.
- Note: roles-diff-empty: `git diff 5611498b4ebc...origin/main -- dev/governance/roles/` is empty.
- Note: full-suites-skipped: full tests/features_plan.py, tests/entities.py, tests/features_surface.py, and tests/card.mjs execution were skipped per review scope.
- Note: freeze-path: tests/features_freeze.py does not exist in this tree; ran dev/audit/harnesses/features_freeze.py --check instead.
