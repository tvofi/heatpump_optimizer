Add mechanical two-axis tags and validity classification to `tests/plant_cells.py`, align `two tank + room heat` explicitly as the sole non-cartesian stale-stored-layout fallback cell, replace the stale hardcoded `972` cell count in `tests/card.mjs` with `${pvCells.length}`, and close the r1 review blockers.

Split from `R12-OWNER-SETUP-TESTS` Part 2 to isolate the 7-closure blast radius of `tests/plant_cells.py`. Does not touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or any `*_budgets.json`.

### Summary of changes (including r2 review fixes)

- **`tests/plant_cells.py`**:
  - Added `REGIMES` (Axis A: every selectable layout from `topology.LAYOUTS`) and `classify_cell(config, *, setup=None)`.
  - Axis A (`regime`) reads `ThermalParameters.from_config(cfg).topology_layout` directly.
  - Axis B (`tags`) emits sorted multi-label tags derived purely from `config`, `ThermalParameters`, `process_plant.buffer_presence`, `wood_furnace_on`, and `describe_setup` (never from label strings), including `stale_stored_layout`, `combi_needs_store`, `hybrid_refused`, `room_source_refused`, `room_heat`, `wood_furnace`, `wood_probe`, `two_tank_modelled`, `tanks_joined`, `inlet_joining_pipe`, `dhw_jacket`, `vvc_pump`, `cop_sensor`, `pump_max_outlet`, and answered zone emitters.
  - r2 predicate fixes: `stored_key` treats falsy/empty `CONF_TOPOLOGY_LAYOUT=''` as unset (`str(stored_layout) if stored_layout else None`, matching `thermal_model.py`); `rooms` tag reads `st["plant"]["rooms"]` (matching `EntryConfig.room_temperature_entities` / `process_plant.py`), not raw `cfg.get(...)`.
  - Validity (`valid` / `invalid_reasons`) captures the plant/combi predicates (`layout_invalid_for_plant` from `setup["catalog"]`, `combi_needs_store` from `CONF_DHW_COMBI_TANK_ENABLED` and `not p.combi_tank_active`): **239 valid / 753 invalid** across the 992 cells. `options_valid` / `options_invalid_reasons` additionally include `hybrid_source.refusal` and `room_source.refusal` (**235 valid / 757 invalid**).
  - `main()` emits `classification` alongside `label`, `config`, and `setup_topology` for each cell.
- **`tests/features_surface.py`**:
  - Added `R12-PLANT-CELLS-TAGGING` checks covering Axis A/Axis B/validity parity across all 992 cells, verifying every `stale_stored_layout` cell falls back identically to omitting `CONF_TOPOLOGY_LAYOUT`, asserting `two tank + room heat` is the sole non-cartesian `stale_stored_layout` cell (using `'/zones=' not in _lbl` so 15 valid non-cartesian labels containing `/` are classified accurately), and adding perturbation null controls.
  - r2 coverage expansion: asserts exact full expected tag set (`_tag_set == _exp_tags`), verifies all 38 population tags appear across the 992 cells, enforces single-membership mutual-exclusivity invariants on `single_zone`/`two_zone`, `buffer_*`, and `valve_*`, and adds null controls for `room_source_refused` (clean `minimal + masonry heater` vs probe dropped -> `valid=True`, `options_valid=False`, `options_invalid_reasons=['room_source_needs_input']`, `room_source_refused` tag), `CONF_TOPOLOGY_LAYOUT=''`, and scalar `CONF_ROOM_TEMPERATURE_ENTITIES='sensor.r1'`.
- **`tests/card.mjs`**:
  - Replaced the stale hardcoded `972` count in the R12 r2 `<text>`-vs-pipe comment and check label with `${pvCells.length}`.

## Head

cacaaa4b088f361dd3c06b7ff52a67cb67d130c8

## Mutation proof

Changes are strictly under `tests/` (`tests/plant_cells.py`, `tests/features_surface.py`, `tests/card.mjs`); no production `.py` lines were added. Driving the `R12-PLANT-CELLS-TAGGING` slice of `tests/features_surface.py` against all 32 in-memory mutants of `tests/plant_cells.py` from `origin/probe/pre-plant-cells-23c0e5d8-local:ev/probe.py` plus 6 additional mutants covering the remaining tags and r2 predicate fixes kills **38/38** (`0 survived`):

- Reviewer 32-mutant probe (`M1_layout_valid_always_true` through `M32_drop_hybrid_refused_tag`): `SUMMARY: 32/32 killed, 0 survived: []` (`M4_drop_room_refusals` and `M21_drop_room_source_refused_tag` killed by the `room_source_refused` null control; `M10`–`M18` and `M22`–`M27` killed by the full 38-tag set equality and mutual-exclusivity checks).
- Additional 6 mutants (`M33_empty_layout_is_not_none`, `M34_rooms_raw_cfg`, `M35_drop_inlet_joining_pipe`, `M36_drop_combi_requested`, `M37_drop_dhw_wood_coil_requested`, `M38_drop_hybrid_source`): `6/6 KILLED` (`1 failed` each).

## Null control

- Failing-test-first control before fixing `tests/plant_cells.py`: running the updated `R12-PLANT-CELLS-TAGGING` slice against the pre-r2 `tests/plant_cells.py` failed on `R12-PLANT-CELLS-TAGGING null control` with `empty={'regime': 'no_valve', 'stored_layout': '', 'tags': ['buffer_absent', 'single_zone', 'stale_stored_layout', 'valve_none'], 'valid': False, 'invalid_reasons': ['layout_invalid_for_plant'], ...}` and `rooms_scalar=['buffer_absent', 'rooms', 'single_zone', 'valve_none']`.
- Stale-stored-layout fallback control: across all 617 cells tagged `stale_stored_layout` (including `two tank + room heat`), `describe_setup(cfg)` matches `describe_setup({k: v for k, v in cfg.items() if k != "topology_layout"})` on `layout`, `two_tank_modelled`, `edges`, and `plant`.
- Perturbation null controls in `tests/features_surface.py`: valid `two tank` flips to `valid=False` (`layout_invalid_for_plant`) when `wood_furnace_enabled=False`; combi without a store flips to `valid=False` (`combi_needs_store`); `two tank` with `hybrid_source_enabled=True` keeps `valid=True` while flipping `options_valid=False`; `minimal + masonry heater` keeps `valid=True` and `options_valid=True` while dropping `CONF_ROOM_SOURCE_A_SURFACE_ENTITY` flips `options_valid=False` (`['room_source_needs_input']`, `room_source_refused` tag); `CONF_TOPOLOGY_LAYOUT=''` stays `stored_layout=None`, `valid=True`; scalar `CONF_ROOM_TEMPERATURE_ENTITIES='sensor.r1'` omits `rooms` while `['sensor.r1']` emits `rooms`.

## Figures

- `python3 tests/plant_cells.py`: 992 cells; `239` valid / `753` invalid; options `235` valid / `757` invalid.
- `git diff --stat 5058e9d1086f91df5e33afec140ce3120f1197e2...HEAD`: `3 files changed, 315 insertions(+), 8 deletions(-)` (`tests/card.mjs`, `tests/features_surface.py`, `tests/plant_cells.py`).
- `python3 tools/audit/archscore/score.py --diff 5058e9d1086f91df5e33afec140ce3120f1197e2`: `Architecture score: dS +0.0000 NULL`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=25 void=1 failed=0`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 5058e9d1086f (a data-file read is not seen)`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
