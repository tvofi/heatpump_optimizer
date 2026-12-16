# R11-OWNER-TWO-TANK-COUPLING-COP: one charging law at the pump outlet, and a pipe coupling between the tanks (architect note)

**SHAs.** This seat was dispatched at base d27913bde5f6243870d2ca7b193491a7fdea83fc. The code was read at predecessor R11-OUTSIDE-WOOD-MASONRY-HEATER's handoff head 63334a5d6b (PR #4301, handed off, unmerged; design approved at ce705debc4, verdict 4c09497f). The base is not an ancestor of that head, which last merged main at 2d47ce76fe. Every `path:line` below is read at 63334a5d6b. Before dispatch the fixer re-reads #4301's merged diff (designer.md step 9). The predecessor adds a room heat term to both free-heat lines of `valve_store.py` and to the rate sites of `thermal_model.py`; this note's terms sit beside those, not inside them.

**Evidence.** There is no finder harness; this is an owner report. The owner's order of 2026-12-15 is quoted in the brief: with no fire, the wood tank rose 0.63 K/h against the buffer's 2.18 K/h while the pump heated; both tanks fell 1.5-1.8 K/h with the pump off; the pump outlet runs +4.1 K median over the tank; the jacket tank's charge collapsed from 60 to 1.5 K/h across 30-55 C with the outlet capped at 61-62 C. The out-of-tree evidence file is named in the roster's architect note. No install value enters a fixture: section 6's fixtures are synthetic.

## 1. What holds at the head

- `_two_tank_rates` (thermal_model.py:2503) returns `(thermal_power - q_rad - q_floor - q_buf_loss + wood_draw) / C_buf` and `(ext - wood_draw - q_wood_loss) / C_w`. Pump heat reaches only the buffer, so without a fire the wood tank can only cool. It has two callers: the scalar step at thermal_model.py:3874 and the batch twin at :4502. The ceiling clamp at `WOOD_TANK_MAX_TEMP` books refused heat on `_step_wood_refused`.
- The space COP of a throttled plant is `compute_cop(..., flow_temp=state.buffer_tank_temperature if throttled else None)` (thermal_model.py:3800). The `cop_flow_carnot` branch passes it to `_cop_law(..., tank=True)`, and from there to `flow_lift_factor` on the nameplate law or to `cop_law.priced` under a map. `marginal_cop` (:3294) prices the settlement's buffer share through the same `compute_cop`. `lift_factor` (:3273) serves the health watch at coordinator.py:1316, which divides a space sample by the lift at the measured supply (`_flow_bias.last_supply_c`).
- Hot water: `dhw_charge_kw` (thermal_model.py:2245) is `compute_cop_dhw(outdoor, temp) * heat_per_cop_kw(power)`, and `store_step` (:2168) clamps only at `store.rating_max_temp`. There is no pump outlet limit: `grep -rniE "max_outlet|outlet_max|pump_max_out"` over the package prints nothing. `compute_cop_dhw` prices at the tank's own water (`tank=True`).
- The wood booking: `wood_settlement` (wood_fuel.py:140) books `free_heat_kw`, which is the measured valve displacement times space demand (external_heat.py:445) while the detector is active or fading. Any heat in the wood tank, pump heat included, is booked as wood.
- Plumbing: `apply_topology` (services.py:1127, schema :249) stores `topology_layout` and `topology_positions` and toggles `dhw_enabled` and `wood_furnace_enabled`. The hot-water kind is already stored as `CONF_DHW_COMBI_TANK_ENABLED` and `CONF_DHW_WOOD_COIL_ENABLED`. Nothing stores how the tanks are joined.

## 2. Owning seam

The owner is the **store model**: the roster's seam. It is `thermal_model.py` (the rates, the COP law and the hot-water charge), with `valve_store.py` holding the pure helpers: the coupling flux, and the charging-approach and outlet-ceiling law.

Callers only:
- `flow_lift.py` gains a pure learner of the charging approach, beside `FlowCurveBias`.
- `coordinator.py` feeds it samples and sets two `ThermalParameters` fields.
- `external_heat.py` reads the wood tank's fire share for the booking.
- `const.py` declares the keys.
- `services.py` and `topology.py` validate and store the plumbing answers, as they already do for the layout.
- The card edits them.

The plumbing answers have **one stored copy**: the entry options that `apply_topology` writes, read through `ThermalParameters` exactly as `topology_layout_override` is (thermal_model.py:371). No concern needs two owners: the editor is configuration UI over keys whose meaning the store model owns. The editor lands as its own part (section 7) so the physics does not wait on the card.

## 3. Shape

**Plumbing answers.** These are new option keys, named here in prose because they are not yet in the tree:
- *tanks joined*: separate, or top-and-bottom pipes.
- *pump inlet*: buffer bottom, or the joining bottom pipe. It is offered only when the tanks are joined.

Both are offered only for `two_tank_4way` and validated in `handle_apply_topology` against `topology_layout_valid`. A missing key reads as **separate**, which is today's model. The hot-water kind is **not** a new key: the setup tab edits the existing combi and wood-coil keys.

A third new key is the *pump maximum outlet temperature* (°C). It is a machine rating, so it goes on the options flow's heat-pump step, not the setup tab. Absent means no ceiling.

**Charging law (gap 2 and carry 0)** is one function in `valve_store.py`, pump outlet = store temperature + approach, where:
- **approach (space)** is the learned median of (supply - buffer) on space-charging intervals while the compressor runs. It is learned only where `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY` and `CONF_BUFFER_TANK_TEMP_ENTITY` are both configured. Until 5 samples (`FLOW_BIAS_MIN_SAMPLES`) it is the documented default spread of 5 K, the EN 14511 rated-condition spread. The return entity, where configured, bounds a sample: supply - return must be positive or the sample is dropped. With no supply entity the approach is **0**, so the price is today's, bit for bit.
- **approach (hot water)** is the same median on hot-water legs, read from the leg window `duty_switch` already opens for `dhw_approach.Episode`. It is never read from `dhw_heating_active`, which stays true while the pump serves space heating (coordinator.py:3866 feeds only the profile learner). Samples whose supply lies within 2 K of the ceiling are dropped, so the approach is learned below the knee.
- **outlet** = min(store + approach, ceiling), the ceiling only where configured.

What changes:
- `compute_cop`'s `cop_flow_carnot` branch prices `flow_temp + approach_space`.
- `compute_cop_dhw` prices the hot-water outlet.
- `marginal_cop` inherits both, so the plan, the settlement re-pricing and the terminal valuations use one law.
- The health watch already divides by the lift at the measured supply. The law is pinned so that `lift_factor(outdoor, buffer + approach_space)` equals the factor the plan priced on a fixture whose supply reads buffer + approach.

**Hot-water taper.** `dhw_charge_kw` caps the heat at Q = min(Q_pump, Q_pump × (ceiling - T_tank) / approach_dhw)⁺. That is a heat exchanger of UA = Q_pump / approach at full pump heat. The rise slows above ceiling - approach and stops at the ceiling. The step's electrical power is scaled by Q / Q_pump, so the plan pays only for heat it can put in, and heat over electrical is the COP at the outlet. The combi store and the wood coil take the same cap at their own store temperature, under the same rule.

**Tank coupling (gap 1).** Only while *tanks joined* is top-and-bottom, *pump inlet* is the joining pipe, the wood tank is modelled (`two_tank_active`, valve_store.py:506) and the pump runs:
- The flux is Q_x = phi × (Q_pump / s) × (T_buf + approach_space - T_wood), clipped at 0. Here s is the space spread (approach_space, or its 5 K default where joined and unlearned) and phi is the share of the pump's flow drawn through the wood tank.
- At equal tank temperatures Q_x = phi × Q_pump: the owner's "roughly a third" is phi ≈ 1/3.
- Anti-overshoot: Q_x × dt ≤ C_eq × (T_out - T_wood), where C_eq = C_buf × C_w / (C_buf + C_w). Q_x is further clipped so that the wood tank stays below `WOOD_TANK_MAX_TEMP`. Nothing is refused and deleted.
- `_two_tank_rates` gains Q_x: subtracted in the buffer's numerator and added in the wood tank's. The term is **absent, not + 0.0**, when the answer is separate, so every float is the head's.
- With the pump off there is no forced flow and no term. This matches the owner's measured parallel cooling.

phi is learned in `flow_lift.py` from the two probes on pump-on, fire-off intervals (detector idle). The estimate is phi = (C_w × dT_wood/dt + q_wood_loss) / (Q_pump / s × (T_out - T_wood)). It is a clipped median over a window, bounded [0, 1]. Until 5 samples phi is the volume share V_w / (V_w + V_buf), the neutral hydraulic prior for two equal-resistance parallel tanks.

**Wood provenance.** The step carries the wood tank's fire share f: Q_x adds pump-origin energy, `ext` adds fire energy, and draws and losses debit both pro rata. The step publishes f beside `_step_wood_refused`. At runtime `external_heat.py` keeps the same two accounts on `wood_energy_kwh` and books `free_heat_kw` × f. `simulate_wood_slots` (wood_fuel.py:449) and `night_advice` (:302) read the modelled fire share, so pump heat is never priced as firewood. When separate, f ≡ 1 and is not applied.

```
setup tab -> apply_topology -> options{tanks joined, pump inlet} -> ThermalParameters -> _two_tank_rates(+Q_x)
supply,buffer,legs -> flow_lift approach & phi learners -> coordinator -> ThermalParameters(approach_space, approach_dhw, phi)
  -> compute_cop / compute_cop_dhw / marginal_cop (outlet) ; dhw_charge_kw (taper) ; health watch lift_factor
step f (fire share) -> wood_fuel slots/advice ; external_heat two accounts -> wood_settlement
```

**Invariants**
- Per step, ΔE_buf + ΔE_wood = (Q_pump + ext - delivery - losses) × dt to 1e-6.
- 0 ≤ f ≤ 1.
- Q_x never reverses the tanks' temperature order within a step.
- No answer, no supply entity and no ceiling means plans, savings, payloads and goldens are byte-identical, and both claim files are byte-identical.

## 4. Alternatives, and why each lost

- **A constant share of pump heat routed to the wood tank** (Q_x = phi × Q_pump). It lost because it keeps heating a wood tank hotter than the outlet, which breaks the temperature-order invariant.
- **A default approach for every install.** It moves every throttled install's plan and breaks the brief's null control as written ("no supply entity ... plans byte-identically"). The 5 K default is kept only as the cold-start prior where a supply entity exists, and for the coupling where the tanks are joined.
- **Reusing `flow_limit.high_limit` as the outlet ceiling.** It lost because that is the *space* set-point's high limit (`CONF_FLOW_HEAT_C`, default 55 C), which a hot-water charge legitimately exceeds.
- **Plumbing in the options flow.** It is refused by owner ruling 2026-12-15 (carry 1).
- **Booking wood by the detector alone.** That is today's behaviour and the defect.

## 5. Sibling sites

- `git grep -n "_two_tank_rates\|two_tank_active(" -- custom_components/` returns the two rate callers and the gate. Both rate callers take Q_x through one expression.
- `git grep -n "compute_cop_dhw(\|marginal_cop(\|flow_temp=state.buffer" -- custom_components/` lists the outlet-priced sites. They are covered by the change inside the law, not per caller. The exception is `flow_meter.py:343`, which passes a *measured* supply and is left untouched (it is already an outlet).
- `git grep -n "dhw_charge_kw(" -- custom_components/` lists the taper sites.
- `git grep -n "free_heat_kw\|wood_energy_kwh" -- custom_components/` lists the booking sites.
- The class checks run on the new calls: `python3 -I tools/audit/enumerate.py d14-classes`.

## 6. D12 matrix (`python3 -I tools/audit/enumerate.py d12-cells`; re-measure at the merge base)

| axis, level | behaviour | test |
|---|---|---|
| layout `no_valve`, `single_tank_valve`, `valve_upper_direct_slab` | No coupling, because no wood tank is modelled; the joined answer is refused by `apply_topology`. The space approach applies only where `cop_flow_carnot` throttles. | features_model.py, features.py |
| `two_tank_4way` × separate / joined × inlet buffer-bottom / joining-pipe | Q_x only when joined and the inlet is the joining pipe; otherwise byte-identical (null control) | features_model.py |
| buffer small / absent (`tank_volume`) | Q_x is bounded by C_eq; an absent buffer has no wood tank and no coupling | features_model.py |
| secondary heat: none, wood + tank, wood coil, generic external heat, PV | f applies only with a wood tank; with generic external heat or PV, f is not computed and the booking is unchanged | features_inputs.py |
| fire on while joined | ext and Q_x add; f is between 0 and 1; the settlement books the fire share only | features_model.py |
| `mixing_valve_mode` throttling / absent | absent: no buffer pricing, approach not applied | features.py |
| DHW none / separate tank with diverter / combi store / wood coil | taper and outlet COP for each kind at its store temperature; none: no-op; wood coil: only the pump's share is capped | features_plan.py |
| supply present / absent × return present / absent × `CONF_FLOW_METER_ENTITY` present / absent | supply absent: approach 0 (null control). A flow meter's measured heat replaces Q_pump in Q_x and the taper cap. Return absent: no sample bound. | features_inputs.py |
| ceiling configured / absent × setpoint below / above ceiling - approach | absent or below: the charge is byte-identical; above: slows, then stops | features_plan.py |
| emitters radiators / floor; zones one / two | the coupling acts on the store, not on the emitters; `two_tank_4way` needs two zones | features_model.py |
| control surface: `operation_mode`, `valve_write_target`, `compressor_modulation`, `pump_duty_mode` | values only; observe and off write nothing new | features_plan.py |
| cooling (`climate` summer_cool) | no approach learning, no coupling, no taper | features_inputs.py |

Not reached: `price_shape`, `grid_fee_mode`, the unit axes, `era`, `language` and the room-source slots. Their reason is that the change touches no input those axes read.

## 7. Evidence plan, size, order

**Failing tests first.** Each goes red at the head.
- (a) In `tests/features_model.py`, a joined two-tank fixture with the pump on and no fire: the wood tank warms, and ΔE_total equals pump heat minus delivery minus losses to 1e-6. Perturbation: drop Q_x, the wood tank cools, and the test goes red.
- (b) In `tests/features.py`: COP at a fixed buffer temperature falls as the learned approach rises. Perturbation: price at the tank, and the test goes red.
- (c) A jacket-tank fixture: the rise slows above ceiling - approach and stops at the ceiling. Perturbation: no ceiling, and the test goes red.
- (d) The booking: joined, no fire, valve drawing wood-first. `free_heat_kw` × f books 0 wood. Perturbation: f = 1, and the test goes red.
- (e) In `tests/card.mjs`, a setup-tab answer is changed and saved, and both the drawing and the stored option change. Perturbation: no `apply_topology` call, and the test goes red.

**Null controls**
- `GOLDEN_MODE=drift` byte-identical with every new key absent.
- Both claim files byte-identical.
- A separate-tanks fixture equals the head bit for bit.

**Mutation targets**
- Q_x's sign at both rate sites.
- The C_eq clip and the inlet gate.
- The approach added in `compute_cop`.
- The taper's min.
- The electrical scale.
- The f debit.
- The 2 K sample band.
- The 5-sample gate.

**Split** (above one L): three parts, all in the store-model seam.
- **P1, charging law** (gap 2 and carry 0): thermal_model.py, valve_store.py, flow_lift.py, coordinator.py, const.py, config_flow.py, tests.
- **P2, coupling and provenance** (gap 1): thermal_model.py, valve_store.py, flow_lift.py, external_heat.py, wood_fuel.py, services.py, topology.py, const.py. It goes after P1, because it reads the approach.
- **P3, setup-tab editor** (carry 1): the card and `tests/card.mjs`. It goes after P2, because it reads P2's keys.

All three go after #4301. The hot files are `thermal_model.py`, `valve_store.py` and `coordinator.py`. This group owes no carry and receives carries 0 and 1. No pinned grader is known to register these keys, so no p1/p2 split is owed under `fixer.md`. The words land in `docs/how-it-works.md` (coupling, charging law) and `docs/configuration.md` (the outlet ceiling key, the setup-tab answers).
