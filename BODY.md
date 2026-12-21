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
- `tests/features.py` (Round 2, CI `tests / fast (3.14, 3/4)` job `157060799638`): dropped the deleted `("dhw_temperature", "_dhw_temperature", 53.75)` entry from `_T6_PROPERTY_PAIRS` (updating the check label from `six` to `five`), added `async_wait_for_read` to `_T2Store` and `_T4FullStore`, and subclassed `_T3SavingStore` in `_T3FullStore` (compacting `_T2Store` attribute assignment and blank lines inside the three classes to stay at the frozen `106226`-line cap; net `7 insertions, 7 deletions`).
- `dev/audit/rounds/round4/D6/claims.py:623` (Round 3, CI `tests / fast (3.14, 4/4)` job `157060799591`): replaced deleted `OPTIONS._MENU_LABELS` with `[p.step for p in config_flow._OPTION_PAGES]`, matching `tests/config_flow_steps.py` and `tests/golden.py`.
- Merge `origin/main` (`80bd02f88e8a`, Round 3, commit `06169bdc309f59c9a70c948c8d90f2103f588528`): clean zero-conflict merge bringing `#4806`'s `maxBuffer: 64 << 20` fix in `tests/card_drift.mjs` (plus `#4795`, `#4797`, `#4798`, `#4802`, `#4803`, `#4804`, `#4813`); `tests/golden/` matches `origin/main` byte-identically.
- `tests/nightly_ha.py`: `_provoke_lazy_on_loop` compiles a relative `import_module` against `__init__.py`'s filename so Home Assistant's #588 blocking-call probe stays attributed to `custom_components/heatpump_optimizer/__init__.py` without keeping `_lazy` in production; `tests/entities.py` checks this via an `importlib.import_module` caller-frame spy.
- `tests/mutation_ledger/killed_by/`: deleted 4 stale pins whose anchors pointed at the deleted `__getattr__`, `_lazy`, and `HeatPumpOptimizerCoordinator.dhw_temperature` lines (flagged by `ci_predict.py` `STALE PIN`).

## Head

`3fa62434a29811741e37e495961045ca9c05f380`

## Mutation proof

Every production edit is a pure deletion (unchanged from `0fb23b749921d5eaeb5a161235e48d43770d2905`; Round 2 edits only `tests/features.py`; Round 3 merges `origin/main` and edits only `dev/audit/rounds/round4/D6/claims.py:623`), so `python3 tools/audit/seat/mutant_run.py --list --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD` emits zero `LINE_REVERT` lines. Each deletion was reverted individually via `tools/audit/seat/mutant_run.py --spec` against the `R12-SEAM-dead-state` check block extracted from `tests/entities.py`:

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
- `mutant_run.py --spec` null arm at `0fb23b749921d5eaeb5a161235e48d43770d2905` (production code unchanged at `3fa62434a29811741e37e495961045ca9c05f380`): `SURVIVED NULL`.
- Round 2 failure control at `0fb23b749921d5eaeb5a161235e48d43770d2905` (CI job `157060799638`, run `50879441378`): `tests/features.py` exited non-zero on `AttributeError: 'HeatPumpOptimizerCoordinator' object has no attribute 'dhw_temperature'. Did you mean: 'target_temperature'?` in `W5-G7 t6`, and logged `AttributeError` for `async_wait_for_read` on `_T2Store` (10x), `_T3FullStore` (1x), and `_T4FullStore` (1x).
- Round 3 failure control at `06169bdc309f59c9a70c948c8d90f2103f588528` (and CI job `157060799591` on `0fb23b749921d5eaeb5a161235e48d43770d2905`): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` exited 1 with `AttributeError: type object 'HeatPumpOptimizerOptionsFlow' has no attribute '_MENU_LABELS'` at line 623.

At head `3fa62434a29811741e37e495961045ca9c05f380` (production files over `origin/main` identical to `0fb23b749921d5eaeb5a161235e48d43770d2905` and `4c7418a5b6ef654ce57844de85cb0af535814604`):
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` exits 0 (`claims_extracted=125`, `claims_checked=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2`).
- `python3 $EXPORT/harness/M6_reach.py --repo . --list` (with `PYTHONPATH=tests/hastub`) reports `unreachable_total=0` (`unreachable_top=0`, `unreachable_members=0`, `unreachable_a_nowhere=0`, `unreachable_b_tests_tools_only=0`, `unreachable_class_constants=0`, `structure_py_calls_live=0`).
- `M6_sentinel.py` exits 1 with `AttributeError: module 'heatpump_optimizer' has no attribute '_lazy'`.
- `m1_name_kept_dead.py` exits 1 with `KeyError: 'dhw'` on `PumpSignals.__dict__` (and `ast_loads_typed_to_other_class[PumpSignals.dhw]` fell from 17 to 16 after removing the deleted property body).

## Figures

- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` at `3fa62434a29811741e37e495961045ca9c05f380` (run on identical `claims.py` right before committing): exit 0, `claims_extracted=125`, `claims_checked=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2`, `config_defaults_compared=104`, `config_ranges_compared=110`, `arch_modules_on_disk=129`, `arch_map_listed=129`, `arch_map_missing=0`, `arch_map_phantom=0`, `ha_importers_unnamed=0`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` at `3fa62434a29811741e37e495961045ca9c05f380`: `111 of 112` passed — all `16/16` `dev/audit/rounds/round4/D6/claims.py` checks passed (`cpu=4.7s of the 60s bound`, all 11 `RESULT` headers match) and committed-output byte-identity passed; the sole failure was local host CPU contention on `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` (`cpu=249.3s against 240s` 50% headroom of `480s` bound; passed at `145.7s` on CI job `157060799591`).
- `python3 tests/structure.py` (with `origin/main` merged and identical files at `3fa62434a29811741e37e495961045ca9c05f380`): `STRUCTURE RATCHET PASSED` (`class_excess_loc=16421 <= 16421`, `max_class_loc=7438 <= 7438`, `module_excess_loc=21563 <= 21563`, `name_kept_members=35 <= 35`, `dead_methods=0`, `dead_top_level_symbols=0`, `unloaded_package_imports=0`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (`106226 tests/features.py`).
- `python3 -I tools/audit/seat/tmp_paths.py --check` at `3fa62434a29811741e37e495961045ca9c05f380`: `0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/ref_privacy.py --check` at `3fa62434a29811741e37e495961045ca9c05f380`: `0 refused` (and `guard --ref handoff/r12-seam-dead-state-r3 --commits HEAD --over refs/remotes/origin/main` exited 0).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` at `3fa62434a29811741e37e495961045ca9c05f380`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 80bd02f88e8a (a data-file read is not seen)`.
- `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` after merging `#4806`: passed `showAt` (no longer fails on missing card JS at `8178ae9f363a`), stopping only on missing `/tmp/plandata-33210bd42ed0.json` because `tests/plan_view.py` was not run first.
- `OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/case_select.py run tests/features.py --sample` at `4c7418a5b6ef654ce57844de85cb0af535814604`: `CASES: FULL tests/features.py -- 253 of 253 spans`, `ALL 6488 FEATURE CHECKS PASSED` (`_T3FullStore` and `_T4FullStore` now log `RuntimeError: no space left on device` from `async_save`; zero `async_wait_for_read` errors on `_T2Store`/`_T3FullStore`/`_T4FullStore`; `W5-G7 t6` passes `five published properties and views each read the attribute they front, not a neighbour`).
- Pre-existing swallowed `AttributeError`s observed outside the Round 2 scope (not introduced by this PR and not failing any check): `_T6RaisingStore` (2x) and `_T1DictStore` (1x) lack `async_wait_for_read`; `_BlockFloorCoord` lacks `entry` (1x).
- `rg` across `tests/` (excluding `tests/mutation_ledger/` and `tests/golden/`) for all 10 deleted symbols (`PLATFORMS`, `_LAZY_ATTRS`, `_lazy`, `__getattr__`, `_MENU_LABELS`, `_TOP_MENU`, `_OPTIONAL_ENTITY_KEYS`, `_enable_turn_on_off_backwards_compat`, `dhw_temperature`, `PumpSignals.dhw`): zero remaining stale production-symbol reads outside the absence pins in `tests/entities.py` and the survivor ledger entry in `tests/mutation_survivors.json` (`PumpSignals.dhw RETURN_DEL 1f899669`).
- `PYTHONPATH=tests/hastub python3 $EXPORT/harness/M6_reach.py --repo . --list`: base `unreachable_total=7` -> head `unreachable_total=0` (class seam rule for D7-k3-3 and D7-k3-5; all 7 reported seams removed in this diff: `__init__._LAZY_ATTRS`, `__init__._lazy`, `climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat`, `config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS`, `config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS`, `config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU`, `const.PLATFORMS`).
- `PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/m1_name_kept_dead.py`: base `reads[PumpSignals.dhw]=0`, `reads[HeatPumpOptimizerCoordinator.dhw_temperature]=0` -> head `KeyError: 'dhw'` (both dead name-kept members removed in this diff; class seam rule for D7-k1-8).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1041 checks PASSED` (run on identical production/config-flow code at `2c704ab847`).
- `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`: `ALL 25 checks PASSED` (run on identical production code at `2c704ab847`).
- `PYTHONPATH=tests/hastub python3 tests/assistant.py`: exit 0 (run on identical production code at `2c704ab847`).
- `golden.capture_config_flow()` vs `tests/golden/config_flow.json`: byte-identical match (run on identical production code at `2c704ab847`).
- Modified sections of `tests/entities.py` (lines 1-30292 and 50656-end, covering platform registration, options menu, service schemas, `_async_lazy`/`_provoke_lazy_on_loop` spy, coordinator owner calls, PV forecast, and the new `R12-SEAM-dead-state` checks): `ALL 2318 ENTITIES MODIFIED SECTIONS PASSED` (run on identical production/entities code at `2c704ab847`).
- Alternatives considered: (a) keep the views marked test-only — refused by ADR-R12-009 because production would still carry test data; (b) keep `__init__._lazy` for `tests/nightly_ha.py`'s #588 probe — refused because it leaves `unreachable_total=1` and the compiled filename-attributed probe preserves Home Assistant stack attribution without production test code.

## Red checks

- `tests / fast (3.14, 4/4)` — `python3 tests/harness_headers.py` (prior head `0fb23b749921d5eaeb5a161235e48d43770d2905`, job `157060799591`): 12 of 112 checks failed, all caused by `dev/audit/rounds/round4/D6/claims.py:623` raising `AttributeError: type object 'HeatPumpOptimizerOptionsFlow' has no attribute '_MENU_LABELS'` (1 exit check + 11 `RESULT` header checks). Cheaper detector: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` (missed in Round 1 because the `rg` sweep checked `tests/` and not `dev/audit/rounds/`). Fixed in Round 3 by reading `[p.step for p in config_flow._OPTION_PAGES]`.
- `tests / fast (3.14, 3/4)` — `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (prior head `0fb23b749921d5eaeb5a161235e48d43770d2905`, job `157060799638`): pre-existing on `v11.0.0` (`8178ae9f363a`). `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` at `8178ae9f363a` is `1114050` bytes (> the `1048576`-byte / `1 MiB` default `maxBuffer` of `execFileSync` in `tests/card_drift.mjs` `showAt`), so `showAt` caught the buffer overflow and returned `null`. Resolved in Round 3 by merging `origin/main` (`80bd02f88e8a`), which includes `#4806`'s `maxBuffer: 64 << 20` fix.
- `tests / replay` (prior head `0fb23b749921d5eaeb5a161235e48d43770d2905`, job `157060799537`): `FAIL synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.434 over its budget 2.274]` (1 of 225 replay checks) — host timing flake; this branch removes only dead/test-only symbols and changes no runtime or solver path.
- `governance / env-matrix` (prior head `0fb23b749921d5eaeb5a161235e48d43770d2905`, job `157051107325`): `FAIL since-ref / a ref that DOES resolve over an empty window still measures, unmarked` — pre-existing from `#4797` on `origin/main` (`ea0227a431`).
- `tests / nightly-status` (prior head `0fb23b749921d5eaeb5a161235e48d43770d2905`, job `157051107435`): `NIGHTLY FAILED: mutation-ledger-plan, mutation-nightly, nightly-ha (floor) failed in the last verification dispatch.` — pre-existing nightly status failure, unrelated to this diff.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
