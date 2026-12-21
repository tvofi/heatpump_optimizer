Make `tests/structure.py` counters see every spelling their docstrings claim (Round 12 Wave 1 group `R12-SEAM-structure-counters`, `ADR-R12-014`). `custom_components/heatpump_optimizer/__init__.py` now derives `PLATFORM_LIST = [Platform(p) for p in PLATFORMS]` from `const.PLATFORMS` (removing the duplicate literal and dead `const.PLATFORMS` symbol). `tests/seam_map.json` maps `coordinator.predicted_next_room_temp` to `"core"` (exposed once `Package.external_bases` unwraps `ast.Subscript`). `tests/structure_budgets.json` is re-recorded to the exact measured counts at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` with reasons in the commit message. `tools/policy/fixtures/policy-rot/counts.md` changes `22 budgets` to `999 budgets` so check `counts` keeps firing after `dead_class_constants` raised `d.budgets` from `21` to `22`. `tools/audit/archscore/`, `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` are untouched (`ADR-R12-021`, CLAUDE.md rule 4).

Closes #4672
Closes #4673
Closes #4676
Closes #4683
Closes #4684
Closes #4685
Closes #4577

Refs #4677 (structure.py findings `D7-k1-28` and `D7-k1-29` fixed here; archscore-only finding `D7-k1-17` routed to `R12-ARCHSCORE-COUNTERS` per `ADR-R12-021`).

### Per-finding disposition (18 findings, 8 issues)

| Issue | Finding | Status | Summary |
|---|---|---|---|
| #4672 | `D7-k1-1` | fixed | `HA_CONVENTION_NAMES` keyed on `ha_loaded_modules()`; HA methods keyed on HA base-class families (`is_ha_method_root`); `Package.base_keys`/`external_bases` unwrap `ast.Subscript`; `PLATFORM_LIST` derived from `const.PLATFORMS`. `dead_members(scope_ha=False)` default preserved for `tests/features.py` synthetic callers. |
| #4672 | `D7-k3-4` | fixed | Added `dead_class_constants()` excluding transitive record bases (`TypedDict` subclasses, dataclasses, enums, `Protocol`, `NamedTuple`) and HA entity/flow class attrs; stopped rooting module `__getattr__` loads. |
| #4672 | `D7-k1-9` | fixed (structure) | Unified `live_census()` reachability fixpoint over roots, top-level defs, nested defs, members, and class constants; class dunders edge from their enclosing class unit so dead self-referencing classes are caught. Archscore half carried (`ADR-R12-021`). |
| #4672 | `D7-k1-2` | fixed | Lexical scoping (`_scope_bindings`, `_module_scope_loads`, `_local_import_loads`) in `bound_references()` and `unloaded_package_imports()`. |
| #4672 | `D7-k1-7` | fixed | Dropped untyped edges off builtin literals, non-package imports, and builtin-typed locals; excluded `BUILTIN_ATTRS` from `unique_member()` so builtin-named methods stay in `name_kept_members` when untyped callers exist. |
| #4672 | `D7-k1-11` | fixed (structure) | `_top_level_bindings()` walks unpacked/starred targets, `if`/`try`/`with` bodies outside `TYPE_CHECKING`/`__main__`, and module-level walrus expressions. Archscore half carried (`ADR-R12-021`). |
| #4672 | `D7-k1-12` | fixed | Nested `def`/`async def` inside functions enumerated as `("nested", nid)` units in `live_census()`, propagating enclosing `nested_here` minus shadowed locals/globals (and lambda params). |
| #4673 | `D7-k1-4` | fixed | `_import_edge_modules()` and `import_bindings()` handle absolute package imports (including package-root `ImportFrom` module aliases), `ast.Import`, `importlib.import_module`/`_lazy`/`_async_lazy` literal calls, and root-name imports. |
| #4673 | `D7-k1-3` | fixed | `_explicit_string_refs()` limits string exemptions in `unloaded_package_imports()` to `__all__`, `getattr`/`hasattr`/`setattr`/`delattr` name args, `patch` targets, and forward-ref string annotations. |
| #4676 | `D7-k1-5` | fixed | `CoordinatorRoles` binds `cast`, `AnnAssign`, tuple/list unpacking from `entry.runtime_data`, `partial`/`async_add_executor_job` unwrapping, and `<entity>.coordinator` where `<entity>` is typed to a `CoordinatorEntity` subclass. Untyped `list[Any]` / container-element loops remain outside `ReceiverTypes` scope. |
| #4676 | `D7-k1-6` | fixed | `private_reach_sites()` exempts `_ctx` only as a read hop and charges Store/Del/`setattr`/`delattr` writes of `_ctx`. |
| #4677 | `D7-k1-28` | fixed (structure) | `_OneSpelling` folds `object.__setattr__`, bound `__setattr__`/`__delattr__`, `__dict__`/`vars` `.update(...)` (kwargs, dict literals, pair lists/tuples), and `.setdefault(...)`; `coordinator_writers()` runs through `_OneSpelling`. Archscore half carried (`ADR-R12-021`). |
| #4677 | `D7-k1-17` | carried | `hub_solve_writes` and `reflective_writes` on `vars(cfg).update(...)` live strictly in `tools/audit/archscore/`; never edited here (`ADR-R12-021`). |
| #4677 | `D7-k1-29` | fixed | `_OneSpelling` folds `object.__getattribute__`, bound `__getattribute__`, and `operator.attrgetter`/`attrgetter` (including dotted/multi-arg specs). |
| #4683 | `D7-k1-27` | fixed (structure) | `_class_mro_loc()` and `class_excess()` include distinct in-package base class spans across modules; `CoordinatorRoles` seeds and charges methods on in-package bases of `HeatPumpOptimizerCoordinator`. Archscore half carried (`ADR-R12-021`). |
| #4684 | `D7-k1-30` | fixed | `const_names_read()` matches dot-bounded `custom_components.heatpump_optimizer.const`, `import ... as c`, unaliased dotted imports, and `from .const import *` expanded to `loads & const_public_names`. |
| #4685 | `D7-k1-31` | fixed (structure) | `normalized_window()` rewrites valued `AnnAssign` to `Assign` and `function_windows()` drops bare `AnnAssign`. Archscore half carried (`ADR-R12-021`). |
| #4577 | `D14-k2-D5` | fixed | `import_cycle_modules()` resolves absolute `from`/`import`, package-root `from custom_components.heatpump_optimizer import <mod>`, and literal `importlib.import_module`/`_lazy`/`_async_lazy` edges via `_import_edge_modules()`. |

No configuration option or persisted-state axis changes (`__init__.py` only builds the unconditional `PLATFORM_LIST` constant from `const.PLATFORMS`; `const.py` is comment-only).

## Head

babd894a7180bfca958b9c0283fa256c546baf0c

## Architecture score

Architecture score: dS +0.0000 NULL

Measured three-dot (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7...babd894a7180bfca958b9c0283fa256c546baf0c`) using `<BASE>`'s `tools/audit/archscore/score.py` (which loads `<BASE>`'s `tests/structure.py`, per `ADR-R12-021`). Running the working-tree scorer against `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (before commit, with HEAD's `tests/structure.py`) printed `dS +0.4150 IMPROVES` (`dead_members 3 -> 2  +0.4150`), because `const.PLATFORMS` is dead on base under the fixed counter and live once `__init__.py` derives `PLATFORM_LIST = [Platform(p) for p in PLATFORMS]`. `tools/audit/archscore/` is untouched.

## Raise justification

Active mandate on `#3394`: comment `7761231887` (`MANDATE: agents may approve as tvofi, scope all, from 2026-12-16T06:14Z until 2027-01-15T06:14Z`). This fixer seat does not approve its own raise; `budget-raise-gate` remains pending owner/mandate review at this head.

Payments tried: replaced duplicate `PLATFORM_LIST` literal in `__init__.py` with `[Platform(p) for p in PLATFORMS]` (taken; eliminates dead `const.PLATFORMS`, `dead_members 3 -> 2` under the fixed counter, `dS +0.0000 NULL` under `<BASE>`'s scorer); deleting `__init__._LAZY_ATTRS`/`_lazy` (rejected: required by `tests/nightly_ha.py`, `tests/features.py`, `tests/entities.py`, and `__init__.py` mutation ledger); refactoring the 11 classes crossing 300 LOC, `config_flow`/`thermal_model` class constants, two newly visible clone pairs, `coordinator.device_info`, or `duty_switch.split` (not taken: all live outside `R12-SEAM-structure-counters` scope).

Five rows in `tests/structure_budgets.json` move upward or are added solely because the fixed `tests/structure.py` counters see previously blind spellings (`ADR-R12-014`); zero production code worsened (`dead_methods=0`, `import_cycle_modules=0`, `unloaded_package_imports=0`, `coordinator_private_reach=0`, `seam_cut_total=416`, `module_excess_loc=21584`, `coordinator_attrs=132`, `coordinator_multiassigned_attrs=99`, `const_modules_over_50=4`, `duplication` in-function `10`, all CC/LOC maxima unchanged):

- `class_excess_loc` `16437 -> 17277 (+840)`: `+833` across 11 classes crossing 300 LOC once in-package MRO base spans are included (`D7-k1-27`: `climate.HeatPumpOptimizerClimate` 0->129, `config_flow.HeatPumpOptimizerConfigFlow` 381->519, `config_flow.HeatPumpOptimizerOptionsFlow` 339->572, `sensor.DHWCostSensor` 0->15, `sensor.DHWEnergySensor` 0->2, `sensor.DHWHeatingPlanSensor` 0->111, `sensor.DHWTemperatureSensor` 0->15, `sensor.MixedHotWaterSensor` 0->25, `sensor.ObservedCOPSensor` 0->12, `sensor.SpaceHeatingPlanSensor` 0->84, `sensor._PlanSensorBase` 0->69), plus `+7` helper LOC (`677 -> 684`) from `coordinator.predicted_next_room_temp` exposed once `Package.external_bases` unwraps `ast.Subscript`.
- `dead_class_constants` new row `7` (`D7-k3-4`): `config_flow.HeatPumpOptimizerOptionsFlow.{_MENU_LABELS, _TOP_MENU, _OPTIONAL_ENTITY_KEYS}` and `thermal_model.ThermalModel.{_step_dhw_refused, _step_dhw_floor_injected, _step_dhw_draw_kw, _step_house}`.
- `dead_top_level_symbols` `0 -> 2 (+2, D7-k3-4)`: `__init__._LAZY_ATTRS` and `__init__._lazy` are no longer kept live by module `__getattr__`.
- `duplication_copies` `3 -> 5 (+2, D7-k1-31)`: `config_flow.py:2068 _page_schema == tariff.py:519 _one_per_day` and `price_model.py:773 prices_from_tibber_payload == scenario_savings.py:501 _collect_covered_hours`.
- `name_kept_members` `37 -> 39 (+2)`: `coordinator.HeatPumpOptimizerCoordinator.device_info` (`DataUpdateCoordinator` is outside the `*Entity` family, `D7-k1-1`) and `duty_switch.DutySwitchLearner.split` (builtin attribute name excluded from `unique_member()`, `D7-k1-7`).

Payments considered and why each was not taken:
- `const.PLATFORMS` duplicate literal in `__init__.py` (in scope): **taken** — replaced literal `PLATFORM_LIST` with `[Platform(p) for p in PLATFORMS]`, eliminating the dead symbol (`dead_members 3 -> 2` under the fixed counter; `dS +0.0000 NULL` under `<BASE>`'s scorer).
- Deleting `__init__._LAZY_ATTRS` / `__init__._lazy` (in scope, would pay `dead_top_level_symbols 2 -> 0`): **not taken** — `tests/nightly_ha.py:3170`, `tests/features.py:47344`, and `tests/entities.py:23153,23183` directly exercise `_lazy` / `__getattr__`, and `tests/mutation_ledger/killed_by/__init__.py/_lazy.RETURN_DEL.2594f5a5.json` pins `_lazy`. Deleting them breaks live test contracts.
- Splitting or shrinking the 11 classes crossing 300 LOC in `climate.py`, `config_flow.py`, `sensor.py`, or relocating `coordinator.predicted_next_room_temp`: **not taken** — all files are outside `R12-SEAM-structure-counters` scope (`tests/structure.py`, `const.py`, `__init__.py`).
- Deleting/refactoring `config_flow._MENU_LABELS`/`_TOP_MENU`/`_OPTIONAL_ENTITY_KEYS`, `thermal_model._step_*`, the two newly visible clone pairs (`config_flow.py`/`tariff.py`, `price_model.py`/`scenario_savings.py`), `coordinator.device_info`, or `duty_switch.split`: **not taken** — all live in files outside `R12-SEAM-structure-counters` scope; weakening the new counters to hide them would violate `ADR-R12-014`.

Architecture score: dS +0.0000 NULL

## Mutation proof

`__init__.py` (`PLATFORM_LIST = [Platform(p) for p in PLATFORMS]`):
`PROOF custom_components/heatpump_optimizer/__init__.py:133 STMT_DEL: killed by tests/structure.py, which the diff changed; green on the head and on an inert edit`
(`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD --mutant 'custom_components/heatpump_optimizer/__init__.py:133 STMT_DEL' --cmd 'python3 tests/structure.py'`; `mutant_run: per-mutant timeout 503s = max(60, 3 x max(tests/structure.py recorded 57s, this host's baseline 167.5s))`).

Hand mutations on scratch copies of `tests/structure.py` (baseline unmutated `r12_counter_self_check()`: `18 checks, 0 failed`):
- `M1` (`_import_edge_modules` revert `elif not src:` to `edges.add("__init__")`): `KILLED=True -> ['D7-k1-4/D14-k2-D5: import cycles and census see absolute, importlib/_lazy, and root-name imports']`
- `M2` (`live_census` revert dunder edge to unconditional `roots.add(("member", mod, cname, mname))`): `KILLED=True -> ['D7-k1-9: mutually-referencing dead symbols and dead chains read dead']`
- `M3` (`live_census` drop `if is_mod_getattr: return`): `KILLED=True -> ['D7-k3-4: module __getattr__ loads do not keep symbols live']`
- `M4` (`_OneSpelling` disable `update`/`setdefault` folding): `KILLED=True -> ['D7-k1-28/D7-k1-29: coordinator_writers and _OneSpelling fold reflective stores and reads']`
- `M5` (`const_names_read` disable `has_star` expansion): `KILLED=True -> ['D7-k1-30: const_names_read handles absolute, import-as, and star imports']`
- `M6` (`normalized_window` disable `visit_AnnAssign`): `KILLED=True -> ['D7-k1-31: duplicate_clones treats AnnAssign identically to Assign']`
- `M7` (`_class_mro_loc` drop `pkg.base_keys(key)` span sum): `KILLED=True -> ['D7-k1-27: class_excess and CoordinatorRoles include in-package base classes']`
- `M8` (`private_reach_sites` drop `n.attr == STATE_CONTEXT_ATTR and is_write`): `KILLED=True -> ['D7-k1-5/D7-k1-6: CoordinatorRoles sees 6 bindings and private_reach_sites flags _ctx writes']`
- `M8b` (`private_reach_sites` drop `attr == STATE_CONTEXT_ATTR and is_write` for `setattr`/`delattr`): `KILLED=True -> ['D7-k1-5/D7-k1-6: CoordinatorRoles sees 6 bindings and private_reach_sites flags _ctx writes']` (first run returned `KILLED=False`; added `set_ctx` using `setattr(c, '_ctx', None)` to `check_coord_roles_and_ctx()` and re-ran to kill it).
- `M10` (`ha_loaded_modules` ignore `const_platforms`): `KILLED=True -> ['D7-k1-1: ha_loaded_modules resolves both Platform.* and const.PLATFORMS']`

## Null control

At base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (unmodified `tests/structure.py`, `const.py`, `__init__.py`):
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `ok 84 counting rules hold`, `STRUCTURE RATCHET PASSED` (`class_excess_loc=16437`, `dead_top_level_symbols=0`, `dead_methods=0`, `duplication_copies=3`, `name_kept_members=37`, `seam_cut_total=416`, `module_excess_loc=21584`, `coordinator_attrs=132`, `coordinator_multiassigned_attrs=99`, `const_modules_over_50=4`, `import_cycle_modules=0`, `unloaded_package_imports=0`, `coordinator_private_reach=0`).
- `PLATFORM_LIST` equality against `[Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON, Platform.CLIMATE, Platform.SWITCH, Platform.DATETIME]`: verified equal in `tests/hastub` and identity-equal (`is Platform.X`) in real Home Assistant.
- Synthetic `tests/structure.py` self-check before fixes: all 17 initial `r12_counter_self_check()` assertions printed `FAIL` (exit 1); after fixes: `ok 102 counting rules hold`.

## Figures

- `tests/structure.py` self-check and ratchet at head (`PYTHONPATH=tests/hastub python3 tests/structure.py`): `ok 102 counting rules hold`; re-recorded 5 rows in `tests/structure_budgets.json` (`class_excess_loc` `16437 -> 17277`, `dead_class_constants` new `7`, `dead_top_level_symbols` `0 -> 2`, `duplication_copies` `3 -> 5`, `name_kept_members` `37 -> 39`); 16 unchanged rows match base.
- `D14-k2-D5` (`PYTHONPATH=tests/hastub python3 $EXPORT/nsb_import_cycle.py`): base `none=0, relative=3, absolute_from=0, absolute_import=0, importlib=0`; head `none=0, relative=3, absolute_from=3, absolute_import=3, importlib=3`.
- `D7-k1-30` (`PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/a4/m1_const_fanout_hole.py`): base `baseline=50(4), relative=51(5), binding=51(5), absolute=50(4), star=1(4)`; head `baseline=50(4), relative=51(5), binding=51(5), absolute=51(5), star=51(5)`.
- `D7-k1-29` (`PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/a4/m1_seam_spelling_hole.py`): head `baseline=416, attr=420(+4), getattr=420(+4), dict_get=420(+4), obj_getattr=420(+4), dunder_getattr=420(+4), attrgetter=420(+4)`.
- `D7-k1-28` (structure-only probe using `m1_lib.py` plants from `$EXPORT/harnesses/a4/m1_reflective_writes_hole.py`): head `baseline=132/99`, all 7 arms (`attr`, `setattr`, `obj_setattr`, `dict_item`, `vars_item`, `dict_update`, `vars_update`) `133(+1)/100(+1)`.
- `D7-k1-31` (2-file pair comparison using `m1_dup_annotation_hole.py` plants against `8178ae9f36:tests/structure.py` and head): `plain` base `1/0`, head `1/0`; `annotated` base `0/0`, head `1/0`; `control_plain` base `2/3`, head `2/3`; `control_annotated` base `1/3`, head `2/3`.
- `D7-k1-27` (structure-only comparison using `m1_mixin_hole.py` plants against `8178ae9f36:tests/structure.py` and head): `plain` base `+60/+60/+2/+2`, head `+60/+60/+2/+2`; `mixin_same` head `+61/+63/+2/+2`; `mixin_module` base `+0/+3/+0/+0`, head `+61/+3/+2/+2`; `opt_plain` base `+60`, head `+60`; `opt_mixin_module` base `+0`, head `+61`.
- `D7-k1-1` & `D7-k3-4` (companion `M6_reach_head.py` patched to parse `ListComp` `PLATFORM_LIST` from `const.PLATFORMS`, plus combined plant comparison vs `8178ae9f36:tests/structure.py`): `M6_reach` base `unreachable_total=7, unreachable_ha_name_exempt_outside_entry=1`; head `unreachable_total=6, unreachable_ha_name_exempt_outside_entry=0` (`const.PLATFORMS` live). Combined plant: `async_setup_helpers` ctrl `True -> True`, module `async_setup_entry` `False -> True`, `CvIsOn.is_on` `False -> True`, dropping `datetime` from `const.PLATFORMS` removes `datetime` from `ha_loaded_modules()` and flags `datetime.py`'s `PARALLEL_UPDATES` and `async_setup_entry` dead. (`CvSetup.async_setup` is dead in a 1-file package, kept by real untyped `.async_setup` calls in `__init__.py` and `coordinator.py` in full-tree resolution.)
- `D7-k1-9` (combined plant comparison vs `8178ae9f36:tests/structure.py`): `_depth_ctrl` `True -> True`, `_depth_a`/`_depth_b` `False -> True`, `a2_pair_pub_a`/`a2_pair_pub_b` `False -> True`, `StaleWindowCtrl` `True -> True`; self-referencing `StaleWindowSelf` with `__or__` caught by `check_reachability_fixpoint()` (`_SelfRef`) after fixing dunder rooting.
- `D7-k1-2` (combined plant comparison vs `8178ae9f36:tests/structure.py`): param `headroom` `False -> True`, unused import `threshold` `False -> True`.
- `D7-k1-7` (combined plant comparison vs `8178ae9f36:tests/structure.py`): `ExtCtrl.rounded_total` `True -> True`, `ExtGet.get` in `name_kept` `False -> True`, `clamp_power` `True -> True`, `clip` `False -> True`. (`ExtStrip.strip` stays name-kept in the full repo due to untyped `.strip()` calls; dead when all `.strip()` receivers are literals/typed `str`, verified by `r12_counter_self_check()`.)
- `D7-k1-11` (combined plant comparison vs `8178ae9f36:tests/structure.py`): `A2_PUB_SINGLE` `True -> True`, `A2_PUB_U1`/`A2_PUB_U2` `False -> True`, `_A2_PRIV_SINGLE` `True -> True`, `_A2_PRIV_U1`/`_A2_PRIV_U2` `False -> True`.
- `D7-k1-12` (combined plant + `Cusum` check vs `8178ae9f36:tests/structure.py`): `_a2_as_local_top` `True -> True`, `_a2_as_local_nested` `False -> True`, `_a2_span_nested` `False -> True`, `Cusum._a2_unused_span_ctrl` `True -> True`, `Cusum._a2_unused_span_hole` `False -> True`.
- `D7-k1-4` (batched comparison vs `8178ae9f36:tests/structure.py`): `control_rel` both `[['plant_a', 'plant_b']]` + unused `threshold`; `abs_self` base `[]`/`[]`, head `[['plant_a', 'plant_b']]` + unused `threshold`; `importlib_call` base `[]`, head `[['plant_a', 'plant_b']]`; `pkg_root_name` base `[]`, head `[['__init__', 'plant_c']]`.
- `D7-k1-3` (batched comparison vs `8178ae9f36:tests/structure.py`): `control` both `threshold`; `docstring` base `[]`, head `threshold`; `log_msg` base `[]`, head `threshold`.
- `D7-k1-5` & `D7-k1-6` (batched comparison vs `8178ae9f36:tests/structure.py`): `control_direct` both `('_prices', 'read', '_rc')`; `partial` base `[]`, head `('_prices', 'read', '_rc')`; `executor` base `[]`, head `('_prices', 'read', '_rc')`; `ann_local` base `[]`, head `('_prices', 'read', 'rows')`; `cast_local` base `[]`, head `('_prices', 'read', 'rows')`; `tuple_unpack` base `[]`, head `('_prices', 'read', 'rows')`; `ent_param` (`HeatPumpOptimizerEntity`) base `[]`, head `('_prices', 'read', 'ent_param')`; `ent_untyped_Any` / `list[HeatPumpOptimizerEntity]` loop base `[]`, head `[]` (untyped / container elements are outside `ReceiverTypes`); `ctx_write` base `[]`, head `('_ctx', 'write', 'ctx_write')`; `ctx_del` base `[]`, head `('_ctx', 'write', 'ctx_del')`; `ctx_read_hop` both `('_prices', 'read', 'ctx_read_hop')`.
- `tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `MODE: SCOPED -- 41 script(s) run, 3 scoped out.` (6 changed files).
- `tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 8178ae9f363a`.
- `tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED`.
- `tools/audit/seat/features_block.py` (`tests/features.py` `structure.py` blocks): `ALL 39 FEATURES BLOCK PASSED` plus 3/3 `#361` `recorded_at` checks passed.
- `tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a (a data-file read is not seen)`.
- `node tools/policy/policy_lint.mjs` at `babd894a7180`: `TOTAL: 0 error(s) across 58 policy file(s)` and `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/` (exit 0; previously `FIXTURE VACUOUS: check 'counts' produced 12 error(s) on the rot fixtures, 13 required` at `34dbfaaa74e4`).
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `node tools/policy/fragments_sync.mjs`: `FRAGMENTS ok: 13 canonical fragment(s)`.
- `node tools/policy/policy_lint_mutants.mjs`: `MUTANTS ok: every check this clone could drive turns the acceptance red when it is emptied` (`record checkCounts` -> 0/13, `record CAP_RES` -> 2/13).
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: `RESULT uncovered_files=0 count`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py` at `babd894a7180`: `ok 102 counting rules hold`, `STRUCTURE RATCHET PASSED` (22/22 budget rows matching).
- `tests/entities.py`, `tests/doc_claims.py`, `tests/arch_score.py`: started locally under shared VM load (`loadavg ~10-13`, 3 concurrent fixer jobs) and hit the 10-minute command timeout before completion (`arch_score.py` printed 38 `ok` lines and 0 failures before timeout); left to CI's full scoped gate.

## Red checks

- `policy_lint` (repaired from `34dbfaaa74e4` `prepr.sh` refusal): adding `dead_class_constants` raised `tests/structure_budgets.json` from 21 to 22 metrics, matching the hardcoded `22 budgets` literal in `tools/policy/fixtures/policy-rot/counts.md:3` so check `counts` dropped from 13 to 12 errors; changed line 3 to `999 budgets` (matching the fixture's `999` cap lines) without weakening `counts` or lowering `REQUIRED_ROT.counts.count`. `prepr.sh` / `node tools/policy/policy_lint.mjs` is already the cheapest detector; now passes (`FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes`).
- `budget-raise-gate`: `tests/structure_budgets.json` records 5 upward/new rows purely from fixed counters seeing previously blind spellings (`ADR-R12-014`); no cheaper detector removes an intentional budget re-record, and approval is gated on owner/mandate review (`#3394` comment `7761231887`, `scope all`, active until `2027-01-15T06:14Z`). See `## Raise justification`.

## Forward-carry

n/a: `tools/audit/archscore/counters.py` and `tools/audit/archscore/metrics/common.py` hold `D7-k1-17` (`#4677`) and the archscore halves of `D7-k1-9`, `D7-k1-11`, `D7-k1-27`, `D7-k1-28`, and `D7-k1-31` (`ADR-R12-021`, assigned to `R12-ARCHSCORE-COUNTERS` on `handoff/audit-r12-roster`; `origin/handoff/audit-r11-roster`, which `roster_lib.round_ref()` selects until round 12 lands on `main`, does not list round-12 groups yet).

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
