Fix review: blocked 439542f59836fbd61b749c3c1d168c6224c4d02d mutation-vacuous: M39_unknown_layout_defaults_true, M40_room_refusals_reverse, M41_room_refusals_first_only, M42_dhw_jacket_ignore_combi, M43_cooling_ignore_no_cooling_circuit, M44_main_classification_empty, M45_combi_requested_only_if_dhw

Round: 2 (r1: `23c0e5d806812b2b3b3c8511c2fee276bf193818` blocked on `probe/pre-plant-cells-23c0e5d8-local`; r2 authored code head: `cacaaa4b088f361dd3c06b7ff52a67cb67d130c8`; PR #4959 head: `439542f59836fbd61b749c3c1d168c6224c4d02d`, delivery row only).
Target: PR #4959 (`fix/r12-plant-cells-tagging-r2`, `OPEN`, live head re-read: `439542f59836fbd61b749c3c1d168c6224c4d02d`).
Base: `5058e9d1086f91df5e33afec140ce3120f1197e2`; `git merge-tree --write-tree origin/main HEAD` exits 0 (`f34efdb0f52f8ada49281fc647ae879412edec6e`).
`git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`: empty.
`review_carry.py cacaaa4b088f361dd3c06b7ff52a67cb67d130c8 439542f59836fbd61b749c3c1d168c6224c4d02d --main origin/main`: `CARRY` (`439542f59` adds only `dev/programme/delivery/4959.md`).
Forbidden files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`): untouched.

## Blocker: surviving mutants in PR-added `tests/plant_cells.py` lines

All 3 r1 blockers are genuinely fixed, and all 38/38 claimed mutants (`M1`–`M32` from `origin/probe/pre-plant-cells-23c0e5d8-local:ev/probe.py` plus `M33`–`M38` in `evidence/extra_probe.py`) are killed (`0 survived`). However, an adversarial probe of the remaining added lines in `tests/plant_cells.py` (`evidence/extra_probe.py`, `M39`–`M51`, `evidence/extra_probe_out.txt`) produced 7 non-equivalent surviving mutants (`0 failed` in `R12-PLANT-CELLS-TAGGING`):

1. `M44_main_classification_empty` (`tests/plant_cells.py:276`): replacing `"classification": classify_cell(config, setup=setup)` with `"classification": {}` in `main()` survives. Both the docstring and PR body state the CLI emits `{label, config, setup_topology, classification}`, yet no test in `tests/` reads `classification` from `main()`'s JSON output.
2. `M43_cooling_ignore_no_cooling_circuit` (`tests/plant_cells.py:217`): dropping `and not cfg.get(c.CONF_NO_COOLING_CIRCUIT)` survives. 0/992 cells set `no_cooling_circuit=True`, and no null control covers `heat_pump_mode_entity` with `no_cooling_circuit=True`.
3. `M42_dhw_jacket_ignore_combi` (`tests/plant_cells.py:201`): dropping `and not p.combi_tank_active` from the `dhw_jacket` predicate survives. 0/992 cells combine `dhw_exchanger="jacket"` with `combi_tank_active=True`, and no null control covers it.
4. `M39_unknown_layout_defaults_true` (`tests/plant_cells.py:168`): changing `catalog_valid.get(stored_key, False)` to `catalog_valid.get(stored_key, True)` survives. Because `slab_shunt` is present in `st["catalog"]` (`valid=False`), no cell or null control exercises a `stored_key` absent from `st["catalog"]`.
5. `M40_room_refusals_reverse` and `M41_room_refusals_first_only` (`tests/plant_cells.py:180`): changing `*sorted(room_refusals.values())` to `reverse=True` or `[:1]` both survive. The null control triggers only a single refusal (`room_source_needs_input`), whereas `room_source.refusal` can return distinct simultaneous errors (verified: `{'room_source_a_kind': 'room_source_needs_input', 'room_source_b_power_entity': 'room_source_entity_shared'}` -> `['room_source_entity_shared', 'room_source_needs_input']`).
6. `M45_combi_requested_only_if_dhw` (`tests/plant_cells.py:169`): narrowing `combi_requested` with `and p.dhw_enabled` survives. 0/992 cells and no null control enable `dhw_combi_tank_enabled` with `dhw_enabled=False`.

## Verified clean / re-derived

- Population (`python3 tests/plant_cells.py`): 992 cells (`22` d12-installs + `896` cartesian + `74` base/toggle), 992 unique labels, 0 mismatches between CLI `classification` and direct `classify_cell(cfg)`.
- Axis A (`REGIMES`): `('no_valve', 'single_tank_valve', 'two_tank_4way', 'valve_upper_direct_slab')`; counts `no_valve=494`, `single_tank_valve=344`, `two_tank_4way=126`, `valve_upper_direct_slab=28`; 0 mismatches vs `ThermalParameters.topology_layout` and `setup_topology["layout"]`; `zone_groups_present=0`.
- Validity: `239` valid / `753` invalid (`layout_invalid_for_plant=305`, `combi_needs_store=136`, both `312`); options `235` valid / `757` invalid (`+hybrid_needs_valve=2`, `+hybrid_two_tank=2`). Direct `const.topology_layout_valid` check matches `st["catalog"]` on all 992 cells.
- Stale fallback: `617` cells tagged `stale_stored_layout`; sole non-cartesian cell is `two tank + room heat`; 0 fallback mismatches when stripping `CONF_TOPOLOGY_LAYOUT` across all non-catalog keys.
- Tag census: 38 distinct tags in the 992-cell population (`room_source_refused` covered by the null control).
- Closures: all 7 `tests/closures.json` entries referencing `tests/plant_cells.py` already contain `hybrid_source.py`, `room_source.py`, `wood_fuel.py`, `mixing_valve.py`, and `process_plant.py`. `tools/ci/selftest_closures.json` has 0 entries referencing `tests/plant_cells.py`.
- `tests/card.mjs`: `node --check tests/card.mjs` exit 0; stale `972` replaced with `${pvCells.length}`; 0 remaining `972`/`992` literals in `tests/card.mjs`, `tests/features_surface.py`, or `tests/plant_cells.py`; 0 remaining references to `"across all 972"`.
- r1 32-mutant probe (`evidence/r1_probe_out.txt`): `32/32 killed, 0 survived`.
- r2 targeted checks `M33`–`M38` (`evidence/extra_probe_out.txt`): `6/6 killed`.
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `tools/audit/seat/ref_privacy.py --check`: `0 refused` (`296` added lines judged).
- `tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- CI run `52113817404` at `439542f59836fbd61b749c3c1d168c6224c4d02d`: `arch-score` `dS +0.0000 NULL`, `tests / closures` exit 0 for both `tests/card.mjs` and `tests/features_surface.py`, `tests / mutation` `MUTATION TABLE PASSED (empty scope)`.

## Notes (non-blocking paperwork / context)

- Note: body-diff-stat-stale: PR body quotes `3 files changed, 315 insertions(+), 8 deletions(-)` (true at `cacaaa4b088f`); at `439542f59836` it is `4 files changed, 316 insertions(+), 8 deletions(-)` adding `dev/programme/delivery/4959.md`.
- Note: root-cause-unanswered: `pr-contract / pr-contract` (job `161231537122`) concluded `failure` because `## Red checks` says `none` while `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)` are open (`FIGURES: 8 resolved, 1 not verified, 0 refused`; `CARRY-AUDIT: 0 finding item(s)`). `tests / nightly-status` (job `161213610448`) concluded `failure` (pre-existing red-history across 4 commits). `governance / instrument-self-tests` (job `161213610159`) concluded `cancelled` at ~45m timeout after `ci_predict self-test: 0 failed`. `gate` (job `161233272123`) was queued at review time.
- Note: whitespace-layout-and-cop: `M51_whitespace_layout_is_none` also survived in `evidence/extra_probe_out.txt`; unstripped truthiness matches `thermal_model.py:1147` (which drops `"   "` via membership in the 4 selectable keys), and unstripped `bool(cfg.get(CONF_COP_ENTITY))` matches `config_flow.py:1648`.
- Note: vvc-config-vs-part: `minimal + vvc pump` emits `vvc_pump` even though `dhw_enabled=False` and `pump_dhw` is not emitted; consistent with config-level `hybrid_source`.
- Note: local-timeouts: `tests/structure.py` and `tools/audit/archscore/score.py --diff` timed out at 60s locally; CI `arch-score` (job `161213611988`) reports `Architecture score: dS +0.0000 NULL`.
- Note: no-bus-nonce: dispatch prompt specified `refs/heads/probe/rev-4959-*` without a `bus-nonce`; pushed ref suffix `8da15234` is `sha256("rev-4959-plantcells:439542f59836fbd61b749c3c1d168c6224c4d02d")[:8]`.

RESULT verdict=blocked
RESULT head=439542f59836fbd61b749c3c1d168c6224c4d02d
RESULT round=2
RESULT r1_mutants_killed=32/32
RESULT extra_mutants_killed=11/19
RESULT blocking_survivors=7
RESULT cells=992
RESULT valid=239
RESULT invalid=753
RESULT options_valid=235
RESULT options_invalid=757
RESULT stale_stored_layout=617
