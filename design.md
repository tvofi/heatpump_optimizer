# R11-OUTSIDE-HYBRID-SOURCE: a priced second heat source (architect note, round 1)

Designer seat. Base 9ad238f10823b13f1b240be891499732e53b0713 (origin/main); no predecessor handoff head exists yet. The brief's facts were stated at e6820822c2, an ancestor of the base; `git log e6820822c2..9ad238f108` on `optimizer.py`, `thermal_model.py`, `wood_fuel.py` and `external_heat.py` is empty. Request: issue 4001 by Markus8510 and its attached document, read as data. No finder harness: outside request. Credit Markus8510 and issue 4001 in every commit message and body.

Assumption on R11-OUTSIDE-COP-SOURCE (designed in parallel, lands first): `ThermalModel.compute_cop` keeps its signature and stays the one COP law the kernel, its batch twin and the hot-water side read; a user map changes its value only. This design reads COP nowhere else. If that group adds a second entry point, this note is revalidated.

## 1. Facts at the base

- `ForecastSeries.external_heat_kw` is "free thermal input": it joins the pump's heat in the kernel and no objective term prices it.
- `ExternalHeatDetector` reads a tank that warms while the pump idles as a lit fire; `forecast_free_heat` then feeds that series and the learners freeze on `REASON_EXTERNAL_HEAT`. A boiler that holds a tank all winter would latch it for the season.
- `cheaper_steps` compares firewood with the plan's pump heat for the card. No solver reads it.
- `_compute_baseline_power` is a pump-only thermostat with no wood (owner ruling, 2026-11-04), and `saving_includes_wood` is the one definition every saving surface reads.
- Behind a valve the emitters draw `min(tank, curve)`: `_valve_two_zone_delivery`, its inlined batch twin in `simulate_trajectory_batch`, and `_single_valve_rates`. A tank below the curve under-delivers and the room sags; that sag is what makes today's plan run the pump.

## 2. Decisions

**D1, where the cost enters.** The second source is a plant flux, not a price transform. Behind a valve, with the source available at a step, the emitters receive the full curve delivery; the store supplies what it supplies today (the draw at `min(tank, curve)`, energy-bounded); the difference, clipped to the optional capacity, is the backstop flux of that step. The objective adds cost per kWh times backstop kW times the step, beside the electricity term, scaled by `price_weight` like every currency term. The pump then runs exactly where its heat, storage and COP penalty included, undercuts the source, because every kWh the store delivers removes a kWh of backstop.

**D2, the shared stratified tank is this law.** Pump low, boiler high, one mixing valve is a series lift: return water is raised to the pump section's temperature and the boiler section raises it to the curve. That is the single-tank valve law plus the backstop above; the configured buffer volume is the pump-heated section. The two-tank model (`TOPOLOGY_TWO_TANK_4WAY`, `wood_share`) is a parallel blend that prefers the hot side whenever it reaches the curve; with a boiler holding that side the law gives the pump nothing. It is not built on in round 11 (part 6).

**D3, what the reference pays.** Unchanged: the pump-only thermostat, electricity for all heat, no second source, on every house. The backstop series is not handed to `_compute_baseline_power`. Reason in the code: `_thermostat_demand` and `valve_charge_demand` are one law every saving figure settles against, and a second reference law (boiler-only) is undefined at steps where the source is unavailable. "What the source alone would have cost" is published as a diagnostic, never as the reference.

**D4, the saving.** Not decided here; see the owner question. Built so either answer is one predicate: fuel cost is its own field on `OptimizationResult` and the payload and is never folded into `predicted_cost`, which `accuracy.py` pairs with the metered electricity cost.

**D5, space heating and hot water.** Two responsibility flags. Round 11 prices space heating only. Source provides hot water and is available: the pump's hot-water channel is not planned (the planner's forced-off door, `_dhw_build`'s blocked argument, with its own reason code, not `dhw_blocked`, whose warnings and legionella handling mean an observed pump mode). Source does not provide it, or is unavailable: today's planner, untouched. Pricing pump hot water against the source needs the backstop inside the store walk `dhw_planner.py` owns: a second owner, so its own part (part 5), after R11-OUTSIDE-DHW-SHORT-CHARGE.

**D6, availability.** An optional entity; absent means always available; unknown, unavailable or stale means not available. The reading is held across the horizon. Not available at every step: both new series are None and the solve is today's, byte for byte. Cost: an entity when fresh (`INPUT_MAX_AGE_MINUTES`), else the entered number; neither usable: mode off for that solve, with the reason published.

**D7, the detector.** With the mode on, `_external_heat_config` builds the detector disabled, so `_external_heat_forecast` returns None and nothing blocks. The options flow refuses the mode together with the wood furnace group: one tank cannot be both free and priced in this model. Learners freeze while the source delivers (the executed step's modelled backstop above zero), as one more fact for `learning_freeze.py` under `REASON_EXTERNAL_HEAT`.

**D8, diagnostics.** One payload block, built by a new module free of Home Assistant imports (as `wood_fuel.py` is): per step the pump's heat cost (price over the plan's own COP at the planned tank temperature, part-load derated as the wood view does), the source's cost, which is cheaper, planned backstop kWh, fuel cost, and the source-alone cost. `cheaper_steps` is reused for the comparison, not copied. `describe_setup` gains the source as a slot.

## 3. Shape

Interfaces (new names in prose; none exists yet):
- `WeatherSeries` and `ForecastSeries`/`_Horizon`: one optional per-step series, the backstop capacity in kW (infinite where uncapped, zero where unavailable); `ForecastSeries` also a per-step cost per kWh. None is off.
- `simulate_trajectory`, `simulate_trajectory_with_dhw`: one trailing track, backstop kW per step, None when off; `simulate_trajectory_batch`'s dict gains the same key. Precedent: the refused-heat ledger (`_step_buffer_refused`), sub-step averaged the same way. No state is kept on the model between calls.
- `_solve_objectives`: the fuel term in `objective` and in `_cost_terms_batch`, row for row bit-identical. `_terminal_cost` and `_deferred_energy_cost` cap the refill value of a kWh at the source's cost where it is available at the horizon's end; without that the tail over-charges the tank against a refill the boiler sells cheaper.
- `OptimizationResult`: fuel cost and the backstop schedule.
- Options (off by default): enable; cost per kWh of delivered heat (`_money`, the figure currency) and an optional cost entity; availability entity; capacity; the two flags.

Flow, per cycle: coordinator reads cost and availability → the new module resolves them to the two series → `SolveInputs` → `_solve_objectives` simulates (kernel returns the backstop track) and prices it → result → payload block → sensor attributes and card.

Invariants: (i) off, or unavailable for the horizon, is today's arithmetic operand for operand, so no golden moves; (ii) zero capacity equals off bit for bit; (iii) per step, emitter heat equals store draw plus backstop; (iv) a tank at or above the curve asks no backstop; (v) scalar and batch agree bit for bit; (vi) the reference never sees the source.

## 4. OWNER QUESTION (asked before any saving code; against the ruling of 2026-11-04)

> In hybrid mode the plan minimises electricity plus the second source's fuel (its cost per kWh times the heat it is planned to deliver). In this mode only, should the reported saving subtract that fuel cost, that is, saving = the reference's electricity − (the plan's electricity + the second source's fuel)? Or should it stay as the 2026-11-04 ruling has it for firewood, counting the second source's heat and not its cost?
> (a) Subtract it: the saving is the same money the plan minimises, and a plan that leaves everything to the boiler shows none. Firewood outside this mode stays as ruled.
> (b) Keep the ruling: one saving rule on every house. In this mode the saving then grows with every kWh the boiler supplies, the opposite direction to the cost being minimised, and the card states that fuel is not counted.

Until answered, parts 1 to 3 ship (b)'s arithmetic, which is the standing ruling, with the fuel cost published beside it.

## 5. Parts

| part | owner | content | round 11 |
|---|---|---|---|
| 1 | `thermal_model.py` | the backstop law and track at the three valve sites; no caller | yes |
| 2 | `optimizer.py` | series on the inputs, fuel term and twin, refill cap, result fields | yes |
| 3 | new module; `coordinator.py`, `config_flow.py` call it | options, entity reads, detector off, freeze fact, hot-water flag, payload block, sensor, `describe_setup`, `docs/configuration.md`, `strings.json`, `translations/en.json` | yes |
| 4 | `wood_fuel.py` (the saving predicate); `optimizer.py`'s result assembly and `ledger.py`'s settlement read it | the saving per the owner's answer, planned and metered | yes, on the answer |
| 5 | `dhw_planner.py` | pump hot water priced against the source on the shared tank | proposed after; contributor's layout first |
| 6 | `thermal_model.py` | a priced source on the two-tank parallel valve | proposed after; on request |
| 7 | `thermal_model.py` | no-valve layouts and sources that may not run with the pump | proposed after; on request |

Parts 5 to 7 past closure is a recommendation; the deferral is the owner's or the contributor's to state. Each part has one owner; part 3's coordinator method is registered in `tests/seam_map.json`.

## 6. Alternatives that lost

- **Cap the price at source cost times COP and re-attribute capped pump steps to the source.** No kernel change, but the virtual source inherits every pump constraint: pins, `off_steps`, `power_caps_extra`, level projection, start and switch costs, the capacity tariff and the PV split in `_energy_cost_fn` would each need an exception, and the cap needs a COP that behind a valve depends on the planned tank.
- **A second decision vector for source heat.** Doubles the variable count on the Raspberry-Pi target, and the candidate stage, pins and level projection are built on one power vector; it also plans a boiler the integration does not control.
- **Feed the source through `external_heat_kw` with a cost.** That series is exogenous, so the pump could not displace it.
- **Reuse `wood_share`.** See D2.

## 7. Sibling sites

- The valve law: `git grep -n -e "_valve_flow_set(" -e "_tank_bounded_draw(" -e "emitter_delivery(" -- custom_components/heatpump_optimizer/thermal_model.py`. Covered: `_single_valve_rates`, `_valve_two_zone_delivery`, the inlined two-zone batch branch. Out of scope, stated: the reference's circuits under `valve_charge_demand` (D3) and the flow-set reader.
- Pricing: `git grep -n -e "energy_cost_of(" -e "_refill_price(" -- custom_components`. Covered: `objective`, `_cost_terms_batch`, both refill sites. Out: the paid-cost closure (electricity only, D4) and `dhw_planner.py` (part 5).
- Track unpacking: `git grep -n -e "simulate_trajectory(" -e "simulate_trajectory_with_dhw(" -e "simulate_trajectory_batch(" -- custom_components tests dev/audit/harnesses`; every site is edited in part 1.
- Detector consumers: `git grep -n -e "blocking(" -e "\.suppressing" -e "forecast_free_heat(" -- custom_components`.

## 8. Evidence, by part

One new harness in `dev/audit/harnesses/`, named for the group, synthetic installs only (a 750 L valved tank; no figure of the contributor's is asserted). Part 1 commits it; each part adds its arm and re-runs the earlier arms at its merge base.

- **Part 1, arm law.** Failing test first in `tests/features.py`: a tank below the curve with the source available delivers the curve's heat and books the difference. Nulls: series None gives tracks byte-identical to the base on every install the harness builds; zero capacity equals None; a tank above the curve books zero. Perturbation: a 1 kW capacity clips the track at 1 kW. Mutation targets: the curve-delivery expression, the capacity clip, the sub-step average, each in scalar and batch.
- **Part 2, arm plan.** Failing test: at a step whose price over COP exceeds the source's cost the plan's pump is off, and on where it undercuts. Claim to measure: plan total (electricity plus fuel) is at most that of two challengers, pump never and the request's own rule (pump on exactly where price over COP is under the cost, no storage). Nulls: None reproduces every fixture under `tests/golden/` byte for byte; cost zero gives zero pump kWh; a flat price whose heat cost is under the source's at every step gives zero backstop kWh above the solver's tolerance. Perturbation: doubling the cost never lowers pump kWh. Mutation targets: the fuel term in each twin (deleting one must fail the bit-identity test), the refill cap.
- **Part 3, arm wiring.** Failing test: mode on, a tank warming with the pump idle leaves the detector inactive and the forecast None. Null: mode off, the same trace activates as at the base. Stale or unknown availability gives today's plan sha. `tests/config_flow_steps.py` for the refusal with the wood group.
- **Part 4, arm saving.** Null: the reference's kW with the mode on equals mode off bit for bit. Under (a), a pump-never plan's saving is not above zero.
- **Goldens.** None moves with the mode off; `tests/golden/claimed_drift.txt` stays byte-identical in every part. A fixture with the mode on is new, added by `tests/README.md`'s rule.

## 9. Hot files, serial position, carries

Part 1 → 2 → 3 → 4, serial. `thermal_model.py`: after R11-OUTSIDE-COP-SOURCE (same file, the COP law's twin) and beside R11-SEAM-actuation-writes. `optimizer.py`: after R11-DHW-CANDIDATE-STAGE. `coordinator.py`, `config_flow.py`: after R11-OUTSIDE-COP-SOURCE (itself after R11-SEAM-learners) and R11-OWNER-COOLING-AUTORETURN. Other languages follow R11-OWNER-LANGUAGES; this group writes `translations/en.json` only. The group owes and receives no carry at this base. Structure ratchet: each part grows a module that `module_excess_loc` and `class_excess_loc` already count; pay by a move inside the part, or ask for the raise before the branch is pushed. Each new file is classified in a closure or on `tests/closure.py`'s INERT list.

Questions for the contributor (the orchestrator posts them; none blocks parts 1 to 4): how hot water is drawn from the 750 L tank (coil, tank-in-tank, separate cylinder) and whether the pump has its own hot-water mode; which tank sensors exist and at what heights; whether the mixing valve is commanded from Home Assistant; whether a boiler-running signal exists.

## Notes for the fixer

- A commanded valve schedule (`valve_targets`) lowers the curve the backstop lifts to; measure the hold-candidate pass with the mode on before trusting its plans, and print backstop kWh with and without it. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n1)
- The legionella scheduler must not ask a pump cycle while the source owns hot water; `check_mode_block` is the nearest precedent, not the mechanism. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n2)
- The combi store's `buffer_exo_kw` draws on the same tank the backstop lifts; part 2 asserts the mode on a combi fixture changes no hot-water figure, or says what moved. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n3)
- The two-zone scalar branch mirrors arithmetic order to stay bit-identical at zero wood share; add the backstop after the existing bound, never inside it. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n4)
- Re-measure every claim at the part's own merge base; the solver is a multi-start local method, so the challenger margins are measured, never assumed. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n5)

Seat tokens: the harness reports none for this seat.
