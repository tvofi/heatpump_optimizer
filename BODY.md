Add mechanical two-axis tags and validity classification to `tests/plant_cells.py`, align `two tank + room heat` explicitly as the sole non-cartesian stale-stored-layout fallback cell, and replace the stale hardcoded `972` cell count in `tests/card.mjs` with `${pvCells.length}`.

Split from `R12-OWNER-SETUP-TESTS` Part 2 to isolate the 7-closure blast radius of `tests/plant_cells.py`. Does not touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or any `*_budgets.json`.

### Summary of changes

- **`tests/plant_cells.py`**:
  - Added `REGIMES` (Axis A: every selectable layout from `topology.LAYOUTS`) and `classify_cell(config, *, setup=None)`.
  - Axis A (`regime`) reads `ThermalParameters.from_config(cfg).topology_layout` directly.
  - Axis B (`tags`) emits sorted multi-label tags derived purely from `config`, `ThermalParameters`, `process_plant.buffer_presence`, `wood_furnace_on`, and `describe_setup` (never from label strings), including `stale_stored_layout`, `combi_needs_store`, `hybrid_refused`, `room_source_refused`, `room_heat`, `wood_furnace`, `wood_probe`, `two_tank_modelled`, `tanks_joined`, `inlet_joining_pipe`, `dhw_jacket`, `vvc_pump`, `cop_sensor`, `pump_max_outlet`, and answered zone emitters.
  - Validity (`valid` / `invalid_reasons`) captures the plant/combi predicates (`layout_invalid_for_plant` from `setup["catalog"]`, `combi_needs_store` from `CONF_DHW_COMBI_TANK_ENABLED` and `not p.combi_tank_active`): **239 valid / 753 invalid** across the 992 cells. `options_valid` / `options_invalid_reasons` additionally include `hybrid_source.refusal` and `room_source.refusal` (**235 valid / 757 invalid**), matching `generality_matrix.run_config_validators` with 0 mismatches.
  - `main()` now emits `classification` alongside `label`, `config`, and `setup_topology` for each cell.
- **`tests/features_surface.py`**:
  - Added `R12-PLANT-CELLS-TAGGING` checks covering Axis A/Axis B/validity parity across all 992 cells, verifying every `stale_stored_layout` cell falls back identically to omitting `CONF_TOPOLOGY_LAYOUT`, asserting `two tank + room heat` is the sole non-cartesian `stale_stored_layout` cell, and adding perturbation null controls.
- **`tests/card.mjs`**:
  - Replaced the stale hardcoded `972` count in the R12 r2 `<text>`-vs-pipe comment and check label with `${pvCells.length}`.

### Local verification notes

- Passed: `tests/plant_cells.py` CLI census (`992` total; `239` valid / `753` invalid; options `235` / `757`), `tests/class_ratchet.py` (`RESULT classes=27 controls_run=25 void=1 failed=0`), `tests/structure.py` (`STRUCTURE RATCHET PASSED`, all 25 budgets unchanged), `tools/audit/archscore/score.py --diff 5611498b4ebc778f4cd4d701c5237d5a0f93e474` (`Architecture score: dS +0.0000 NULL`), `tests/features_surface.py` process-view / `R12-PLANT-CELLS-TAGGING` slice (24/24 `ok`), `tests/features_model.py` `R12-SEAM-plant-shape-F` slice (18/18 `ok`), `tests/features_plan.py` `R12-SEAM-plant-shape-F` slice (5/5 `ok`), `generality_matrix.run_config_validators` parity across all 992 cells (`0` mismatches), `tools/audit/seat/tmp_paths.py --check` (`0 refused`), and `tools/audit/seat/ref_privacy.py guard --strict` (`PRIVACY_OK`).
- Note on shared 4-vCPU box load (`load average: 8.35–12.86`): full `node tests/card.mjs` ran with zero failures past `process view CSS: every rule closes once` (including all 992-cell `C1`, `r2` `<text>`-vs-pipe, and circulation-pump checks) before hitting the 600 s shell timeout; full `tests/entities.py`, `tests/features_surface.py`, `tests/features_model.py`, and `tests/doc_claims.py` also hit the 600 s shell timeout and remain for CI to finish.

## Head

23c0e5d806812b2b3b3c8511c2fee276bf193818

## Mutation proof

Changes are strictly under `tests/` (`tests/plant_cells.py`, `tests/features_surface.py`, `tests/card.mjs`); no production `.py` lines were added. Hand-applied in-memory mutants of `classify_cell` in `tests/plant_cells.py` were driven against the same 992-cell parity check (baseline `BASELINE_BAD: []`):

- `drop_layout_valid` (`layout_valid = True`): `red=True sample=["no_valve/zones=False/wood=False/dhw=none/buffer=absent/valve=True: [] != ['layout_invalid_for_plant']", 'no_valve/zones=False/wood=False/dhw=none/buffer=absent/valve=True: stale tag mismatch']`
- `drop_combi_invalid` (`combi_invalid = False`): `red=True sample=["no_valve/zones=False/wood=False/dhw=combi internal_coil/buffer=absent/valve=False: [] != ['combi_needs_store']", "no_valve/zones=False/wood=False/dhw=combi internal_coil/buffer=absent/valve=True: ['layout_invalid_for_plant'] != ['layout_invalid_for_plant', 'combi_needs_store']"]`
- `drop_stale_tag` (`if False: tags.add("stale_stored_layout")`): `red=True sample=['no_valve/zones=False/wood=False/dhw=none/buffer=absent/valve=True: stale tag mismatch', 'no_valve/zones=False/wood=False/dhw=none/buffer=probe only/valve=True: stale tag mismatch']`
- `drop_room_heat` (`if False:` for `room_heat_source`): `red=True sample=['minimal + room heat: room_heat mismatch', 'minimal + masonry heater: room_heat mismatch']`

## Null control

- Failing-test-first control before editing `tests/plant_cells.py`: `PYTHONPATH=tests:tests/hastub:custom_components python3 -c 'from plant_cells import REGIMES, classify_cell'` exited 1 with `ImportError: cannot import name 'REGIMES' from 'plant_cells'`.
- Stale-stored-layout fallback control: across all 617 cells tagged `stale_stored_layout` (including `two tank + room heat`), `describe_setup(cfg)` matches `describe_setup({k: v for k, v in cfg.items() if k != "topology_layout"})` on `layout`, `two_tank_modelled`, `edges`, and `plant`.
- Perturbation null control in `tests/features_surface.py`: valid `two tank` flips to `valid=False` (`layout_invalid_for_plant`) when `wood_furnace_enabled=False`; combi without a store flips to `valid=False` (`combi_needs_store`); `two tank` with `hybrid_source_enabled=True` keeps `valid=True` while flipping `options_valid=False`.

## Figures

- `python3 tests/plant_cells.py`: 992 cells; Axis A `no_valve=494`, `single_tank_valve=344`, `two_tank_4way=126`, `valve_upper_direct_slab=28`; plant/combi validity `239` valid / `753` invalid (`layout_invalid_for_plant=305`, `combi_needs_store=136`, both `312`); options validity `235` valid / `757` invalid (`hybrid_needs_valve=2`, `hybrid_two_tank=2`).
- `git diff --stat 5611498b4ebc778f4cd4d701c5237d5a0f93e474...HEAD`: `3 files changed, 234 insertions(+), 8 deletions(-)` (`tests/card.mjs`, `tests/features_surface.py`, `tests/plant_cells.py`).
- `python3 tools/audit/archscore/score.py --diff 5611498b4ebc778f4cd4d701c5237d5a0f93e474`: `Architecture score: dS +0.0000 NULL`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 25 budgets unchanged).
- `python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=25 void=1 failed=0`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
