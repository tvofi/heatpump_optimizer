Closes #4674

Removes the six production symbols reachable only from `tests/` (D7-k3-3), the unused PEP 562 package-root facade behind them, one unused Home Assistant backwards-compatibility flag (D7-k3-5), and two dead name-kept properties (D7-k1-8). Per ADR-R12-009, test readers now read the owning production structures directly (`config_flow._OPTION_PAGES`, `config_flow._MENU_NODES`, `config_flow._FLOW_OPTIONAL_ENTITY_KEYS`, `__init__.PLATFORM_LIST`, `coordinator.HeatPumpOptimizerCoordinator`, `services.SERVICE_SCHEMA_*`).

Removed symbols (10):
- `const.PLATFORMS` (mirrored `__init__.PLATFORM_LIST`)
- `__init__._LAZY_ATTRS`, `__init__._lazy`, `__init__.__getattr__` (and unused `import sys`)
- `config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS`, `_TOP_MENU`, `_OPTIONAL_ENTITY_KEYS`
- `climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat` (`ClimateEntityFeature.TURN_ON` and `TURN_OFF` remain declared)
- `coordinator.HeatPumpOptimizerCoordinator.dhw_temperature` (and its stale `tests/seam_map.json` entry)
- `pump_signals.PumpSignals.dhw`

Test and ledger updates:
- `tests/entities.py`, `tests/config_flow_steps.py`, `tests/golden.py`, `tests/assistant.py`: read the owning structures directly; `tests/entities.py` pins absence of all 10 removed symbols and verifies `TURN_ON`/`TURN_OFF` remain set.
- `tests/features.py`: worker-module identity check calls `importlib.import_module(".coordinator", _integ.__package__)` directly.
- `tests/nightly_ha.py`: `_provoke_lazy_on_loop` compiles a relative `import_module` against `__init__.py`'s filename so Home Assistant's #588 blocking-call probe stays attributed to `custom_components/heatpump_optimizer/__init__.py` without keeping `_lazy` in production; `tests/entities.py` checks this via an `importlib.import_module` caller-frame spy.
- `tests/mutation_ledger/killed_by/`: deleted 4 stale pins whose anchors pointed at the deleted `__getattr__`, `_lazy`, and `HeatPumpOptimizerCoordinator.dhw_temperature` lines (flagged by `ci_predict.py` `STALE PIN`).

## Head

`0fb23b749921d5eaeb5a161235e48d43770d2905`

## Mutation proof

Every production edit is a pure deletion, so `python3 tools/audit/seat/mutant_run.py --list --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD` emits zero `LINE_REVERT` lines. Each deletion was reverted individually via `tools/audit/seat/mutant_run.py --spec` against the `R12-SEAM-dead-state` check block extracted from `tests/entities.py`:

```
ALL 11 m PASSED
mutant_run: per-mutant timeout 60s = max(60, 3 x max(no recorded script, this host's baseline 6.9s))
SURVIVED NULL
KILLED restore_const_PLATFORMS
KILLED restore_init_LAZY_ATTRS
KILLED restore_init_lazy
KILLED restore_init_getattr
KILLED restore_config_flow_MENU_LABELS
KILLED restore_config_flow_TOP_MENU
KILLED restore_config_flow_OPTIONAL_ENTITY_KEYS
KILLED restore_climate_backwards_compat
KILLED restore_coordinator_dhw_temperature
KILLED restore_pump_signals_dhw
```

## Null control

At base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:
- All 10 targeted symbols were present (10/10 failing-first check assertions failed before editing production code).
- Finder harness `$EXPORT/harness/M6_reach.py` (sha1 `d7a06e2e27155331e1d70053249c798af7046fcb`) reported `unreachable_total=7` (`unreachable_top=3`, `unreachable_members=4`, `unreachable_a_nowhere=2`, `unreachable_b_tests_tools_only=5`, `unreachable_class_constants=4`, `structure_py_calls_live=7`).
- Finder harness `$EXPORT/harness/M6_sentinel.py` (sha1 `89df2bd6f2ac960ffce7d744868b7e849aadd0e0`) on `$EXPORT/harness/M6_drive.py` (sha1 `09bf63ebfc14070c9a6c808579515254a12963ea`): `entities_added=84`, `prod_reads_total=0`; with `--perturb`: `prod_reads[climate._enable_turn_on_off_backwards_compat]=1`, `prod_reads_total=1`.
- Finder harness `$EXPORT/harnesses/m1_name_kept_dead.py` (sha1 `82037a3ae91b0759fe424f963dc4fcb70c3f612d`): `ast_loads_typed_to_owner[PumpSignals.dhw]=0`, `reads[PumpSignals.dhw]=0`, `ast_loads_typed_to_owner[HeatPumpOptimizerCoordinator.dhw_temperature]=0`, `reads[HeatPumpOptimizerCoordinator.dhw_temperature]=0`; live controls `reads[PumpSignals.space_heat]=50`, `reads[HeatPumpOptimizerCoordinator.target_temperature]=100`; lane `tests/cycle_lane.py` exited 0 (`ALL 25 checks PASSED`).
- `mutant_run.py --spec` null arm at `0fb23b749921d5eaeb5a161235e48d43770d2905`: `SURVIVED NULL`.

At head `0fb23b749921d5eaeb5a161235e48d43770d2905` (only 4 stale `tests/mutation_ledger/killed_by/*.json` files were deleted after the initial commit `2c704ab847`, so every production and test file is byte-identical to `2c704ab847`):
- `python3 $EXPORT/harness/M6_reach.py --repo . --list` (with `PYTHONPATH=tests/hastub`) reports `unreachable_total=0` (`unreachable_top=0`, `unreachable_members=0`, `unreachable_a_nowhere=0`, `unreachable_b_tests_tools_only=0`, `unreachable_class_constants=0`, `structure_py_calls_live=0`).
- `M6_sentinel.py` exits 1 with `AttributeError: module 'heatpump_optimizer' has no attribute '_lazy'`.
- `m1_name_kept_dead.py` exits 1 with `KeyError: 'dhw'` on `PumpSignals.__dict__` (and `ast_loads_typed_to_other_class[PumpSignals.dhw]` fell from 17 to 16 after removing the deleted property body).

## Figures

- `PYTHONPATH=tests/hastub python3 $EXPORT/harness/M6_reach.py --repo . --list`: base `unreachable_total=7` -> head `unreachable_total=0` (class seam rule for D7-k3-3 and D7-k3-5; all 7 reported seams removed in this diff: `__init__._LAZY_ATTRS`, `__init__._lazy`, `climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat`, `config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS`, `config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS`, `config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU`, `const.PLATFORMS`).
- `PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/m1_name_kept_dead.py`: base `reads[PumpSignals.dhw]=0`, `reads[HeatPumpOptimizerCoordinator.dhw_temperature]=0` -> head `KeyError: 'dhw'` (both dead name-kept members removed in this diff; class seam rule for D7-k1-8).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` after re-recording 4 downward budget improvements in `tests/structure_budgets.json` (`class_excess_loc` `16437 -> 16421`, `max_class_loc` `7443 -> 7438`, `module_excess_loc` `21584 -> 21563`, `name_kept_members` `37 -> 35`); `dead_methods=0`, `dead_top_level_symbols=0`, `unloaded_package_imports=0`.
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1041 checks PASSED` (run on identical code at `2c704ab847`).
- `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`: `ALL 25 checks PASSED` (run on identical code at `2c704ab847`).
- `PYTHONPATH=tests/hastub python3 tests/assistant.py`: exit 0 (run on identical code at `2c704ab847`).
- `golden.capture_config_flow()` vs `tests/golden/config_flow.json`: byte-identical match (run on identical code at `2c704ab847`).
- Modified sections of `tests/entities.py` (lines 1-30292 and 50656-end, covering platform registration, options menu, service schemas, `_async_lazy`/`_provoke_lazy_on_loop` spy, coordinator owner calls, PV forecast, and the new `R12-SEAM-dead-state` checks): `ALL 2318 ENTITIES MODIFIED SECTIONS PASSED` (run on identical code at `2c704ab847`).
- Alternatives considered: (a) keep the views marked test-only — refused by ADR-R12-009 because production would still carry test data; (b) keep `__init__._lazy` for `tests/nightly_ha.py`'s #588 probe — refused because it leaves `unreachable_total=1` and the compiled filename-attributed probe preserves Home Assistant stack attribution without production test code.

## Red checks

`none`

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
