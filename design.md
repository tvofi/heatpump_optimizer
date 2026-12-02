# R11-OUTSIDE-HYBRID-SOURCE: a priced second heat source (architect note, round 3)

Designer seat. Base 9ad238f10823b13f1b240be891499732e53b0713 (origin/main); no predecessor handoff head exists. Answers design-verdict/r11-outside-hybrid-source 0bcb637dc3 (`Design review: revise 9e0b51c255 class-open`, one point) by reversing D3's construction, its option (b); section 10 maps it and the round-1 points, which that verdict reads resolved. Owner decision recorded under the mandate since round 2: the saving rule is (a), in this mode only. Request: issue 4001 by Markus8510 and its attached document, read as data. No finder harness: outside request. Credit Markus8510 and issue 4001 in every commit message and body.

Assumption on R11-OUTSIDE-COP-SOURCE (design/r11-outside-cop-source at its approved tip 37fdcb7a13, line 14 of its note): its note keeps the signatures of `ThermalModel.marginal_cop`, `compute_cop` and `compute_cop_dhw`. This design reads the first two (the kernel's COP at the tank's temperature; the terminal refill beside `marginal_cop`) and the third only in part 5; it does not read the lift dispatcher that note adds. Re-check the three signatures at that group's merged head before part 1 opens.

## 1. Facts at the base

- `ForecastSeries.external_heat_kw` is free thermal input: it joins the pump's heat in the kernel and no objective term prices it.
- `ExternalHeatDetector` reads a tank that warms while the pump idles as a lit fire; `forecast_free_heat` feeds that series and `learning_freeze.py` refuses every sample kind on `REASON_EXTERNAL_HEAT`.
- `cheaper_steps` compares firewood with the plan's pump heat for the card. No solver reads it.
- `_compute_baseline_power` is a pump-only thermostat with no wood (owner ruling, 2026-11-04); `saving_includes_wood` is the definition every saving surface reads.
- Behind a valve the emitters draw `ua * (min(tank, curve) - zone)`: `_single_valve_rates`, `_valve_two_zone_delivery`, the inlined batch branch. `_valve_ua` is a flow-to-zone conductance. No option holds a flow-to-return spread, and nothing models a return temperature.

## 2. Decisions

**D1, where the cost enters.** The source is a plant flux, priced in the objective: cost per kWh times the source's kW times the step, beside the electricity term, scaled by `price_weight`.

**D2, the law (re-cut).** Series lift on the water side, per emitter circuit, at steps where the source is available:
- Emitter heat q = ua × (flow − zone), flow = the curve (the valve's set flow), as today when the tank reaches it.
- Water-side capacity rate W = ua × the design flow-to-zone difference ÷ the design flow-to-return spread. The spread is a new option of the mode (kelvin, one value for the house); `flow_meter.py`'s flow is the pump loop's and is not used. Return temperature R = flow − q ÷ W.
- Lift-to temperature L = the larger of the curve and the temperature the source holds its section at (a new optional option; absent, L is the curve: a source that only tops the flow up).
- Store share f = (min(tank, L) − R) ÷ (L − R). The store supplies f × q, energy-bounded as today when positive. It is negative when the tank is colder than the return: the source then warms the pump's section, and the fuel is booked.
- Source heat = q − f × q, clipped to the optional capacity; where the clip binds the emitters receive less and the room sags as today.
The verdict's case (curve 35, return 30, slab 24, tank 30) gives f = 0. A tank at or above L gives f = 1 and no source heat: today's law. A hotter source section lowers the pump's share at the same tank temperature, which is the plant's behaviour when the heating flow leaves through that section. The configured buffer volume is the pump-heated section. A boiler that charges the whole tank keeps it at L, and the mode then plans no pump heat; the docs say so.

**D3, the reference, and who sees the source (reversed).** The reference is unchanged: pump-only thermostat, electricity for all heat. The source travels with the weather like `external_heat_kw` does: `_horizon_weather` builds it into the horizon's `WeatherSeries`, `_Horizon` holds it and `WeatherSeries.from_horizon` copies it, so every simulation of the plan sees the same plant by default. Exactly one site removes it: `_compute_baseline_power` clears it from the weather it is handed, on entry, which covers its three callers (both solve paths and `reference_day`). The reference's other helpers (`_thermostat_held_state`, `_held_reference`, `_start_gap_cost`) read the weather's first-step scalars through the thermostat's demand law and never run the kernel on the series; `_day_mean_weather` builds its series field by field and does not copy the source. Part 2's reference null enforces the exclusion.

**D4, the saving.** Decided by the owner: (a), section 4. It lands in three places, all in part 4: the planned saving in the result assembly, `_deferred_energy_cost`'s refill value, and `ledger.py`'s metered settlement. Parts 1 to 3 touch none of them; fuel cost is its own field and never enters `predicted_cost`, which `accuracy.py` pairs with metered electricity.

**D5, hot water.** Two responsibility flags. Round 11 prices space heating only. Source owns hot water and is available: the pump's hot-water channel is not planned, through the planner's forced-off door with its own reason code (not `dhw_blocked`, which means an observed pump mode). Otherwise today's planner. Pricing pump hot water against the source is part 5 (`dhw_planner.py` owns the store walk).

**D6, availability and cost.** Availability is an optional entity meaning "the source is enabled for the season", not "the burner is firing"; absent means always; unknown or stale means not available. Held across the horizon. Unavailable: both series None and the solve is today's arithmetic. Cost: an entity when fresh (`INPUT_MAX_AGE_MINUTES`), else the entered number; neither: mode inert for that solve, reason published.

**D7, layouts.** The mode is valid on `TOPOLOGY_SINGLE_TANK_VALVE` only, single- or two-zone. The options flow refuses it, with an error key each, on `TOPOLOGY_NO_VALVE` (no store between pump and emitters), `TOPOLOGY_VALVE_UPPER_DIRECT_SLAB` (the slab's curve is infinite in `_valve_draw_circuits`, nothing to lift to), and together with the wood furnace group, which is the only way to `TOPOLOGY_TWO_TANK_4WAY`. A stored mode whose layout later becomes one of these is inert, reason published.

**D8, detector and learners.** Mode on: `_external_heat_config` builds the detector disabled. The freeze is narrowed, not `facts.external_heat`: additive rows in `learning_freeze.py`, raised while the executed interval's modelled source heat is above zero or availability is unknown or stale.
- Refused, because unmetered source heat reaches the emitters: `Sample.ROOM_AIR`, `Sample.OCCUPANCY`, `Sample.COMFORT`, `Sample.SPACE_HEAT`, and `Sample.METERED_SPACE_HEAT` (the meter's place relative to the source is not known).
- `Sample.PLANT`: its tank-standby and buffer samples are refused in intervals where the modelled source charge into the store is above zero (a negative store share, D2), through an evidence flag as `unplanned_charge` is; its COP sample is kept.
- `Sample.TANK_DRAW`: refused while the source owns hot water and is available; admitted otherwise.
- Admitted and pinned so by test: `Sample.CEILING` (a pump draw, although it sits in the open-window set) and `Sample.DELIVERED_RATIO`.
Consequence, stated: on a boiler-primary house the house-response learners hold their stored or configured values for most of the heating season and learn only in intervals the pump carries alone. The pump-or-source choice at a step compares price over COP with the cost and does not read those values; the planned quantity of heat does. This is a product trade-off still with the owner, routed in section 9.

**D9, diagnostics.** One payload block from a new module free of Home Assistant imports: per step the pump's heat cost (price over the kernel's COP at the planned tank temperature, part-load derated as the wood view does), the source's cost, which is cheaper, planned source kWh, fuel cost, the source-alone cost. `cheaper_steps` is reused. The block and the `describe_setup` slot are absent, not empty, when the mode is off.

## 3. Shape

Interfaces (new names in prose):
- `simulate_step` and the two step functions under it: one keyword argument, the source at this step (capacity, zero is off; hold temperature; design spread), None off; the step books the source's kW on a per-step ledger attribute beside `_step_buffer_refused`, sub-step averaged the same way and read by the caller in the same iteration.
- `WeatherSeries`: one optional field, the source (the per-step capacity series, infinite uncapped and zero unavailable, with the hold temperature and the spread), None off; `from_horizon` copies it. `simulate_trajectory` and `simulate_trajectory_with_dhw` return one trailing track, None when off; `simulate_trajectory_batch`'s dict gains the key.
- `ForecastSeries`, `_Horizon`: the source field and a per-step cost. `_solve_objectives`: the fuel term in `objective` and `_cost_terms_batch`, bit-identical row for row. `_terminal_cost` caps a kWh's refill value at the source's cost where available at the horizon's end (objective only). `_replay_end_state` takes the source as it takes `external_heat_kw`. `_compute_baseline_power` clears it on entry.
- `OptimizationResult`: fuel cost and the source's schedule.
- Options, off by default: enable; cost (`_money`) and cost entity; availability entity; capacity; hold temperature; design spread; the two flags.

Flow per cycle: coordinator reads cost and availability → new module resolves the series → `SolveInputs` → objective, `_tighten_buffer_caps`, the combi walk, the hot-water path's published trajectory and `_replay_end_state` all simulate the one weather → result → payload block → sensor and card.

Invariants: (i) off or unavailable is today's arithmetic; (ii) zero capacity equals off bit for bit; (iii) per step emitter heat = store share + source heat; (iv) tank at or above L books no source heat; (v) scalar, batch and single step agree bit for bit; (vi) the reference's simulation never runs with the source; (vii) every simulation of the shipped schedule outside the objective agrees with the objective's own trajectory at that schedule: the replayed end state, the hot-water path's published last row and its `optimized_end`, the refused track `_tighten_buffer_caps` reads, and the combi walk's buffer track.

## 4. The saving: owner question and decision

The question as asked (against the ruling of 2026-11-04):

> In hybrid mode the plan minimises electricity plus the second source's fuel (its cost per kWh times the heat it is planned to deliver). In this mode only, should the reported saving subtract that fuel cost, that is, saving = the reference's electricity − (the plan's electricity + the second source's fuel)? Or should it stay as the 2026-11-04 ruling has it for firewood, counting the second source's heat and not its cost?
> (a) Subtract it: the saving is the same money the plan minimises, and a plan that leaves everything to the boiler shows none. Firewood outside this mode stays as ruled. The metered saving then subtracts an estimated fuel figure, because nothing meters the boiler's heat.
> (b) Keep the ruling: one saving rule on every house. In this mode the saving then grows with every kWh the boiler supplies, the opposite direction to the cost being minimised, and the card states that fuel is not counted.

Decision, recorded under the mandate: **(a), in hybrid mode only.** Part 4 builds it: the planned saving subtracts planned fuel; `_deferred_energy_cost` caps its refill value at the source's cost where the source is available; `ledger.py` subtracts realised fuel, which is the modelled source heat of each executed interval (the interval replay, `_replay_step`, with that interval's availability) times the cost in force, and the card labels it estimated. Firewood and every house with the mode off keep the 2026-11-04 arithmetic bit for bit. Parts 1 to 3 publish the fuel cost beside the standing saving; the mode's saving is (a) from part 4.

## 5. Parts

| part | owner | content | round 11 |
|---|---|---|---|
| 1 | `thermal_model.py` | D2's law at the three valve sites, through `simulate_step` and the trajectories; the weather's source field; the track | yes |
| 2 | `optimizer.py` | source on the inputs and the horizon's weather, fuel term and twin, terminal cap, `_replay_end_state`, the one exclusion in `_compute_baseline_power`, result fields | yes |
| 3 | new module; `coordinator.py`, `config_flow.py` call it | options and refusals, entity reads, interval replay, detector off, freeze row, hot-water flag, payload block, sensor, `describe_setup`, `docs/configuration.md`, `strings.json`, `translations/en.json` | yes |
| 4 | `wood_fuel.py` (the saving predicate); `optimizer.py` and `ledger.py` read it | section 4's three places, answer (a) | yes |
| 5 | `dhw_planner.py` | pump hot water priced against the source | proposed after |
| 6, 7 | `thermal_model.py` | two-tank parallel valve; no-valve, direct slab, sources that may not run with the pump | proposed after, on request |

Parts 5 to 7 past closure is a recommendation; the deferral is the owner's or the contributor's to state. Part 3's coordinator method is registered in `tests/seam_map.json`.

## 6. Alternatives that lost

- **Lumped split (round 1's law): store draws at min(tank, curve), source the rest.** Over-credits the store whenever the tank is under the curve (6/11 against 0 in the verdict's case) and cannot express a tank colder than the return.
- **Cap the price at cost times COP and re-attribute capped steps.** The virtual source inherits every pump constraint: pins, `off_steps`, `power_caps_extra`, level projection, start and switch costs, the capacity tariff and the PV split in `_energy_cost_fn`.
- **A second decision vector.** Doubles the variables on the Raspberry-Pi target and plans a boiler the integration does not control.
- **Price `external_heat_kw`.** Exogenous; the pump could not displace it.
- **Freeze on `facts.external_heat`.** Refuses every kind all season on the requester's house (D8).
- **Attach the source in the objective only (round 2's D3).** Every other simulation of the plan (the hot-water path's published trajectory, `_tighten_buffer_caps`, the combi walk) then needs its own attach site, and one missed sags the house; one exclusion site at the reference is the smaller set.

## 7. Sibling sites

- Valve law: `git grep -n -e "_valve_flow_set(" -e "_tank_bounded_draw(" -e "emitter_delivery(" -- custom_components/heatpump_optimizer/thermal_model.py`. In: `_single_valve_rates`, `_valve_two_zone_delivery`, the batch branch. Out: `_valve_draw_circuits` and `valve_charge_demand` (the reference, D3), the flow-set reader.
- Single-step callers: `git grep -n "simulate_step(" -- custom_components`. In: the trajectory loops in `thermal_model.py` (part 1); `_replay_end_state` (part 2); `_replay_step` in `coordinator.py` (part 3, or the interval's prediction reads the source's heat as model error). Out, each stated: the reference loop in `_compute_baseline_power` (D3); `away.py`'s recovery time (pump-only, so it over-estimates with the source on: carried, n6); `sysid.py` and `diagnosis.py` (their samples are refused by D8's row while the source delivers); `topology.py`'s advisor replay (advice on a house without the source).
- Pricing: `git grep -n -e "energy_cost_of(" -e "_refill_price(" -- custom_components`. In part 2: `objective`, `_cost_terms_batch`, `_terminal_cost`. Part 4: `_deferred_energy_cost`. Out: the paid-cost closure, `dhw_planner.py`.
- Weather consumers: `git grep -n -e "WeatherSeries.from_horizon(" -e "WeatherSeries(" -e "weather=" -- custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/dhw_planner.py`. In by default, each under invariant (vii): `_solve_objectives`, the hot-water path's `simulate_trajectory_with_dhw` call in `_optimize_with_dhw` and its `optimized_end`, `_tighten_buffer_caps`, the combi space-net walk in `_combi_flux_exchange`. Carries it and reads nothing of it: the wood-coil read in `dhw_planner.py`, which needs the wood group D7 refuses the mode with. Excluded, one site: `_compute_baseline_power` on entry (`git grep -n "_compute_baseline_power(" -- custom_components` lists the callers it covers). Never carries it: `_day_mean_weather` (the reference day).
- Track unpacking: `git grep -n -e "simulate_trajectory(" -e "simulate_trajectory_with_dhw(" -e "simulate_trajectory_batch(" -- custom_components tests dev/audit/harnesses`.
- Detector consumers: `git grep -n -e "blocking(" -e "\.suppressing" -e "forecast_free_heat(" -- custom_components`.

## 8. Evidence, by part

One new harness in `dev/audit/harnesses/`, named for the group, synthetic installs only (a 750 L valved tank). Part 1 commits it; later parts add arms and re-run earlier ones at their merge base.

- **Part 1.** Failing test in `tests/features.py`, with `emitter_design_delta_t` pinned at 11 K in the fixture: curve 35, spread 5, slab 24, tank 30 gives return 30, store share 0 and the whole delivery booked to the source; a second row at the default 15 K asserts the numbers it gives (return 31.33, a negative share near −0.36, source near 1.36 of the delivery), computed in the test from the water-side balance. Arm share: store share against tank temperature at a fixed curve, compared with a water-side balance computed in the harness from mass flow, not from the kernel's expression; it must move when the spread is perturbed (3 to 10 K, printed) and when the hold temperature is. Nulls: series None gives tracks byte-identical to the base; zero capacity equals None; a tank at L books zero. Arm cap: a capacity that binds clips the track and the room sags. Mutation targets: the return temperature, the share's numerator and denominator, the capacity clip, the sub-step average, in scalar, batch and single step.
- **Part 2.** Failing test: the pump is off at a step whose price over COP exceeds the cost and on where it undercuts. Measured claim: plan total (electricity plus fuel) is at most that of pump-never and of the request's rule (pump on exactly where price over COP is under the cost). Nulls: None reproduces every fixture under `tests/golden/`; cost zero gives zero pump kWh; **the reference's kW and end state with the mode on equal mode off bit for bit, on both solve paths and `reference_day`**; invariant (vii), each with the mode on: `optimized_end` from the replay equals the solve's last trajectory row (space-only fixture); on a hot-water fixture the published last row and `optimized_end` of `_optimize_with_dhw` equal the objective's trajectory at the shipped schedule; the refused track `_tighten_buffer_caps` reads equals the objective's; on a combi fixture the walk's buffer track equals the objective's. Perturbation: doubling the cost does not lower pump kWh beyond a measured tolerance. Arm where capacity binds and the comfort term starts the pump. Mutation targets: the fuel term in each twin, the terminal cap, the source argument of the replay, the clearing line in `_compute_baseline_power` (deleting it must fail the reference null), the copy in `from_horizon` (deleting it must fail (vii) on the hot-water fixture).
- **Part 3.** Failing test: mode on, a tank warming with the pump idle leaves the detector inactive. Nulls: mode off, the same trace activates as at the base; unknown availability gives today's plan sha. Arm freeze: samples admitted and refused per kind on a synthetic season, with rows for the `Sample.PLANT` split (tank and buffer refused under a source charge, COP kept), `Sample.CEILING` admitted, and `Sample.TANK_DRAW` under each hot-water flag. Arm churn: plan sha changes per cycle on a toggling availability trace. `tests/config_flow_steps.py` for each refusal of D7.
- **Part 4.** Failing test: a pump-never plan's saving is not above zero. Nulls: mode off, and firewood configured, give the saving of the base bit for bit; with the source unavailable the mode's saving equals the mode-off saving. Perturbation: the planned saving falls by the planned fuel when the cost doubles at a fixed schedule. Mutation targets: each of the three subtractions.
- **Goldens.** Parts 1, 2 and 4: every fixture byte-identical, both claim files untouched. Part 3: `tests/golden/config_flow.json` moves (the flow's schema gains the mode's fields; no existing field changes) and is claimed in `tests/golden/claimed_drift.txt` with that direction for the version current at build time. The `coord_*` fixtures and the card states stay byte-identical because the block and slot are absent when off; `tests/golden/card_claimed_drift.txt` is untouched, and a card state with the mode on is a new state. Any other fixture that moves is a stop back to the designer, not a claim.

## 9. Hot files, serial position, routed decisions

Part 1 → 2 → 3 → 4, serial. `thermal_model.py`: after R11-OUTSIDE-COP-SOURCE, beside R11-SEAM-actuation-writes. `optimizer.py`: after R11-DHW-CANDIDATE-STAGE. `coordinator.py`, `config_flow.py`: after R11-OUTSIDE-COP-SOURCE (itself after R11-SEAM-learners) and R11-OWNER-COOLING-AUTORETURN. Other languages follow R11-OWNER-LANGUAGES. No carry owed or received at this base. Structure ratchet: `module_excess_loc` and `class_excess_loc` already count the modules each part grows; pay by a move inside the part or ask for the raise before the branch is pushed. New files are classified in a closure or on `tests/closure.py`'s INERT list.

- decision: owner, made: section 4, answer (a).
- decision: owner, open. D8's trade-off: house-response learners idle while the source delivers. Either outcome leaves parts 1 and 2 unchanged.
- decision: orchestrator. Whether part 1 waits for the contributor's answer on where boiler and pump connect to the tank. The law covers a source that tops up (L the curve) and one that holds a section (L its temperature); a boiler charging the whole tank makes the mode plan nothing.

## 10. The verdicts, point by point

Round 2 (0bcb637dc3), its one point: D3 reversed (option (b)); section 7's weather-consumer list rules each site; invariant (vii) and part 2's nulls reach `_optimize_with_dhw`, `_tighten_buffer_caps` and the combi walk; the wood-coil read is stated out under D7. Its carries: r5a in part 1's failing test; r5 in the preamble; r6 and r7 in D8 and part 3's freeze arm.

Round 1 (a3da91c4cc), read resolved by round 2: 1 → D2, arm share. 2 → sections 3 and 7. 3 → section 8 Goldens, D9. 4 → D4, section 4. 5 → part 2's null, now with D3's single exclusion. 6 → D8. 7 → D7. 8 → the preamble.

## Notes for the fixer

- A commanded valve schedule (`valve_targets`) lowers the curve the source lifts to; print source kWh with and without the hold-candidate pass. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n1)
- The legionella scheduler must not ask a pump cycle while the source owns hot water; `check_mode_block` is the nearest precedent, not the mechanism. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n2)
- The combi store's `buffer_exo_kw` draws on the tank the source lifts; part 2 asserts the mode changes no hot-water figure on a combi fixture, or says what moved. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n3)
- The two-zone scalar branch mirrors arithmetic order to stay bit-identical at zero wood share; branch on the capacity before the existing expressions, never inside them. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n4)
- Re-measure every claim at the part's own merge base; challenger margins are measured, never assumed. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n5)
- `away.py`'s recovery estimate is pump-only and over-estimates with the source available; measure by how much before deciding whether part 3 passes the capacity. Carry: R11-OUTSIDE-HYBRID-SOURCE (item n6)
- Availability is held across the horizon; an entity that follows the burner flips the plan between two regimes each cycle. Document which signal is meant and measure churn on a toggling trace. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r1)
- A stale availability reading while the boiler delivers must not leave the house-response learners unfrozen; D8 freezes on unknown or stale, test it apart from a definite off. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r2)
- "Doubling the cost never lowers pump kWh" is a monotone claim on a multi-start local solver; assert it with a measured tolerance. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r3)
- A capped source below the curve lets the room sag again; keep the arm where capacity binds and the comfort term starts the pump. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r4)
- Part 1's failing test pins `emitter_design_delta_t` or asserts the share numerically; section 8 does both. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r5a)
- Cite the COP sibling at 37fdcb7a13 in the part-1 body and re-check `marginal_cop`, `compute_cop` and `compute_cop_dhw` at that group's merged head before part 1 opens. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r5)
- `Sample.PLANT`'s tank and buffer samples are refused while the modelled source charge into the store is above zero; the COP sample is kept. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r6)
- `Sample.CEILING` is pinned admitted by a test, with the reason beside it. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r7)

Seat tokens: the harness reports none for this seat.
