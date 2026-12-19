# Non-findings — R12 D7 slice 1, sub-seat a1 (step M1, floor counters)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Every command runs from the WT root with
`PYTHONPATH=tests/hastub`, the harness copied to `WT/harnesses/`. Plants go into temp copies only.

## Spellings the floor counters do see (37 of 37 matched expectation)

Command: `PYTHONPATH=tests/hastub python3 harnesses/m1_spellings_seen.py` -> `RESULT mismatches=0`
(each line below is a `RESULT seen[...]` line of that run; 1 = the planted row is counted).

dead_top_level_symbols (`is_dead_symbol` over `bound_references`):
- plain dead function: 1
- listed only in `__all__` (a string is not a use): 1
- only self-recursive (own-body recursion excluded): 1
- only named in a string constant: 1
- re-exported by `from .m import x` with no reader of the re-export: 1
- string annotation only (`x: "Stale"`): 1 — over-report direction, not a hole
- name read as an untyped attribute `o.summary()`: 0, expected 0 — the documented arm 4 of
  `bound_references` (an untyped receiver reaches every top-level name). Recorded as documented; its
  extension to receivers the AST CAN place outside the package (`np.clip`) is finding 8.

dead_methods (`dead_members`):
- plain dead method: 1; property dead: 1
- reached only from its own body: 1
- reached only from another dead member (`_describe_total`): 1 — the reachability fixpoint holds
  (a first plant named `report` read 0 because `ConfigNotices.report` loads on an untyped receiver keep
  every `report` alive: the finding-8 mechanism, not this one)
- named only through `getattr(t, n)` with a variable name: 1 (over-report direction)
- reached only from a dead MODULE-LEVEL function: 0, expected 0 — module-level functions are
  roots by the documented definition, and `dead_top_level_symbols` counts the function, so the
  ratchet still moves by 1. Not a hole of the pair.

coordinator_private_reach (`private_reach_sites` over `CoordinatorRoles`), each 1:
annotated parameter read; `c = entry.runtime_data` alias; walrus alias; `getattr(c, "_prices")`;
`setattr(c, "_prices", ...)`; in-place `c._prices.append(...)`; `c._ctx` hop then `ctx._config`;
closure inside a foreign function; coordinator passed positionally to a package helper; passed by
keyword; stored on `self._c` in a holder class then read.

import_cycle_modules, each 1: module-level pair (incl. `from .x import *`); function-scope import
(the docstring's B6b case); `from . import plant_y` (module); import inside `try/except ImportError`;
import in the `else:` of `if TYPE_CHECKING:`; import under `if not typing.TYPE_CHECKING:`.
Excluded by definition, 0 as expected: an import only under `if typing.TYPE_CHECKING:`.

unloaded_package_imports, each 1: plain unused; aliased unused; function-scope unused;
`from . import tariff` unused; bound then only stored (`threshold = None`). Excluded by definition,
0 as expected: a binding another module re-imports and reads.

## Baseline readings that held

- All five floor rows read 0 at the baseline in every case of
  `harnesses/m1_counter_holes.py` (`arm=baseline` lines), name_kept_members 37.
- Fast mode equals full mode on the rows it measures: `--case unloaded_import_named_in_any_string
  --full --no-baseline` reads control 1 / holes 0 / 0, the same as the default (stubbed) run.
- `harnesses/m1_cycle_extra_edges.py`: adding to the import graph every edge the counter drops
  (`_async_lazy`/`_lazy`/`import_module` literals — 16 sites in `__init__.py` — `from . import N` of a
  package-root name, absolute self-imports) still gives `RESULT cycle_modules_with_extra_edges= 0`:
  finding 5 is a hole with no baseline miss.
- `harnesses/m1_reach_partial_baseline.py`: treating every `partial(f, coord, ...)` as a call of
  `f` gives `RESULT private_reach_sites_partial_as_call= 0` (baseline 0): the package's three
  coordinator hand-offs through partial (`coordinator.py:3880`, `:7647-7648`, `boost.py:698`) reach no
  private member today; finding 6 has no baseline miss.
- Members exempted by convention name on classes without an HA base (`harnesses`-free check in the
  seat's exploration, reproduced by reading `HA_CONVENTION_*` hits): `HeatPumpOptimizerCoordinator.
  device_info` (read at `entity.py:341`), `._async_update_data`, `QuarantiningStore/LedgerStore.
  _async_migrate_func` — all genuinely live. The baseline miss of finding 1 is const.PLATFORMS only.
- Top-level convention symbols outside HA-loaded modules: `fault_log.async_setup` and
  `off_restore.async_setup` are live through `(await _async_lazy(hass, ...)).async_setup(...)` in
  `__init__.py:353/:367` (the untyped arm), so the exemption is not what keeps them.
- ConfigFlow/OptionsFlow subclass exemption: two classes, `HeatPumpOptimizerConfigFlow`
  (registered by `domain=`) and `HeatPumpOptimizerOptionsFlow` (bound by a load) — both live.
- `DYNAMIC_REFERENCES`: its four entries are re-proved on every run; the baseline structure run is
  green with no `dynamic_problems` (brief's baseline reading), so none is stale.

## name_kept_members: 35 of 37 have a real reader

Command: `PYTHONPATH=tests/hastub python3 harnesses/m1_name_kept_dead.py` (sentinel for the two dead
ones; the 35 below were checked by reading every load site of the name, listed by the AST census in
the seat's exploration):
- `dhw_planner._Horizon` (Protocol, 17 members): `dhw_pins, dt, holiday_flags, humidity, initial_state,
  n_steps, outdoor_temps, prices, start_time, step_hours, step_weekdays, valve_targets` are read as
  `h.<name>` in dhw_planner; `external_heat_kw, precipitation, solar_radiation, wind_speeds` are read
  through `WeatherSeries.from_horizon(h)` (`dhw_planner.py:854` -> `thermal_model.py:3101-3107`, an
  `Any` receiver). Live.
- `name_match.Named` (Protocol, 6): read as `record.<name>` at `name_match.py:331-351`. Live.
- `_BoostCoord.adopt_action` / `HeatPumpOptimizerCoordinator.adopt_action`: `coord.adopt_action(...)`
  at `boost.py:485, :709` on the coordinator typed as the Protocol. Live.
- `_ShowFormParent.async_show_form`: `parent.async_show_form(...)` at `config_flow.py:879`. Live.
- `HeatPumpOptimizerCoordinator.prices`: `coordinator.prices` at `debugger.py:171`. Live.
- `as_dict` on AccuracySample (`accuracy.py:456`), StorageComponent (`battery.py:168`), BoostState
  (`coordinator.py:2555`), PumpSignals (`coordinator.py:7830`), SysIdResult (`sysid.py:2798`). Live.
- `EntityRecord.domain` (`device_prefill.py:233`), `FlowCurveBias.observe` (`coordinator.py:993`),
  `PumpSignals.space_heat` (`coordinator.py:1182, :5087`; sentinel reads 50 on cycle_lane),
  `QuarantiningStore.async_load` (Store API, `store.async_load()` across the package). Live.

## Candidate spellings tried that were holes (see findings.jsonl), listed for the denominator

dead_top: self-referencing dead class; mutually recursive dead functions; same-name param/local;
convention name in a non-HA module; platform dropped from PLATFORM_LIST; top-level function named
like a numpy function (`clip`). dead_methods: convention-named method on a plain class (`async_setup`,
`is_on`); member named like a builtin method (`get`, `strip`). unloaded_package_imports: name in a
docstring; name in a log message; same-name param; absolute self-import. import_cycle_modules:
absolute self-import; `importlib.import_module` call; `from . import <package-root name>`.
coordinator_private_reach: partial; executor-job hand-off; annotated local; cast; tuple unpack;
`ent.coordinator` hop; `_ctx` write; `_ctx` delete.

## Not tried, with reason

- `vars(coord)["_x"]`, `coord.__dict__["_x"]`, `object.__setattr__(coord, "_x", v)`,
  `operator.attrgetter("_x")(coord)`: reflective spellings the private-reach docstring does not claim
  and the arch score prices separately (`reflective_writes`); judged out of the realistic set.
- A cycle through a subpackage submodule (`from .sub import mod`): the package has no subpackage
  (only `brand/`, `translations/`, `www/`, no `.py` under them), so the spelling cannot occur today.
