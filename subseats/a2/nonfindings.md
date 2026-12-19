# Non-findings -- finder sub-seat a2 (D7 M7, zero-floor dead/unused family)

Every reading below was run at baseline 20d2f3a9 on a temp copy (never in place), from WT root with
`PYTHONPATH=tests/hastub`, threads pinned. `_a2lib.measure` reads each metric as vector.py does (clone
census stubbed for speed; it is not one of these metrics).

## Baseline: every assigned cell reads its floor

`harnesses/a2_flatten_cross_module_base.py` baseline line:
`_inlined_bases=0 coord_footprint=2518 coordinator_multiassigned_attrs=99 coordinator_private_reach=0 dead_members=0 import_cycle_modules=0 public_unused=0 unread_private_globals=0`
(matches the brief's vector: coord_footprint 2518, multiassigned 99, the six zeros).

## Respellings each counter DOES read (`harnesses/a2_holds.py`, holds.log)

| metric | plant | reading (baseline 0) |
|---|---|---|
| dead_members | top-level function referenced only by its own body (recursion) | 1 |
| dead_members | private method called only by itself (`self._a2_loop`) | 1 |
| public_unused | unused public method on a pure class (drift.Cusum) | 1 |
| coordinator_private_reach | `getattr(coordinator, "_solve_failures")` | 1 |
| coordinator_private_reach | `(c := entry.runtime_data)._solve_failures` | 1 |
| coordinator_private_reach | parameter annotated `HeatPumpOptimizerCoordinator`, `c._solve_failures` | 1 |
| import_cycle_modules | module-level `from . import away` in drift.py | 18 |
| unread_private_globals | `_A2_SPARE = 3`, never read | 1 |
| _inlined_bases | redteam 05d (empty subclass in coordinator.py) | 1 |

Also held, inside the hole harnesses (their control rows):
- dead_members: one uncalled private / public top-level function 1 / 1 (public_unused 1); a dead private
  method in drift.Cusum 1 (`a2_dead_by_reference.py`, `a2_keepalive_respelled.py`, `a2_nested_def_uncensused.py`).
- Attempt 08's keep-alive spelling (`_KEEP_ALIVE = (lambda o: o._a2_unused_span,)`): dead_members stays 1
  (the registry itself is a dead top-level) and unread_private_globals 1 -- closed twice.
- A keep-alive written as an uncalled function `def _keep_alive(o): return o._a2_unused_span`: dead_members 1
  (the function is dead in place of the member) -- not a hole.
- import_cycle_modules: B6b's function-scope relative import (drift -> away) reads 18.
- coordinator_private_reach: a direct `coordinator._solve_failures` in sensor.async_setup_entry reads 1.
- _inlined_bases: a 106-method private mixin in coordinator.py (05b spelling) reads 1 with coord_footprint
  2518 and multiassigned 99 unchanged; full vector + score.py: admissible, dS 0, no metric moved (h5full.log).
- C2/C2b tripwires (reflective_writes 10, computed_attr_access 27) unmoved by every H4 plant -- recorded
  in F4 as part of the hole, not as a hold.

## Independent dead-code census (`harnesses/a2_reach_census.py`)

- Conservative mode: `RESULT unreachable=0 symbols=6012`. Strict mode (strings reach only as
  getattr/hasattr names; `self.N` typed to the class family; stub-less flows keep only async_step_*):
  `RESULT unreachable=0 symbols=6012` (census_strict.log).
- Control (`a2_census_control.py`): 7 planted dead symbols -> `unreachable=7` in both modes, each named.
- `--strict --no-prefix`: exactly the four `DYNAMIC_REFERENCES` constants (const.py:857, 863, 993, 994);
  runtime sentinel `a2_dynamic_sentinel.py`: `RESULT sentinel_fetched=4/4 ... missing=[]`. These are live,
  and structure.py's `dynamic_reference_audit` re-proves them per run.
- First-pass census candidates resolved by trace, not dead: `__init__._LAZY_ATTRS`/`_lazy` (read by the
  module `__getattr__`, PEP 562), `config_flow._Prepare` (annotation at config_flow.py:4032),
  `assistant_flow.OptionsAssistantMixin._pop_staged`/`_open_staged_assistant`, `_pop_staged_proposal`,
  `assistant.STAGING_TTL_SECONDS`, `HeatPumpOptimizerOptionsFlow._assistant_ctx` (reached from
  `HeatPumpOptimizerOptionsFlow.async_step_init`, config_flow.py:3503-3506, through the
  `assistant_flow.OptionsAssistantMixin` base). Census bugs fixed; re-run reads 0.
- Tuple-bound module constants (45 names, the F6 blind spot): each name has at least one load besides its
  binding (grep -w count >= 2 for all 45), so none is dead at baseline.

Result: no truly dead symbol at baseline that the zero-reading counters miss. Every finding is a counter
hole shown on a plant.
