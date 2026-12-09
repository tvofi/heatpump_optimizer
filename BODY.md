R11-OUTSIDE-HYBRID-SOURCE-P2, parts 2 and E (request: issue #4001 by Markus8510; approved design 558aa60aa6, verdict aa10e1627d). Part 3 is not built (orchestrator split, see `## Forward-carry`).

**Part 2, `optimizer.py`.** `ForecastSeries` and `_Horizon` carry the priced source (`valve_store.SecondSource`) and its fuel cost per kWh of heat; `valve_store.priced_source` gives a step with no finite, non-negative cost no capacity, and a source with no capacity left is `None`. `WeatherSeries.from_horizon` carries the source to every simulation of the plan. The fuel (`valve_store.fuel_cost`, `math.fsum` over the elementwise products) joins the energy summand in `objective` and, per row through the same function, in `_cost_terms_batch`, so both descent arms are scored with it and nothing is added after `_lowest_arm`. `_terminal_cost` caps the refill at the source's price where it is on at the last step (`_source_capped`, `valve_store.end_price`). `_replay_end_state` now takes the plan's `WeatherSeries` (free heat and source included) instead of six per-field arrays. `OptimizationResult` gains `source_kw_schedule` and `source_fuel_cost` (never in `predicted_cost`), `None` without a source, on both solve paths. Nothing in production passes a source yet: the coordinator's entity reads are part 3.

**Part E, `inputs.py` and `external_heat.py`: a departure from design section 3a, taken by the orchestrator's route (b).** Section 3a passed the state's unit to `external_heat.reading_of(value, unit)` from a one-line call site. On main `InputReader.read` already converts the value (temperature to degC, energy to kWh) and range-gates the external-heat key at `FLUE_RANGE_C` whatever the unit, so a 12000 W boiler power reading read `implausible` and never reached the call site, and a raw unit passed after `read` would convert twice. So: `InputReading` carries the state's `unit_of_measurement`; the external-heat slot's window applies to temperature and unitless readings only (`const.INPUT_RANGE_TEMPERATURE_ONLY`, read by `inputs.plausible_c`); the value is converted once, in `read`. `external_heat.reading_of` reads a temperature as the flue test (above 30 degC), a power unit through `inputs.normalize_power_kw` as on above `EXTERNAL_HEAT_POWER_ON_KW` = 0.1 kW, a unitless 1 as on and any other unitless number as the flue test (design note dr2-nounit), and an energy or other unit as nothing. `coordinator._external_heat_override` changes one line. `docs/configuration.md` states the three readings.

Alternatives not taken: route (a), reading the raw state and unit in the coordinator, re-implements the stale gate and its warning there and grows `coordinator.py`; widening the range gate to every key would stop gating a misconfigured temperature slot that reports a power unit.

## Head

c1935eec1148f9db3a14dd487437b6549c098a8e, measured 2026-12-09 12:39 UTC against origin/main f2a3169d89 (merged in, no conflict; its production delta is `store.py` and `arbiter_record.py`). Production code last changed at 637fdf5df0 (two comment sentences split); test-only commits after it: the guard pin's probe unit, the four stale ledger pins, the `power_state_kw` disposition, the part-E checks moved to `tests/features_inputs.py`, the part-2 section, and `tests/backtest.py` on the replay's new signature.

## Mutation proof

Killing checks: part E, `tests/features_inputs.py`'s section "R11-OUTSIDE-HYBRID-SOURCE-P2 part E" (moved there from `tests/features.py`, which is frozen; `features_freeze.py --check` holds); part 2, `tests/features_plan.py`'s section "R11-OUTSIDE-HYBRID-SOURCE-P2 part 2" (the four optimizer proofs ran the whole script).

- PROOF custom_components/heatpump_optimizer/coordinator.py:5124 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/inputs.py:1233 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/optimizer.py:3783 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/optimizer.py:5559 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/optimizer.py:5781 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/optimizer.py:6030 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- Diff mutants (`mutant_run.py --diff <merge base>...HEAD --path custom_components`, `tests/features_inputs.py` and the part-2 section of `tests/features_plan.py` as the command): at c1935eec11 every drawn mutant is killed, no survivor; at 5f921c5e8b, with the part-E checks still in `tests/features.py`, likewise. At 481df6f3aa every mutant was killed except two, each removed rather than triaged: `external_heat.py` RETURN_DEL of the trailing `return None` (equivalent; the power branch now runs through `normalize_power_kw`, which returns `None` for an energy or unknown unit), and `optimizer.py` STMT_DEL of a typing `assert` in `_replay_end_state` (equivalent; replaced by `weather_or_calm`, whose deletion is a `NameError`). The first run's survivors were answered by boundary pins (30 degC, 100 W, padded units, the windowless key, the `unit` field default), the hot-water path's schedule pin, and by deleting the baseline's source-clearing line, which no reference path read.
- Fail first (measured while the checks sat in `tests/features.py`, same assertions): with the production diff reverted, the four part-E checks that read a power unit, a 0/1 or an energy unit fail and the two null-control checks pass; the part-2 block cannot construct `ForecastSeries(second_source=...)` at the base.

## Null control

- Scoped scripts run locally at 1aef21d719 or later, each passing: typing_ruler, doc_claims (after splitting two comment sentences over 40 words), harness_headers, edge, finite_boundary, features_actuation, features_surface, features_inputs, features_model, features_plan, debug_collect, validate, block_duty, cycle_lane, plan_view, manual_plan, wood_advisor, solar_alignment, open_meteo, deployment_shape, config_flow_steps, boost_drift_replay, boost_duration, optimality, backtest (after moving its two `_replay_end_state` calls to the `WeatherSeries` signature), arch_score_head, guard_pins. Left to CI: features.py, stress.py, golden.py strict, card.mjs, card_drift.mjs, env_drift.py, frontend.py.
- `tests/entities.py`: the P2 owner rule `power_state_kw` named `external_heat.py::reading_of` (a `normalize_power_kw` call outside `inputs.py`'s two owners); dispositioned in the registry, since the slot may hold a temperature and so cannot be read through `read_power_kw`, which refuses a non-power unit. The `features.py` freeze refusal is answered by the move above.
- Guard pins: `tests/guard_pins.py` 03186ecd's fake probe had no `unit` field, which a real `InputReading` now always carries; it states a unitless reading and all 506 checks pass. The four `tests/mutation_ledger/killed_by` pins on the rewritten lines named sites the inventory no longer generates, and are removed.
- Goldens: `GOLDEN_MODE=drift GOLDEN_REF=14c9247afe tests/golden.py` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`: no install sets a source, so every fixture is unchanged.
- Solver work, mode off: `r11_solve_cost_sweep.py cmp` of the base sweep against the head sweep prints `differing=0` over 54 scenarios, `evals_a=42156`, `evals_b=42156`.
- Part 2: no source, and a source with no cost, give the mode-off plan and objective bit for bit; a zero-capacity source is the mode-off solve on each of the 24 D12 rows below.
- Part E: a unitless and a degC flue probe read exactly as at the base (30 off, 30.5 and 45 on, 12 off, 1500 implausible, -127 implausible); an absent or unavailable slot is `None` as before.

## D12 combination matrix

Part 2 (`tests/features_plan.py`, "part 2 D12 matrix"): layout one zone and two zones × valve `manual` and `smart_write` × tank 100, 750 and 3000 L × PV surplus absent and present, 24 rows. Per row a zero-capacity source is the mode-off solve bit for bit, and free fuel never plans more pump kWh than mode off. Hot-water path: a DHW-enabled install publishes the source schedule and fuel. Emitter spread: 5 K one zone, 15 K two zones.

Part E (`tests/features_inputs.py`, "part E"): external heat as a temperature (degC, degF converted once, padded unit), as power (W, kW: 12 kW and 12000 W on, 31 W and 0.031 kW off, 100 W off, 101 W on), as energy (kWh: nothing), unitless (0 off, 1 on, 12 off, 30 off, 30.5, 45 and 900 on, 1500 implausible), and absent or unavailable (`None`). Null: an install without external heat never reads the slot; the goldens above are unchanged.

## Figures

- Harness priced arm, `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_outside_hybrid_source.py`: on one and two zones, at fuel 0, 0.1, 0.3, 1 and 3, every row prints `plan<=never True plan<=rule True`; fuel 0 plans 0.00 pump kWh, fuel 1 and 3 plan 0.00 source kWh; the `off` row is the mode-off solve.
- Architecture score, `python3 tools/audit/archscore/score.py --diff 14c9247afe`: dS +0.0006 IMPROVES.

## Architecture score

Architecture score: dS +0.0006 IMPROVES

## Raise justification

`tests/structure.py` breached `class_excess_loc`, `module_excess_loc`, `methods_over_150` and `functions_cc_over_15`.

Payments tried: the source pricing moved to `valve_store.py`; `fuel_report` out of `_build_result`; `_replay_end_state` onto `WeatherSeries`; the power constant to `external_heat.py`; the vacuous baseline clear removed. In order:
1. The source's pricing (`priced_source`, `fuel_cost`, `fuel_report`, `end_price`) moved beside `SecondSource` in `valve_store.py`, its owner: `methods_over_150` back to its cap (`_solve_objectives` 157 to under 150 lines).
2. `fuel_report` took the two conditional result fields out of `_build_result`: `functions_cc_over_15` back to its cap.
3. `_replay_end_state` takes the plan's `WeatherSeries` instead of outdoor, wind, rain, sun, free heat, humidity and source arrays: `params_over_10` (archscore's gate) back to 6 from 7.
4. `EXTERNAL_HEAT_POWER_ON_KW` moved from `const.py` to its one reader, `external_heat.py`.
5. The baseline's source-clearing line deleted: no reference path reads the source (pinned by the reference-equality check).
Not taken: moving `_source_capped` or the result fields out of `HeatPumpOptimizer`'s module would put terminal-cost and result logic outside their owner, a step-17 shape. The remainder against main's budget file, `class_excess_loc` 16930 to 16945 and `module_excess_loc` 21481 to 21532 (`git diff origin/main HEAD -- tests/structure_budgets.json`), is the feature's own lines in `optimizer.py`; the merged tree's one-line gains on both rows and the const.py comment split's one line are recorded in the same branch. Raised with `--record --allow-regression`, reason in commit message, under mandate 6893738184 (scope all).

Architecture score: dS +0.0006 IMPROVES

## Unpinned sites

Each site is killed in `mutant_run.py --diff` at c1935eec11 (no survivor) and left to `mutation-autofix` to pin.

- `custom_components/heatpump_optimizer/coordinator.py:5124 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/external_heat.py:51 CONST`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/external_heat.py:55 CONST`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/external_heat.py:69 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/external_heat.py:71 CMP_BOUND`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/external_heat.py:72 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/external_heat.py:73 CMP_BOUND`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/external_heat.py:76 CMP_BOUND`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/external_heat.py:76 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/inputs.py:1233 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/inputs.py:293 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/inputs.py:298 CMP_BOUND*2`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/inputs.py:298 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/features_inputs.py
- `custom_components/heatpump_optimizer/optimizer.py:3488 CLAMP_DROP`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/optimizer.py:3488 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/optimizer.py:3778 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/optimizer.py:3927 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/optimizer.py:5576 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:348 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:352 CMP_BOUND`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:353 CLAMP_DROP`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:355 CMP_BOUND`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:355 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:357 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:365 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:373 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:375 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:381 CMP_BOUND`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:381 GUARD_OFF`: pinned by `mutation-autofix`; killed by tests/features_plan.py
- `custom_components/heatpump_optimizer/valve_store.py:383 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/features_plan.py

## Red checks

- tests / mutation: predicted red on the 30 added sites under `## Unpinned sites`, each killed locally and not yet pinned in `tests/mutation_ledger/`; `mutation-autofix` pins killed sites on the pull request (`ci-autofix.md`). No cheaper detector: prepr's step 6d predicted it before the push.

- budget-raise-gate / budget-raise-gate: predicted red, by design, on the `class_excess_loc` and `module_excess_loc` raise in `tests/structure_budgets.json` until the raise is approved at the head (mandate 6893738184, scope all; `## Raise justification` above). No cheaper detector: `tests/structure.py` refused the rows locally before the first push and the raise is deliberate, recorded with `--allow-regression` and its reason in the commit message.

## Forward-carry

- Part 3 (the freeze rows in `learning_freeze._ADDITIVE` and the `hybrid_manual` switch semantics) is not built, by the orchestrator's split; it is the group's roster Carry 3, which records both section-6 decisions as taken under mandate 6893738184 at 2026-12-09T11:15:25Z and still pending owner confirmation, reversible before part 3 merges. This seat's brief did not build it: it waits on the owner's ruling on design 558aa60aa6 section 6. Decision (1), pending owner confirmation: "D8 as the parent wrote it, which part 3 builds: every site section 4a marks refused idles while the source delivers, manual is on, or availability is unknown or stale ... Options the owner may rule instead, none settled by this note: (i) admit COMFORT and OCCUPANCY ...; (ii) admit the kindless pump-side calls :9764 and :9391 by giving them a kind the hybrid rows do not list." Decision (2), pending owner confirmation: "\"Turn off the boiler automation\" is read as suspending the mode, because the integration commands no boiler; boiler actuation would be a new group." Part 3 also owns the coordinator's entity reads that pass `ForecastSeries.second_source` and `source_cost`, design section 3's switches and store, design carries n6 and dr3-loop, and brief carry 0(3) and carry 2's `docs/setup.md` regeneration. Nothing of part 3 is half-built here. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2
- Part E builds roster carry 0(1) and carry 1's row 15 (override units) here; carry 1's row 12 (generic keys read as wood) and carry 0(3) stay on the roster for part 3. Carry: dismissed: built in this pull request, the rest already on the roster
- The P4 pin of the hybrid D7 refusal with the wood group (item p2-w6a) and the card's fuel display (item p2-card) stand as the design routes them. Carry: R11-OUTSIDE-HYBRID-SOURCE-P4
- Roster Carry 4 (from r11-owner-flow-meter-heat-p2, item c51596e3: the approved flow-meter note's D8 re-decision stands for the hybrid source's later parts) was appended to the group's roster after this part was dispatched. This part does not build it; it stays on the group's roster for part 3. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2
- Roster Carry 5 (from r11-outside-thermal-price, item 2c593fbb: the hybrid source's own cost per kWh of heat as a third series on the price panel once that cost exists) was appended after dispatch too. This part does not build it; it stays on the group's roster for part 3. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
