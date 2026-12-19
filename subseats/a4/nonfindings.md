# D7 M1 non-findings (baseline 20d2f3a9e5, worktree wt-a4)

All commands run from the WT root with `PYTHONPATH=tests/hastub`; harnesses are in `OUT/harnesses/` (copy them to `WT/harnesses/`).

## Readings close to the ratchet (all 128 module cells)

`python3 harnesses/m1_readings.py OUT/readings.tsv`: per-module readings off structure.py's own functions
(module_trees, span_loc, all_functions, cyclomatic_complexity, class_excess([tree], helpers), module_excess([tree]),
const_names_read, in_function_copies, duplicate_clones). They close 11 of 11 against measure():
module_excess_loc 21494, class_excess_loc 16409, max_class_loc 7439, methods_over_150 13, methods_over_200 6,
max_method_loc 361, functions_cc_over_15 25, functions_cc_over_25 6, max_cc 44, const_modules_over_50 4,
in_function_copies 10. The 3 duplication_copies are attributed to inputs.py, optimizer.py and tariff.py, 1 each.
Nothing is mis-summed: no per-module reading is lost or double-counted against the ratchet totals.
Contributors: module_excess comes from coordinator 9104, optimizer 4896, thermal_model 2790, config_flow 2066,
sensor 1093, sysid 850, pump_arbiter 414, dhw_planner 211 and const 70. class_excess comes from the coordinator
7807 (its class span 7439 plus 668 helper lines, less 300), optimizer 2872, thermal_model 2031 (ThermalModel 1678,
ThermalParameters 953), dhw_planner 1523, config_flow 720, sysid 713, legionella 355, defrost 153, dhw_learning 115,
accuracy 75, tariff 17, external_heat 11, draw_range 9 and entry_config 8. const_modules_over_50 is config_flow 491,
entry_config 192, thermal_model 144 and coordinator 98; services.py sits at exactly 50, the limit.

## Counters that held

- **cyclomatic_complexity spelling consistency** (`harnesses/m1_cc_span_probe.py`): 9 of 10 paired spellings read
  equal: if/elif vs match, loop+if vs comprehension-if, and-chain vs nested ifs, inline vs nested def, ternary vs
  lambda ternary, if vs match guard, try handlers vs if/elif, or vs ternary, assert vs if-raise. The one DIFF,
  `case 1 | 2` 2 vs `x == 1 or x == 2` 3, equals the `x in (1, 2)` spelling (2). That is McCabe's own
  convention, not a dodge.
- **Nested defs counted in the parent and again on their own**: plan_slots.plan_slots reads cc 23, of which its own
  body is 7, and its nested `close` reads 17, so one body is counted twice in functions_cc_over_15 (1 of 25).
  The module docstring documents this: "counted over the whole function span including nested defs". It is a
  stated disposition, not a hole, and it errs toward pricing.
- **span_loc**: decorator lines are excluded and docstrings included (a 3-line decorator plus 3-line docstring
  function reads 5). No function at 141-150 lines has a multi-line decorator, so no reading near the 150 threshold
  depends on this. A long body moved into a nested def stays in the parent's span. No realistic respelling of a
  long function dodges methods_over_150/200 or max_method_loc short of splitting it, which is the intended remedy.
- **module_excess_loc**: the span runs to the last statement's end line. Moving code to a new module under 2000
  lines is the documented remedy ("a module under the limit costs nothing"), so it is not a hole.
- **Clone interleaving** (junk statements between copied ones) dodges structure.py's adjacent window, but the docstring
  in tools/audit/archscore/vector.py states that C3's gapped window is applied to the score's copy and never to
  the ratchet, and the arch score reads it. That is a documented disposition. Only the annotation respelling
  (finding 5) escapes both.
- **coordinator_writers on `setattr(self, "a", v)`**: counted (+1/+1, `m1_reflective_writes_hole.py`).
- **coordinator_writers on object.__setattr__, `self.__dict__[k] =` and `vars(self)[k] =`**: structure.py reads +0
  (part of finding 2), but archscore reflective_writes rises +2 on each and the gate FAILs, so these three are gated.
- **seam_cut_total on getattr literal and `__dict__.get`**: folded (+4 each, same as the plain read).
- **const_names_read on `from . import const as _c` then `_c.X`**: counted (51, +1).

## "A metric it lacks": archscore metrics structure.py does not budget (`harnesses/m1_arch_only_metrics.py`)

Every metric below is in vector.SCORE_METRICS or GATE_ONLY, and gate.py's decide() FAILs any rise between merge base
and head unless the body explains it under `## Architecture score` (at least 30 characters besides the name; the
fix reviewer judges the reason). arch-score.yml runs the base's gate and structure.py on every pull request. Each plant
raised its metric and the gate, with an empty body, FAILed:

| metric | baseline -> plant | gate (empty body) |
|---|---|---|
| params_over_10 | 8 -> 9 | FAIL, dS -0.1520 |
| private_cross_module | 7 -> 8 | FAIL, dS -0.1699 |
| layer_violations | 2 -> 5 | FAIL, dS -1.0000 |
| shared_inplace_writes | 1 -> 2 | FAIL, dS -3.1839 |
| reflective_writes | 10 -> 11 | FAIL, dS +0.0000 (tripwire) |
| computed_attr_access | 27 -> 28 | FAIL, dS +0.0000 (tripwire) |

structure.py measure() on the tree with all six plants combined: **PASSED, moved={}** (no row moved; `run_archonly.txt`). No structure.py row reads any of these six
properties, so their only gate is arch-score, and it holds. These are **gated: non-findings**. The same holds by
construction for every other vector metric (card_*, literal_clone_copies, shape_copies, coord_footprint, public_unused,
untyped_payload_keys, hub_solve_writes, family_*, unread_private_globals, unused_boundary_imports), because decide()
is generic over SCORE_METRICS and GATE_ONLY. Not a finding, but recorded: an arch-score rise passes on a body line,
where a structure_budgets.json raise needs the owner's approving review (budget-raise-gate). That asymmetry is a
governance question for D11, not a hole in the M1 counters.

A run that names no pull request (a push, a dispatch) is not scored, by design (arch-score.yml step 1).

## Lead (not a finding, outside M1's counters; owner: the D7 M7 cell test of metrics/shared_inplace_writes.py)

A first shared_inplace_writes plant put `self.coordinator.hass.data.setdefault("_probe", 0)` in
climate.py HeatPumpOptimizerClimate.async_turn_on, a CoordinatorEntity method, and the metric read 1 -> 1
(`run_archonly_climate_attempt.txt`). The same write in boost.held_for(coord), a function handed the coordinator,
reads 1 -> 2. The question for M7 is whether the path engine (`metrics/common.py`) reaches an entity's
`self.coordinator`. It was not pursued here.
