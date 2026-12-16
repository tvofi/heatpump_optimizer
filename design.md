# R11-OWNER-TWO-TANK-COUPLING-COP: one charging law at the pump outlet, and a pipe coupling between the tanks (architect note, revision 2)

**SHAs.** Dispatched at base ed8258cbcfa9aec655f749244a0d218d11e0afd2. The code is read at predecessor R11-OUTSIDE-WOOD-MASONRY-HEATER's handoff head **d703203dda** (PR #4301, open, unmerged), which merges that base, so the base is its ancestor. Revision 1 read 8d09215b4e. Between the two, #4301 merged main; of the files this note cites, only `thermal_model.py` (lines after 3110 moved by −6) and `coordinator.py` (by −1 near :4521 and :5320) moved, and every `path:line` below is re-pinned at d703203dda. Before dispatch, the fixer re-reads #4301's merged diff (designer.md step 9). #4301 adds a room heat term to the free-heat lines of `valve_store.py` and to the rate sites of `thermal_model.py`; the terms in this note sit beside those, not inside them.

**Evidence.** There is no finder harness: owner report. The owner order of 2026-12-15, quoted in the brief: with no fire the wood tank rose 0.63 K/h against the buffer's 2.18 K/h while the pump heated; with the pump off both fell 1.5-1.8 K/h; the pump outlet ran a median +4.1 K above the tank; the jacket tank's charge rate fell from 60 to 1.5 K/h across 30-55 C, the outlet capped at 61-62 C. The out-of-tree file is the one the roster's architect note names (Gap 3). Every fixture is synthetic.

## 0. Revision 2: answer to verdict 7e0f6a0daf

| verdict item | answer | where |
|---|---|---|
| 1. class-open: §5's `compute_cop_dhw(` grep misses the alias at thermal_model.py:3634 (`compute_cop = self.compute_cop_dhw`) inside `extend_dhw_temps`, which turns power into tank heat at :3638-3643 and serves the refreshes at dhw_planner.py:2006, :2039, :2195 | The site is T-taper. The class is closed structurally, not by one more row: **one hot-water charge law** (§3), forward and inverse, and `extend_dhw_temps` and the simulation step of `_clamp_dhw_to_capacity` (dhw_planner.py:1858, :1907) both call the same forward function, so the plan and its refresh cannot disagree. The enumeration is now a **word** match over every COP entry point and every power↔heat conversion helper, which prints bound aliases (thermal_model.py:3634, optimizer.py:981) and callables passed as values (wood_fuel.py:707). Every code line it prints has a row. Test (c) gains the refresh leg; the alias line is a mutation target. | §3, §5, §7 |
| r2-n1 existing `marginal_cop` calls | Each is classified in §5 with the temperature it passes; the fixer restates it before handoff. | §5, §7 |
| r2-n2 heat_price.py:72 follows dhw_planner.py:1330 | Pinned by one assertion in test (h). | §7 (h) |
| OD1, OD2 | Ruled by the orchestrator's RULING-DEFAULT under mandate 7761231887, each as this note recommends; quoted under **Decisions for the owner**. | §8 |

The enumeration the verdict asked for (`git grep -n "compute_cop_dhw\b"`) found the one alias; the same blind spot (a call-form grep) also missed the conversion helpers. They are T-taper sites too: dhw_charges.py:177, :188; dhw_planner.py:466, :734, :1461, :1524, :1752, :1767, :2166, :2186. §5 now lists them.

## 1. What holds at the head

- `_two_tank_rates` (thermal_model.py:2503) gives pump heat to the buffer only; without a fire the wood tank can only cool. Rate callers: the scalar step at :3868 and the batch twin at :4496.
- The space COP of a throttled plant passes the buffer temperature as `flow_temp` (thermal_model.py:3794, :3697; `_batch_cop` at :4476, :4541; optimizer.py:1270).
- `marginal_cop` (thermal_model.py:3288) prices a store and hands the store temperature straight to `compute_cop` or `compute_cop_dhw` (:3316, :3322).
- `lift_factor` (:3267) serves the health watch, which divides at the measured supply (coordinator.py:1316). `last_supply_c` is refreshed every cycle in any duty and is None when stale (flow_lift.py:178).
- Hot water: `dhw_charge_kw` (thermal_model.py:2244) prices `compute_cop_dhw(outdoor, temp)` at full pump heat; `extend_dhw_temps` (:3618) repeats that arithmetic inline through an alias; `dhw_planner.py` and `dhw_charges.py` re-price and convert the same tank in their own loops (§5). Nothing models a pump outlet limit.
- Wood booking: `free_heat_kw` (external_heat.py:205) is the valve displacement times space demand while the detector is active or fading, zero when idle. Any heat in the wood tank is booked as wood.
- `handle_apply_topology` (services.py:1127) stores the layout and box positions in the entry options. Nothing stores how the tanks are joined.

## 2. Owning seam

The owner is the **store model**: `thermal_model.py` (rates, COP law, hot-water charge law) and `valve_store.py` (the pure helpers: coupling flux, charging outlet, hot-water heat cap). Callers only: `flow_lift.py` (pure learners for the two charging offsets and phi, beside `FlowCurveBias`); `coordinator.py` (feeds them, sets `ThermalParameters`); `external_heat.py` (books the fire share through the `valve_store.py` coupling helper); `dhw_planner.py` and `dhw_charges.py` (tank-kind callers, repointed); `services.py`, `topology.py` (store the plumbing answers); the card (edits them). The plumbing answers have one stored copy, the entry options `apply_topology` writes, read through `ThermalParameters` as `topology_layout_override` is (thermal_model.py:373). No concern needs two owners.

## 3. Shape

**Plumbing answers** (new option keys, in prose because they are not in the tree yet): *tanks joined* (separate, or top-and-bottom pipes) and *pump inlet* (buffer bottom, or the bottom joining pipe). Offered only for `two_tank_4way`; `handle_apply_topology` refuses them for any other layout. A missing key reads as separate, today's model. The hot-water kind reuses `CONF_DHW_COMBI_TANK_ENABLED` and `CONF_DHW_WOOD_COIL_ENABLED`. The *pump maximum outlet temperature* (°C, the ceiling) is a machine rating and goes on the options flow's heat-pump step; absent means no ceiling.

**One COP law, two temperature kinds.** `compute_cop(flow_temp=…)` and `compute_cop_dhw(…, dhw_temp)` stay byte-for-byte: the COP at a **known outlet water temperature**. The charging-outlet helper in `valve_store.py`: outlet = min(store + offset, ceiling) for offset ≥ 0.5 K, else store; the ceiling only where configured. `marginal_cop(store, store_temp)` is the **only** place that applies it, for `"buffer"` (offset_space) and `"dhw"` (offset_dhw). `_batch_cop` applies the same helper to T_buf; its bitwise parity with the scalar step is pinned by a scalar-versus-batch parity check (the fixer names the existing one or adds one). A known-temperature caller never passes through the helper.

**One hot-water charge law (revision 2).** Every conversion between pump power and hot-water tank heat goes through one pair:
- *Forward*, `dhw_charge_kw(model, T, P, outdoor, humidity)` (thermal_model.py:2244): cop = `marginal_cop("dhw", T)`; heat = min(cop·`heat_per_cop_kw`(P), cap(T)), floored at 0.
- *Cap*, a pure, vectorised `valve_store.py` helper: cap(T) = Q_full(T)·(ceiling − T)/offset_dhw, with Q_full(T) = cop·`heat_per_cop_kw`(p_dhw_max). This is a heat exchanger of UA = Q_full/offset: the charge slows above ceiling − offset and stops at the ceiling. With no ceiling, or offset_dhw < 0.5 K, cap = +∞ (no division, no taper; the tank clamps at min(`rating_max_temp`, ceiling) as before).
- *Inverse*: the power for a heat H at T is `power_for_heat_per_cop_kw`(min(H, cap(T))/cop): asking past the cap buys only the cap, so a plan cannot book a charge that ends short. At P = p_dhw_max this is revision 1's "electrical scaled by Q/Q_pump".
- Array sites (`dhw_charges.py`, the LP in `_plan_dhw_min_cost`) take the cop from `_dhw_cop_profile` (dhw_planner.py:1319, repointed to `marginal_cop`) and call the pure cap elementwise.
- `extend_dhw_temps` (thermal_model.py:3618) and the simulation step of `_clamp_dhw_to_capacity` (dhw_planner.py:1907) both call the forward `dhw_charge_kw`; the inline alias at :3634 and the product at :3643 are deleted. Then the published trajectory, every refresh (dhw_planner.py:2006, :2039, :2195; `simulate_dhw_only` at thermal_model.py:3587 and its callers dhw_planner.py:1598, optimizer.py:2022) and the plan step one function.
- The step's end temperature is clipped at the ceiling at both step sites.

**Which temperature metered `cop_scale` evidence is judged at.** Space: at the measured supply, `space_reference_cop` unchanged (flow_meter.py:343); the plan prices at buffer + offset_space, the learned median of (supply − buffer), so learner and plan divide by one law. Hot water (coordinator.py:5320) takes the space rule: observed and supply fresh, `compute_cop_dhw(outdoor, supply)` with supply as the third element; otherwise `marginal_cop("dhw", tank)` with the outlet it priced as the third element. accuracy.py:1485 re-prices at that stored known temperature, unchanged. Today a metered hot-water interval is judged at the tank, so `cop_scale` absorbs the offset the plan would then apply a second time.

**Space charging offset.** Learned only where `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY` and `CONF_BUFFER_TANK_TEMP_ENTITY` are both configured: the median of (supply − buffer) over space-charging intervals with the compressor running; where the return entity is configured, a sample is dropped unless supply > return. Below `FLOW_BIAS_MIN_SAMPLES` it is the 5 K prior. With no supply entity it is **0** (OD1, ruled). Clipped to [0, 15] K.

**Hot-water charging offset.** Learned where the supply entity and the hot-water tank entity are both configured: the median of (supply − tank) over the leg window `duty_switch` opens for `dhw_approach.Episode`, never from `dhw_heating_active`, which stays true during space heating (coordinator.py:3866). Where a ceiling is configured, samples with supply within 2 K of it are dropped. Clipped to [0, 25] K. **Default** 10 K for a separate tank with diverter and for a wood coil (the usual jacket/coil design approach at rated heat, the low end of the owner's measured 10-12 K, documented in `docs/configuration.md`); 5 K, the space prior, for a combi store, which the pump charges directly. The default applies below 5 samples where a supply entity exists, and where no supply entity exists **but a ceiling does** (setting a ceiling opts in to the taper). No supply entity and no ceiling: 0.

**Tank coupling (gap 1).** Acts only when tanks joined, inlet at the joining pipe, `two_tank_active` (valve_store.py:506) and pump running. Flux Q_x = phi·(Q_pump/s)·(T_buf + offset_space − T_wood), clipped at 0; s is offset_space, or 5 K where unlearned, never 0 while joined. Two clips: Q_x·dt ≤ C_eq·(T_out − T_wood), C_eq = C_buf·C_w/(C_buf + C_w); and Q_x keeps the wood tank below `WOOD_TANK_MAX_TEMP`. `_two_tank_rates` subtracts Q_x from the buffer and adds it to the wood tank; the term is **absent**, not + 0.0, when separate, and absent with the pump off. **phi** = (C_w·dT_wood/dt + q_wood_loss + wood_draw)/((Q_pump/s)·(T_out − T_wood)) on pump-on intervals with the detector idle, wood_draw the model's draw at the measured valve position (the expression `_two_tank_rates` uses); a windowed median clipped to [0, 1]; below 5 samples V_w/(V_w + V_buf).

**Wood provenance.** The step carries f, the wood tank's fire share: Q_x adds pump-origin energy, `ext` adds fire energy, draws and losses debit both pro rata. At runtime `external_heat.py` computes the pump-origin inflow with **the same `valve_store.py` coupling helper**, keeps the two accounts on `wood_energy_kwh` and books `free_heat_kw`·f. f is stored with the detector's state; a restart without it restores f = 1, today's booking. `simulate_wood_slots` (wood_fuel.py:449) and `night_advice` (:302) read the modelled f. Separate tanks: f ≡ 1, not applied.

```
setup tab -> apply_topology -> options{tanks joined, pump inlet} -> ThermalParameters -> _two_tank_rates(+Q_x)
supply,buffer,dhw tank,legs -> flow_lift offset & phi learners -> coordinator -> ThermalParameters
tank callers -> marginal_cop(store,T) -> valve_store outlet(T) -> compute_cop / compute_cop_dhw (known outlet)
dhw power<->heat (plan, clamp, refresh, LP, store program) -> dhw_charge_kw / inverse -> valve_store cap(T)
measured supply -> space_reference_cop / 5320 / lift_factor -> known outlet (no helper)
step f -> wood_fuel ; external_heat (valve_store coupling helper) -> wood_settlement
```

**Invariants.** Per step ΔE_buf + ΔE_wood = (Q_pump + ext − delivery − losses)·dt to 1e-6; 0 ≤ f ≤ 1; Q_x never reverses the tanks' temperature order; no known-temperature caller passes through the outlet helper; **no hot-water power↔heat conversion outside the forward/inverse pair and the pure cap**; the §8 null controls hold.

## 4. Alternatives, and why each lost

- **The offset inside `compute_cop_dhw` / `compute_cop`.** flow_meter.py:343, coordinator.py:1316 and :5320 would price at supply + offset.
- **A keyword for the temperature kind.** Its default silently mis-prices a missed caller; `marginal_cop` already names the kind.
- **The taper applied at each conversion site (revision 1).** It left the plan's step and its refresh as two copies of one arithmetic, which is how :3634 escaped; one forward function makes divergence unrepresentable.
- **A constant share Q_x = phi·Q_pump.** Heats a wood tank already above the outlet.
- **`flow_limit.high_limit` as the ceiling.** That is the space set-point limit, which a hot-water charge legitimately exceeds.
- **Plumbing in the options flow.** Refused by the owner ruling of 2026-12-15.

## 5. Sibling sites

Enumerator (word match: prints calls, bound aliases and callables passed as values):
`git grep -nwE "compute_cop|compute_cop_dhw|marginal_cop|_batch_cop|lift_factor|flow_lift_factor|_dhw_cop_profile|dhw_charge_kw|extend_dhw_temps|simulate_dhw_only|heat_per_cop_kw|power_for_heat_per_cop_kw|added_power_for_heat_per_cop_kw|delivered_heat_kw|dhw_power_thermal" -- 'custom_components/*.py'`.
Docstring, comment and import lines are not sites. Kinds: **T** tank COP via `marginal_cop`; **TT** hot-water power↔heat, through the §3 pair (and T); **S** space store conversion, COP through the helper, no taper; **O** known outlet, unchanged; **N** no store temperature (a building store, the curve or the nameplate), unchanged; **D** a definition.

| site | kind |
|---|---|
| thermal_model.py:3634, :3638, :3643 (`extend_dhw_temps`, alias and product; reached by :3607 `simulate_dhw_only`, dhw_planner.py:1598, :2006, :2039, :2195, optimizer.py:2022) | TT: forward `dhw_charge_kw` |
| thermal_model.py:2250-2251 (`dhw_charge_kw`), :2239 (combi), :4697 (batch step) | TT: the forward law itself |
| dhw_planner.py:1858, :1897, :1907 (`_clamp_dhw_to_capacity`) | TT: inverse at :1897, forward at :1907 |
| dhw_planner.py:455, :466 (baseline at setpoint) | TT (inverse) |
| dhw_planner.py:728, :734 (legionella) | TT (forward) |
| dhw_planner.py:1330 (`_dhw_cop_profile`), :1421, :1530 | T |
| dhw_planner.py:1461, :1524 (LP energy cap and power) | TT, cap elementwise |
| dhw_planner.py:1746, :1752; :1762, :1767 (`_repair_dhw_floor`) | TT (inverse); :1746 already `marginal_cop("dhw", temps[j])` |
| dhw_planner.py:2160, :2166, :2186 (requirement fill) | TT |
| dhw_charges.py:170 (COP table from the profile); :177, :188 | T; TT, cap elementwise |
| heat_price.py:72 (`dhw_cops`) | T, follows :1330 (r2-n2) |
| coordinator.py:4521-4522 (setpoint ranking) | T; outlet clipped at the ceiling by the helper |
| coordinator.py:5320 | O at supply, else T (§3) |
| accuracy.py:1485 | O (stored known temperature) |
| flow_meter.py:343 | O (measured supply) |
| coordinator.py:1316 (`lift_factor`) | O (measured supply) |
| thermal_model.py:3697, :3703; :3794, :3804 (scalar steps); :4369, :4476, :4541 (`_batch_cop`) | S |
| optimizer.py:1270 (`_reference_cop`), reached by :1195, :6499 | S |
| heat_price.py:50 (`space_cops`, flows from the plan) | S |
| optimizer.py:4023, :5397-5403, :6293-6296 (`marginal_cop("buffer", …)`, cap or trajectory temperature) | S, through `marginal_cop` with no edit (r2-n1) |
| optimizer.py:6387 (`marginal_cop(store, …)` over the tanks, `"dhw"` at the tank's cap or end) | T, no edit; a stored-kWh valuation, not a step charge, so no cap (r2-n1) |
| optimizer.py:981, :995 (`_settlement_schedule`'s steady thermostat COP, alias); :4019, :6350 (building-mass and space settlement at the nameplate) | N |
| wood_fuel.py:707 (`compute_cop` passed to `_cops`, outdoor only) | N |
| coordinator.py:1264, :5126, :9104-9105, :10799, :10848; sensor.py:708, :1772; sysid.py:304; accuracy.py:1487; flow_meter.py:342; thermal_model.py:4037; battery.py:391 | N |
| thermal_model.py:3150, :3267, :3276, :3288 (helper at :3316, :3322), :3327, :4287, :2569, :2584, :2633, :2649 | D (:3316/:3322 are the conversion site) |

Also covered: `git grep -n "_two_tank_rates\|two_tank_active(\|free_heat_kw\|wood_energy_kwh" -- custom_components/` for the coupling and booking sites, and `python3 -I tools/audit/enumerate.py d14-classes` on the new calls.

## 6. D12 matrix (`python3 -I tools/audit/enumerate.py d12-cells`; re-measure at the merge base)

| axis, level | behaviour | test |
|---|---|---|
| layout `no_valve`, `single_tank_valve`, `valve_upper_direct_slab` | no wood tank, no coupling; `apply_topology` refuses the joined answer | (g) |
| `two_tank_4way` × separate/joined × inlet buffer-bottom/joining pipe | Q_x only when joined with the inlet at the joining pipe; otherwise byte-identical | (a) |
| buffer small / absent | Q_x bounded by C_eq; absent, no coupling | (a) |
| secondary heat: none, wood + tank, wood coil, generic external heat, PV | f only with a wood tank; booking unchanged otherwise | (d) |
| fire on, or fading, while joined | ext and Q_x add; only the fire share is booked | (d) |
| `mixing_valve_mode` throttling / absent | absent: `compute_cop` ignores flow_temp, the offset has no effect | (b) |
| supply × return × flow meter, each present/absent (space) | supply absent: offset_space 0 (OD1), byte-identical; present: plan at buffer + offset, evidence at supply; return: sample bound; flow meter: measured heat replaces Q_pump in Q_x | (b), (f) |
| DHW none | no-op | (h) |
| DHW separate tank with diverter × supply absent/present × ceiling absent/present × setpoint below/above ceiling − offset | HW-N1/N2/N3 (§8); above the knee the charge slows, then stops, in the plan **and every refresh** | (c), (h) |
| DHW combi store (same 2×2×2) | as above, 5 K default | (h) |
| DHW wood coil (same 2×2×2) | as for a separate tank; only the pump's share is capped | (h) |
| emitters radiators/floor; zones one/two | coupling acts on the store; `two_tank_4way` needs two zones | (a) |
| control surface `operation_mode`, `valve_write_target`, `compressor_modulation`, `pump_duty_mode` | values only; observe and off write nothing new | (h) |
| cooling (summer_cool) | no offset learning, no coupling, no taper | (b) |

Not reached: `price_shape`, `grid_fee_mode`, the unit axes, `era`, `language`, the room-source slots; none reads an input this change touches.

## 7. Evidence plan, size, order

Failing tests first; each red at the head.
- **(a)** Joined, pump on, no fire: the wood tank warms, ΔE_total = pump heat − delivery − losses to 1e-6. Perturbation: drop Q_x.
- **(b)** The COP at a fixed buffer temperature falls as offset_space rises. Perturbation: price at the tank.
- **(c)** Jacket tank with a ceiling: the rise slows above ceiling − offset and stops at the ceiling. **Refresh leg (revision 2):** on the same fixture and a plan crossing the knee, `extend_dhw_temps` from a mid-horizon step k reproduces `_clamp_dhw_to_capacity`'s simulated temperatures for every step after k to 1e-9, and `simulate_dhw_only` from step 0 reproduces them all. **Inverse leg:** the power the inverse returns for a heat above cap(T) delivers exactly cap(T)·dt. Perturbations: no ceiling; restore the alias `compute_cop = self.compute_cop_dhw` and `cop * heat_per_cop[i]` at thermal_model.py:3634-3643 (the refresh rises at full heat past the knee, red); drop the min in the inverse.
- **(d)** Detector **fading**: the wood tank holds fire energy E_f, tanks joined, pump running, valve drawing wood-first, displacement making `free_heat_kw` equal the modelled draw. Booked wood with f < 1 is below f = 1, and Σ booked equals the fire-origin share of the draws to 1e-6. Perturbation: f = 1.
- **(e)** `tests/card.mjs`: change a setup-tab answer and save; the drawing and the service call change. Perturbation: no `apply_topology` call.
- **(f)** With a learned offset and measured supply S, `space_reference_cop` equals `compute_cop_dhw(S)` and the hot-water reference equals it at S. Perturbation: the offset inside `compute_cop_dhw`.
- **(g)** Python test on `handle_apply_topology`: both answers stored in the entry options, refused outside `two_tank_4way`.
- **(h)** HW-N1/N2/N3 (§8), plus one assertion (r2-n2): with offset_dhw > 0, `heat_price.dhw_cops` equals `marginal_cop("dhw", T)` at each step's tank temperature.
- **(i)** The phi estimator is unbiased on a wood-first fixture. Perturbation: drop wood_draw.
- **(j)** A restart without stored f books with f = 1.

**Before handoff (r2-n1)**, the fixer restates in the body, for each `marginal_cop` call that predates this change (dhw_planner.py:1746; optimizer.py:4023, :5397, :6293, :6387), that its `store_temp` is a tank temperature and not an outlet, so the offset is applied once; and re-runs §5's enumerator at the fix head, each printed code line in its table.

**Null controls.** §8 holds; `GOLDEN_MODE=drift` byte-identical with every new key absent; both claim files byte-identical; the separate-tanks fixture bit for bit the head's; carry 1: an install that never opens the editor keeps its options and drawing.

**Mutation targets.** Sign of Q_x at both rate sites; the C_eq clip; the inlet gate; the helper call in `marginal_cop` and in `_batch_cop`; the 0.5 K guard; the cap's clip and its min in the forward law; the min in the inverse; the `dhw_charge_kw` call in `extend_dhw_temps` and at dhw_planner.py:1907; the end-temperature clip at both step sites; the supply branch at coordinator.py:5320; the f debit; the wood_draw term in phi; the 2 K band; the 5-sample gate.

**Split.** Above one L, so three parts, all in the store-model seam, all after #4301:
- **P1, charging law** (gap 2, carry 0): thermal_model.py, valve_store.py, dhw_planner.py, dhw_charges.py, flow_lift.py, coordinator.py, const.py, config_flow.py.
- **P2, coupling and provenance**, after P1 (reads offset_space): thermal_model.py, valve_store.py, flow_lift.py, external_heat.py, wood_fuel.py, services.py, topology.py, const.py.
- **P3, setup-tab editor**, after P2: the card, `tests/card.mjs`, test (g).

Hot files: `thermal_model.py`, `valve_store.py`, `coordinator.py`, `dhw_planner.py`, `dhw_charges.py`. This group owes no carry; it receives carry 0 and carry 1. No pinned grader is known to register these keys, so no p1/p2 split for that reason. The words land in `docs/how-it-works.md` and `docs/configuration.md`.

## 8. Null controls

| control | configuration | identical |
|---|---|---|
| space null | no supply entity | whole plan (offset_space 0) |
| HW-N1 | no supply entity, no ceiling | whole plan: COP and charge (offset_dhw 0, cap +∞) |
| HW-N2 | ceiling configured, setpoint ≤ ceiling − offset_dhw | **charge only**: cap never binds; the COP moves to the outlet (OD2) |
| HW-N3 | supply entity configured, no ceiling | **charge only**: cap +∞; the COP moves to tank + offset (OD2) |

## Decisions for the owner

**Status: both ruled, not by this seat.** The orchestrator's inbox command on comms topic `r11-owner-two-tank-coupling-cop-rev2` (CMD 1, 2026-12-16), under mandate #3394 comment 7761231887 (scope all, 2026-12-16T06:14Z to 2027-01-15T06:14Z, posted on the owner's account): "RULING-DEFAULT (owner silent 5+ min, mandate 7761231887): OD1 = offset_space 0 with no supply entity (the brief's null control; no assumed spread). OD2 = HW-N2/HW-N3 hold the below-the-knee null control to the charge only, as designed." Each ruling equals the recommendation below. The design reviewer quotes this ruling on the verdict. A later ruling by the owner in person replaces it, and the one source row each names is the only change.

- **OD1 — space offset with no supply entity.** Gap 2 asks for "a documented default spread otherwise"; the brief's null control asks that an install "with no supply entity plans byte-identically". The two conflict on every throttled install without a supply entity. *Recommendation:* offset_space 0 with no supply entity, the documented 5 K only as the prior where a supply entity exists; the control is the brief's test, and the alternative moves every throttled install's goldens on an unmeasured number. If the owner rules for the default, one source row changes and those goldens move and are claimed.
- **OD2 — hot-water COP below the knee.** Carry 0 says an install with its setpoint below the knee "plans byte-identically" and also "the DHW COP priced at that outlet"; wherever offset_dhw > 0 both cannot hold. Options: (A) hold HW-N2/HW-N3 to the charge only, the hot-water COP at tank + offset wherever offset_dhw > 0; (B) price the hot-water COP at the outlet only where a ceiling is configured, keeping HW-N3 whole-plan identical. *Recommendation:* (A): gap 2's law already prices at tank + offset wherever a supply entity measures the offset, and under (B) the hot-water reference at coordinator.py:5320, judged at the supply, would see a plan priced at the tank, so the learned `cop_scale`, which `_cop_law` applies to space and hot water alike, would absorb the hot-water offset and carry it into every space price.
