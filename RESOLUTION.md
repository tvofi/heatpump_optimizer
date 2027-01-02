# Merge Resolution: r13-nzone-publish-agy + r13-write-door-joined

Base (ours): `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14` (`refs/heads/handoff-wip/r13-nzone-publish-agy`)
Merged (theirs): `af587d87d7a325a82ed59e7513e053f143ff5c0d` (`refs/heads/handoff-wip/r13-write-door-joined`)
Merge base: `463533c559bff0b71d7bbfaf04ce4f56f1624565`

Note on `origin/main` (`307d9a2dff98b8aba4b1923a1c78984931011e71`): `origin/handoff-wip/r13-write-door-joined` merges `7fc49a9bae` (the head of #5824/#5822) and `8e8e37da24` (#5823); `git log --oneline origin/handoff-wip/r13-write-door-joined..origin/main` shows only the two merge commits `307d9a2dff` and `8cc5845e0b`.

## Marked git conflicts

### 1. `custom_components/heatpump_optimizer/coordinator.py` (`_solve_hubs`)
- Ours deleted `HeatPumpOptimizerCoordinator._floor_widening()` and moved it to `away_mode.floor_widening(economy, window_open, config)` inside `if banded:`.
- Theirs removed the `banded` parameter from `_solve_hubs` so `away_mode.solve_bands(...)` runs unconditionally for both the live solve and the card's what-if, calling `self._floor_widening()`.
- Resolution: keep theirs' unconditional `away_mode.solve_bands(...)`, passing `away_mode.floor_widening(self._mode == MODE_ECONOMY, self._learned.vent_cusum.tripped, ctx._config)` from ours.

### 2. `tests/features.py` (open-window relax wiring check)
- Ours inspected `_fw_away.floor_widening` and checked `"_learned.vent_cusum.tripped" in _hubs_src` and `0 < _hubs_src.find("if banded:") < _hubs_src.find("away_mode.floor_widening(")`.
- Theirs updated the comment to `# through its hubs.`, inspected `_Coord._floor_widening`, and checked `0 < _hubs_src.find("away_mode.solve_bands(") < _hubs_src.find("self._floor_widening()")`.
- Resolution: keep theirs' comment `# through its hubs.`, inspect `_fw_away.floor_widening`, keep `"_learned.vent_cusum.tripped" in _hubs_src`, and check `0 < _hubs_src.find("away_mode.solve_bands(") < _hubs_src.find("away_mode.floor_widening(")`.

## Unmarked semantic breaks (cross-side AST comparison, `TABLE.tsv`)

### (a) `custom_components/heatpump_optimizer/coordinator.py` (`_solve_readings`)
- Theirs added `_solve_readings(...)`, which called `coord._floor_widening()`.
- Ours deleted `HeatPumpOptimizerCoordinator._floor_widening()`.
- Resolution: replace `coord._floor_widening()` with `away_mode.floor_widening(coord._mode == MODE_ECONOMY, coord._learned.vent_cusum.tripped, cfg)`. (`cfg` is `_ctx_of(coord)._config` in `_solve_readings`.)

### (b) `tests/features_surface.py` (`_zp_limits`)
- Ours added `coord._solve_hubs(96, banded=True)` in `_zp_limits`.
- Theirs removed the `banded` keyword parameter from `HeatPumpOptimizerCoordinator._solve_hubs`.
- Resolution: call `coord._solve_hubs(96)`.

## Auto-merged ledger

### `tests/structure_budgets.json`
- Resolved by the repository's ledger merge driver (`class_excess_loc=13877`, `inherited_excess_loc=376`, `max_class_loc=5337`, `module_excess_loc=16421`, `seam_cut_total=273`). Verified with `tests/structure.py`.
