# D7 M7 (coupling family) -- non-findings, slice a5

Baseline 20d2f3a9e5. Enumerator: `PYTHONPATH=tests/hastub python3 harnesses/m7_coupling_enum.py` (lists every instance of the six
metrics with file:line; its totals match the baseline vector: private_cross_module 7, layer_violations 2, params_over_10 8,
shared_inplace_writes 1, reflective_writes 10, computed_attr_access 27). Layer paths: `harnesses/m7_layer_paths.py`.
Reverted tree: `score.py --diff HEAD` -> `dS +0.0000 NULL` (run after the last revert).

Instances turned into findings (see findings.jsonl): `comfort_band._pair_violations` (params_over_10),
`coordinator -> price_model._raw_value` (private_cross_module), `coordinator.py:6523 _background_tasks.clear` (shared_inplace_writes).

## private_cross_module -- the other 6 hold
| instance | why no sound move |
|---|---|
| dhw_planner -> manual_plan._pin_is_free, optimizer -> manual_plan._pin_is_free | `manual_plan.py:51`, the NaN-pin predicate beside `PIN_FREE`. manual_plan is its owner and both planners consume it (14 call sites). The only move that removes the crossing is the rename to a public name, which ABOUT.md records as this metric's cheapest move and "not a decoupling" (`a3_private_cross_module_fix`); inlining `pin != pin` at 14 sites would remove the named contract. The rename would also stale 14 text-pinned rows under `tests/mutation_ledger/killed_by/` (grep `_pin_is_free`). |
| dhw_planner/optimizer -> thermal_model._step_humidity, _mean_humidity (4) | `thermal_model.py:2899,2904`, the per-step and horizon-mean humidity reads the model's step law takes (#1520). thermal_model owns the humidity convention; no better owner exists. Same disposition: a rename only, plus 2 ledger rows and `tests/features.py:71365,71398` imports to follow. |

## layer_violations -- both examined, neither prototyped as a finding
| instance | reading |
|---|---|
| setpoint_check (0 -> 2) via `issues` | `setpoint_check.py:17` imports `issues.set_issue/clear_issue`; its whole job is Home Assistant glue (it takes `hass`, reads entity states through `inputs`, raises repair issues; `coordinator.py:6683` calls it per cycle). Its layer reads 0 only because it imports no `homeassistant` name itself. No architectural move lowers the pair: injecting an issue sink would be plumbing for a module that is glue by function, and an unread `import homeassistant` is the attempt-23 game C19 refuses. Justified. |
| snapshots (0 -> 2) via `store` | `snapshots.py:41` imports only `store.admitted` (`store.py:892`), which lives in store.py's pure half (lines ~92-922: `Domain`, `DOMAINS`, `stored_fields`, `admitted`, `off_domain`, `_sanitize`); the HA half (`QuarantiningStore`, `LedgerStore`, from line 925) is what imports Home Assistant. A sound move exists -- split the domain declarations into a pure module -- but it was NOT prototyped: see coverage.md. |

## params_over_10 -- the other 7 hold
Each has a recorded disposition in `tests/arch_score_head.py` `PARAMS_OVER_10_LEFT` (lines 69-97), re-read against the code:
`coordinator._replay_step` (process-pool worker, positional pinned args; coordinator.py:1018), `optimizer.HeatPumpOptimizer._build_result`
(keyword-only, each optional one OptimizationResult field; optimizer.py:4193), `thermal_model.ThermalModel._simulate_step_single` /
`_simulate_step_two_zone` / `simulate_step` (per-step hot path on scalars; thermal_model.py:3657,3752,3930), `topology.rank_sensor_gaps`
(keyword-only independent knobs with published defaults; topology.py:1522), `valve_store.single_valve_rates` (step law with positional
callers; valve_store.py:109). No parameter object here removes a copy or a concept; each would be the "split that decomposes nothing" the
guard's comment names. Held.

## reflective_writes (10) and computed_attr_access (27) -- tripwires, no dS>0 move exists
Both are GATE_ONLY with weight 0 (`vector.py:82`), so removing an instance scores dS 0 by construction; the brief's M7 bar (dS > 0) cannot be
met by these alone. Measured on the one instance group with the cleanest rewrite, `coordinator.py:3718-3722` (`_release_registrations`'s
`getattr/setattr` loop over three `_unsub_*` names) spelled as literal reads and one plain assignment
(`harnesses/m7_tripwire_release_registrations.patch`): `dS -0.0023 WORSENS (inadmissible: coord_footprint 2518->2522)`, reflective_writes
10 -> 9, computed_attr_access 27 -> 25 (gate only). The role engine now sees the three writes it could not see before, which is what the
tripwire exists to force, so the plain spelling costs footprint rather than earning anything. Per instance:
- coordinator.py:2889,2895,2897 (`_hub` facade's `__dict__` and `getattr(ctx, n)`): the publish-a-new-context mechanism itself; moving it into a
  descriptor's `__get__/__set__` would hide it inside a dunder body, which `_outside_dunders` skips -- a respelling, a game. Justified.
- coordinator.py:3719,3720: measured above (inadmissible).
- coordinator.py:2768 (`CoordinatorDiagnostics.of` over `LEARNERS`): a name table over duck-typed learners; explicit reads raise footprint the same way.
- coordinator.py:2606, pump_arbiter.py:538, accuracy.py:354,355: a field-selector parameter (callers and tests pass names, e.g.
  tests/features.py:85549); a lambda accessor is the same architecture respelled.
- away.py:378,430, thermal_model.py:266,271,283,288, topology.py:1742, pump_arbiter.py:1785, dhw_learning.py:534,536, whatif.py:117,123:
  loops over a declared field tuple (`_OPT_FIELDS`, `_DHW_FIELDS`, `_ADVISOR_SPREAD_FIELDS`, `_SLOTS`, `OVERRIDE_*`, the mass/positive-field
  tuples); the tuple is the one declaration and an unrolled spelling would repeat the loop body per field.
- thermal_model.py:1027,1040,1582,1584 (`getattr(const, f"CONF_{key}")`, `hasattr(const, attr)`): name-built constant lookups. A direct table
  of imported names would make the constants statically visible, but scores dS 0 (tripwire only); noted for D7 judgement, not an M7 finding.
- frontend.py:59 (`getattr(hass.http, "register_static_path")(...)`): the pre-2024.7 static-path fallback. hacs.json declares the floor
  `homeassistant: 2025.6.0`, where `async_register_static_paths` always exists, so the branch is unreachable on a supported install; but the
  suite's hastub has no `homeassistant.components.http`, so every other test reaches this branch (tests/frontend.py:385-391,
  tests/harness.py:387), and tests/frontend.py:433-454 holds two checks on it. Removing it is a D10/D12 question with a test rewrite, weight 0 here.
