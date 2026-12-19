STATUS: FINAL

# R12 pre-intake finder: D7 slice 1 (seat D7-s1: steps M1 and M7)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktree.

## Slice and denominator
- Slice rule (FIND.md): `dev/audit/config/scopes.json` gives D7 seats [s1, s2, s3]; index 0 leaves remainder 0 = k-1, so this slice is s1: steps M1 and M7 over `**`.
- Enumerator: `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D7-s1` -> 128 lines (every `custom_components/heatpump_optimizer/*.py`, cell M1+M7).
- M1: universe=128 examined=128 (`subseats/a4/readings.tsv`, one row per module from structure.py's own functions; per-module sums close to `measure()` on all 11 per-module metrics).
- M7: universe=128 examined=128 at the package level: every archscore metric is a package-wide count, so each counter was tested over the whole tree; every instance behind each non-zero Python metric was enumerated and dispositioned (a5: 55 coupling instances; a6: duplication 7 groups/16 members, shape 10 classes, literal 33+ classes, coord_footprint top contributors).
- Baseline readings: `PYTHONPATH=tests/hastub python3 tests/structure.py` -> STRUCTURE RATCHET PASSED, 21 budget keys all at budget; `python3 tools/audit/archscore/vector.py .` -> 25 metrics, 12 at zero.

## Method
Six sub-seats, each in its own detached worktree at the baseline:
- a1: M1 zero counters (dead_methods, dead_top_level_symbols, coordinator_private_reach, import_cycle_modules, unloaded_package_imports) plus name_kept_members.
- a4: M1 non-zero counters, per-module readings, and the archscore metrics the ratchet lacks.
- a2: M7 zero counters (dead/unused family) plus an independent AST-reachability census.
- a3: M7 zero counters (hub_solve_writes, untyped_payload_keys, family_splits, family_orphan_overrides, unused_boundary_imports, card_dead_definitions).
- a5: M7 coupling opportunities.
- a6: M7 clone opportunities.

Every counter-hole finding has a control plant that moves its counter and a respelled plant that does not, both run and quoted. Every opportunity finding is a patch that scores admissible with dS > 0, with its behaviour scripts at baseline counts and a revert that reads 0.0000.

Harnesses are under `harnesses/<sub-seat>/`. To run one, copy that directory to `<baseline worktree>/harnesses/` and run the finding's `harness` command from the worktree root.

## Findings: 41 (9 medium, 32 low; M1 13, M7 28)
Four cross-seat duplicates were merged by mechanism, recorded under `also_seams`:
- reference vs reachability (a2 + a1);
- import-edge spellings (a1 + a2);
- coordinator role binding (a1 + a2);
- package-local base or mixin outside the class span and C4 flatten (a4 + a2).

Security/privacy findings: 0.

- `D7-k1-1` M1 medium (a1, tests/structure.py (is_dead_symbol, dead_members.is_root_member)): Home Assistant convention names are exempted by NAME ALONE, in any module and on any class: dead_top_level_symbols skips any top-level symbol named in HA_CONVEN
- `D7-k1-2` M1 low (a1, tests/structure.py (bound_references, unloaded_package_imports)): Name resolution in two counters is scope-blind: a parameter or local of the same name as a module binding counts as a load of that binding. bound_references res
- `D7-k1-3` M1 low (a1, tests/structure.py (unloaded_package_imports)): unloaded_package_imports exempts a binding whenever its name appears as a whitespace/dot-separated word in ANY string constant of the module -- docstrings and l
- `D7-k1-4` M1 low (a1, tests/structure.py (import_cycle_modules, unloaded_package_imports, import_bindings)): The package import graph and import census keep only `from .m import ...` edges, so three spellings of an import are invisible: (a) an absolute self-import `fro
- `D7-k1-5` M1 low (a1, tests/structure.py (CoordinatorRoles)): coordinator_private_reach finds the coordinator only through parameter annotations, direct package calls, self.coordinator on a CoordinatorEntity subclass, entr
- `D7-k1-6` M1 low (a1, tests/structure.py (private_member / private_reach_sites)): The coordinator's state-context slot `_ctx` is excluded from private_member for writes as well as reads: a foreign module assigning or deleting coord._ctx reads
- `D7-k1-7` M1 low (a1, tests/structure.py (dead_members.unique, bound_references untyped arm)): A load off a value outside the package keeps same-named package definitions alive and counts nowhere: an untyped `x.n` reaches every class member n, and name_ke
- `D7-k1-8` M1 low (a1, custom_components/heatpump_optimizer/coordinator.py, custom_components/heatpump_optimizer/pump_signals.py): Two of the 37 name_kept_members are dead: HeatPumpOptimizerCoordinator.dhw_temperature and PumpSignals.dhw are read by no code in the package or the tests; each
- `D7-k1-9` M7 medium (a2, tests/structure.py (bound_references, dead_members) + tools/audit/archscore/metrics/public_surface.py): dead_members and public_unused count a load FROM DEAD CODE as liveness, so dead code that references other dead code reads live: vector.py describes dead_member
- `D7-k1-10` M7 medium (a2, tools/audit/archscore/counters.py (unread_private_globals)): C7 unread_private_globals, the counter ABOUT.md lists as closing red-team attempt 08's keep-alive registry, reads a module-level private binding as 'read' when 
- `D7-k1-11` M7 low (a2, tests/structure.py (measure top_level_defs, top_level_names) + tools/audit/archscore/counters.py (C7) + metrics/common.py (Pkg.tops)): Every census of unused module-level names indexes only a plain Name target, so a constant bound by unpacking -- the package's own idiom, 45 names at baseline (e
- `D7-k1-12` M7 low (a2, tests/structure.py (Package, dead_members, top_level_defs)): No dead/unused census enumerates a def NESTED in a function: structure's Package makes it part of the enclosing unit ('as its closure is'), top_level_defs reads
- `D7-k1-13` M7 medium (a3, tools/audit/archscore/metrics/common.py (Engine._propagate / references)): hub_solve_writes: a hub reaches a callee's parameter only at a direct call of a resolved top-level package function or method (common.Engine._propagate binds ar
- `D7-k1-14` M7 medium (a3, tools/audit/archscore/metrics/common.py (Engine.ev / step / _derive_aliases)): hub_solve_writes: the role engine types a value only as the coordinator, a coordinator attribute path (or an alias the coordinator's own constructor derives) or
- `D7-k1-15` M7 low (a3, tools/audit/archscore/metrics/common.py (Engine._returns)): hub_solve_writes: C15 reads what a call returns from `return` statements only (Engine._returns), so a hub a generator yields -- a @contextlib.contextmanager tha
- `D7-k1-16` M7 medium (a3, tools/audit/archscore/metrics/hub_solve_writes.py (event_roots)): hub_solve_writes (C16): an event root is a coordinator method passed BY REFERENCE (`self._on_x`, also inside `partial(self._on_x)`) to a call outside the packag
- `D7-k1-17` M7 low (a3, tools/audit/archscore/metrics/common.py (Engine.ev) and tools/audit/archscore/counters.py (reflective_writes)): hub_solve_writes and the C2 tripwire both miss `vars(hub).update(..)`: Engine.ev reads `vars(x)` as a call with no role, so a MUTATOR call on it is no hub site,
- `D7-k1-18` M7 medium (a3, tools/audit/archscore/metrics/untyped_payload_keys.py (Flow.expr_keys / var_keys)): untyped_payload_keys: Flow.expr_keys follows dict displays, dict(..), names, cast and package calls; any other dict-valued expression returns NO keys and NO dyn
- `D7-k1-19` M7 low (a3, tools/audit/archscore/metrics/untyped_payload_keys.py (is_any / any_aliases)): untyped_payload_keys (C1/C1b): is_any reads an annotation by its last dotted name ('Any'/'object') and resolve_aliases resolves only module-level ASSIGNMENTS (_
- `D7-k1-20` M7 low (a3, tools/audit/archscore/metrics/family_splits.py): family_splits: the census sorts entity names in en and sv only (load_rows reads two catalogues, measure loops ('en', 'sv')), while the package ships six catalog
- `D7-k1-21` M7 low (a3, tools/audit/archscore/metrics/family_splits.py (overrides)): family_orphan_overrides (C6/C6b, gate-only): family_splits.overrides reads const.ENTITY_FAMILY_OVERRIDES only when its value is a dict display and keeps only it
- `D7-k1-22` M7 low (a3, tools/audit/archscore/metrics/layering.py (unused_boundary_imports)): unused_boundary_imports (C19, gate-only): the tripwire reads only `import`/`from .. import` statements, but layering ranks a module by its external roots includ
- `D7-k1-23` M7 low (a3, tools/audit/archscore/metrics/layering.py (unused_boundary_imports)): unused_boundary_imports (C19): its string-annotation arm parses EVERY string constant under 200 characters as an expression and counts its names as reads, so an
- `D7-k1-24` M7 low (a3, tools/audit/archscore/metrics/card.py (dead_definitions)): card_dead_definitions: a definition counts as used when its name appears as any other identifier token in the card, its own body included (dead_definitions coun
- `D7-k1-25` M7 low (a3, tools/audit/archscore/metrics/card.py (definitions)): card_dead_definitions: definitions() takes a class member only as `name(..) {` preceded by `; } { static get set async *`, so an ES2022 private method `#name(..
- `D7-k1-26` M7 medium (a3, tools/audit/archscore/metrics/untyped_payload_keys.py (measure: producer set)): untyped_payload_keys: the census has one producer, the return of _async_update_data. The package also publishes coordinator.data outside the cycle -- _publish_u
- `D7-k1-27` M1 medium (a4, tests/structure.py (class_excess, CoordinatorRoles); tools/audit/archscore/counters.py:flatten): tests/structure.py prices a class as its own ClassDef node: class_excess_loc/max_class_loc read span_loc(cls), and CoordinatorRoles seeds the coordinator only f
- `D7-k1-28` M1 low (a4, tests/structure.py:coordinator_writers (and tools/audit/archscore/counters.py:reflective_writes)): coordinator_writers counts a coordinator attribute store only when it is spelled `<coord>.a = v` or `setattr(<coord>, "a", v)`. It does not route through struct
- `D7-k1-29` M1 low (a4, tests/structure.py:_OneSpelling): seam_cut_total reads a member access in any spelling _OneSpelling folds (getattr/hasattr/setattr/delattr with a literal name, type(x), vars(x)[...], x.__dict__[
- `D7-k1-30` M1 low (a4, tests/structure.py:const_names_read): const_names_read, the reading behind const_modules_over_50, recognises `from .const import X`, `const.X` off `from . import const`, and an absolute module strin
- `D7-k1-31` M1 low (a4, tests/structure.py:normalized_window (and tools/audit/archscore/counters.py:_statement_form)): The clone census's normalization (normalized_window, shared by duplication_copies and in_function_copies, and by archscore's gapped window through _statement_fo
- `D7-k1-32` M7 low (a5, custom_components/heatpump_optimizer/comfort_band.py): comfort_band.violations spells the everyday comfort pair's four checks (night above day, empty day window, day and night outside the band) inline, as a second c
- `D7-k1-33` M7 low (a5, custom_components/heatpump_optimizer/coordinator.py (price-list reader) / price_model.py (ingress)): Coordinator._known_prices_for reads each self._prices row through price_model's private ingress parser _raw_value (the value/total/price key fallback). But self
- `D7-k1-34` M7 low (a5, custom_components/heatpump_optimizer/coordinator.py (async_shutdown / _spawn)): async_shutdown ends by clearing self._background_tasks after awaiting it (an in-place write to coordinator-held state after an await). The set already keeps its
- `D7-k1-35` M7 low (a6, custom_components/heatpump_optimizer/coordinator.py): The coordinator builds its entity reader, `entry_reader(self.hass, ctx._config, now=dt_util.utcnow)` (the entry's staleness options handed Home Assistant's UTC 
- `D7-k1-36` M7 low (a6, custom_components/heatpump_optimizer/optimizer.py): The scalar objective and its batch twin each compute what the grid sees: the combined shipped draw `space if dhw is None else space + dhw` and the received draw
- `D7-k1-37` M7 low (a6, custom_components/heatpump_optimizer/inputs.py): `InputReader.read` and `InputReader.read_state` both open with `reading, state = self._begin(...)` and `if state is None: return self.health.record(reading)`, t
- `D7-k1-38` M7 low (a6, custom_components/heatpump_optimizer/tariff.py): The soft top-k kernels write two rules more than once. (a) The logistic weight `z = np.clip((x - mid) / scale, -60, 60); w = 1/(1 + exp(-z))` appears twice in `
- `D7-k1-39` M7 low (a6, custom_components/heatpump_optimizer/thermal_model.py (and valve_store.py)): Three physical laws are written in both the scalar steps and their batch twin, which is duplication group 6, three members (thermal_model.py:3657 `_simulate_ste
- `D7-k1-40` M7 low (a6, custom_components/heatpump_optimizer/services.py): services.py declares its own rule at :132-135 ("One validator per setting, shared by the service that saves it and the what-if that prices it") and owns `_float
- `D7-k1-41` M7 low (a6, custom_components/heatpump_optimizer/wood_fuel.py): `wood_fuel.night_advice` returns the no-advice record `{"action": "none", "text": "", "when": None, "reason": ""}` literally at three exits, a literal class x3.

Combined M7 opportunity prototypes:
- a6, all 7 clone patches: dS +12.0176, duplication_copies 9 -> 3.
- a5, all 3 coupling patches: dS +5.8054. The +5.44 from shared_inplace_writes 1 -> 0 is a class weight on a one-line deletion; the finding records that it overstates the gain.

## Non-findings
Examined and held, each with its command and reading: about 380 lines across `subseats/*/nonfindings.md`. They include:
- 37 + 9 + 42 respellings the counters do catch;
- 35 name-kept members with a real reader;
- the reachability census: 0 unreachable symbols over 6012, with a planted control that catches 7 of 7;
- six arch-only metrics confirmed gated by the arch-score check;
- 52 coupling instances and the rest of the clone classes, each with a recorded disposition.

## Coverage gaps (reasons in `subseats/*/coverage.md`)
- Long suites not run on the M7 patches: tests/entities.py (about 3900 s), stress.py (needs the gate lease; P4 and P5 add calls in hot loops), card*.mjs and doc_claims. The host was shared at load 9-23 on 4 cores.
- The snapshots -> store layer split (sound move, about 830 lines) was not prototyped.
- The config_flow text-selector factory (+0.097) was not prototyped.
- The a3 de/fi/nb/da family plant was not run through tests/entities.py.
- Holes in the false-positive direction (live code read as dead) are out of scope.
- Clone respellings that change the logic's shape were not planted.
- Seam-cut write spellings were not planted.
- The vector.py copies of the structure.py zero counters were re-planted only where a2 and a3 covered them.
