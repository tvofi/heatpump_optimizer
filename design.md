# R11-OWNER-TWO-TANK-COUPLING-COP: one charging law at the pump outlet, and a pipe coupling between the tanks (architect note, revision 1)

**SHAs.** Dispatched at base d27913bde5f6243870d2ca7b193491a7fdea83fc. The code is read at predecessor R11-OUTSIDE-WOOD-MASONRY-HEATER's handoff head **8d09215b4e** (PR #4301, open, unmerged). Revision 0 read 63334a5d6b. Since then #4301's head moved by "ci: pin killed mutants". Of the files this note cites, only `coordinator.py` moved, by one line. Every `path:line` below is read at 8d09215b4e. Neither the base nor origin/main b07ba1e0a4 is an ancestor of that head. Before dispatch, the fixer re-reads #4301's merged diff (designer.md step 9). #4301 adds a room heat term to the free-heat lines of `valve_store.py` and to the rate sites of `thermal_model.py`; the terms in this note sit beside those, not inside them.

**Evidence.** There is no finder harness: this is an owner report. The owner order of 2026-12-15 is quoted in the brief:
- With no fire, the wood tank rose 0.63 K/h against the buffer's 2.18 K/h while the pump heated.
- With the pump off, both tanks fell 1.5-1.8 K/h.
- The pump outlet ran a median +4.1 K above the tank.
- The jacket tank's charge rate fell from 60 to 1.5 K/h across 30-55 C, with the outlet capped at 61-62 C.

The out-of-tree file is the one the roster's architect note names (Gap 3). Every fixture is synthetic.

## 0. Revision 1: answers to verdict df093573d9

| verdict item | answer | where |
|---|---|---|
| 1. `compute_cop_dhw` is both the tank law and the known-temperature law | `compute_cop` and `compute_cop_dhw` keep their code and one meaning: the law at a **known water temperature at the pump outlet**. The tank-to-outlet step lives in one `valve_store.py` helper. It is applied only in `marginal_cop`, which becomes the one tank entry point. Every caller is enumerated and marked tank or outlet. Metered evidence is judged at the measured supply. | §3, §5 |
| 2. test (d) is mutation-vacuous because the detector is idle | Test (d) now uses a fixture where the detector is **fading**: the fire has ended, the tanks are joined and the pump runs. f < 1 books less than f = 1. Booked wood equals the fire-origin draw to 1e-6. | §7 (d) |
| 3. hot-water offset with no supply entity, the zero guard, and the null control | The default (10 K) and its source are named. An offset below 0.5 K means no taper. Three hot-water null controls are stated, each saying whether it is COP-identical or charge-only. Matrix rows are added. | §3, §6, §8 |
| r1-n1 the phi estimator leaves out the wood draw | The valve's wood draw is added to the numerator. | §3 |
| r1-n2 one coupling copy; restart | `external_heat.py` calls the same helper. f is stored beside the detector's state and restarts at 1. | §3 |
| r1-n3 Python test for `apply_topology`; editor null control | Test (g) is added; the editor null control is stated. | §7 |
| r1-n4 name clash with `dhw_approach.py` (minutes) | The temperature term is renamed the **charging offset** (K) in code and payload. "Approach" is not used for it. | throughout |
| decision routed to the owner | It is held as OD1 in §8. A second one, OD2, is added. **No fixer dispatches before the owner rules on both.** | §8 |

## 1. What holds at the head

- `_two_tank_rates` (thermal_model.py:2503) gives pump heat to the buffer only. Without a fire, the wood tank can only cool. It has two rate callers: the scalar step at :3874 and the batch twin at :4502.
- The space COP of a throttled plant passes the buffer temperature as `flow_temp` (thermal_model.py:3800, :3703; batch `_batch_cop` at :4482 and :4547).
- `marginal_cop` (:3294) prices a store, and its docstring says so ("The COP at which one more kWh actually enters a given store"). Today it hands the store temperature straight to `compute_cop` or `compute_cop_dhw`.
- `lift_factor` (:3273) serves the health watch, which divides at the measured supply (coordinator.py:1316, `_flow_bias.last_supply_c`). `last_supply_c` is refreshed every cycle in any duty, and is None when stale (flow_lift.py:178).
- Hot water:
  - `dhw_charge_kw` (thermal_model.py:2245) prices `compute_cop_dhw(outdoor, temp)` at full pump heat.
  - `dhw_planner.py` re-prices the same tank in its own loops (§5).
  - Nothing models a pump outlet limit.
- Wood booking: `free_heat_kw` (external_heat.py:445) is the valve displacement times space demand while the detector is active or fading. It is zero when the detector is idle. Any heat in the wood tank is booked as wood.
- `apply_topology` (services.py:1127) stores the layout and box positions in the entry options. Nothing stores how the tanks are joined.

## 2. Owning seam

The owner is the **store model**:
- `thermal_model.py`: the rates, the COP law and the hot-water charge.
- `valve_store.py`: the pure helpers. These are the coupling flux and the charging-outlet law.

These modules only call it:
- `flow_lift.py`: pure learners for the two charging offsets and for phi, beside `FlowCurveBias`.
- `coordinator.py`: feeds the learners and sets `ThermalParameters`.
- `external_heat.py`: books the fire share, through the `valve_store.py` coupling helper.
- `dhw_planner.py`: tank-kind callers, repointed to `marginal_cop`.
- `services.py`, `topology.py`: store the plumbing answers.
- The card: edits them.

The plumbing answers have one stored copy: the entry options `apply_topology` writes, read through `ThermalParameters` as `topology_layout_override` is (thermal_model.py:371). No concern needs two owners.

## 3. Shape

**Plumbing answers.** These are new option keys, named in prose because they are not in the tree yet:
- *tanks joined*: separate, or top-and-bottom pipes.
- *pump inlet*: buffer bottom, or the bottom joining pipe.

Both are offered only for `two_tank_4way`. `handle_apply_topology` refuses them for any other layout. A missing key reads as separate, which is today's model. The hot-water kind reuses `CONF_DHW_COMBI_TANK_ENABLED` and `CONF_DHW_WOOD_COIL_ENABLED`. The *pump maximum outlet temperature* (°C, the ceiling) is a machine rating, so it goes on the options flow's heat-pump step. If it is absent, there is no ceiling.

**One law, two temperature kinds (item 1).**
- `compute_cop(flow_temp=…)` and `compute_cop_dhw(…, dhw_temp)` stay byte-for-byte as they are. Both mean the COP at a **known outlet water temperature**.
- The charging-outlet helper in `valve_store.py` computes the outlet from the store:

  outlet = min(store + offset, ceiling), for offset ≥ 0.5 K
  outlet = store, otherwise

  The ceiling applies only where it is configured. None passes through as None.
- `marginal_cop(store, store_temp)` is the **only** place that applies the helper, for `"buffer"` (offset_space) and `"dhw"` (offset_dhw). Every tank-kind caller in §5 is repointed to `marginal_cop`.
- `_batch_cop` applies the same helper to its T_buf input. Its bitwise parity with the scalar step is pinned by a scalar-versus-batch parity check. The fixer names the existing check, or adds one if none covers `_batch_cop`.
- A known-temperature caller never passes through the helper, so the lift is priced once.

**Which temperature metered `cop_scale` evidence is judged at, after the change:**
- **Space**: at the measured supply. `space_reference_cop` is unchanged (flow_meter.py:343). The plan prices at buffer + offset_space, and offset_space is the learned median of (supply − buffer). So the plan and the learner divide by one law, `compute_cop` / `compute_cop_dhw` at an outlet temperature: the learner at the measured outlet, the plan at its prediction of it.
- **Hot water** (coordinator.py:5321) changes to the space rule:
  - Observed and supply fresh: `compute_cop_dhw(outdoor, supply)`, with supply as the third element.
  - Otherwise: `marginal_cop("dhw", tank)`, with the outlet it priced as the third element.

  `accuracy.py:1485` re-prices at that stored third element. That is a known temperature, so its code is unchanged.
- Today a metered hot-water interval is judged at the tank. That lets `cop_scale` absorb the offset, which the plan would then apply a second time.

**Space charging offset.**
- It is learned only where `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY` and `CONF_BUFFER_TANK_TEMP_ENTITY` are both configured.
- A sample is the median of (supply − buffer) over space-charging intervals while the compressor runs.
- Where the return entity is configured, a sample is dropped unless supply > return.
- Below 5 samples (`FLOW_BIAS_MIN_SAMPLES`) the offset is the 5 K prior.
- With no supply entity the offset is **0**. This is subject to OD1.
- Clipped to [0, 15] K.

**Hot-water charging offset (item 3).**
- **Learned** where the supply entity and the hot-water tank entity are both configured: the median of (supply − tank) over the leg window `duty_switch` opens for `dhw_approach.Episode`. It is never read from `dhw_heating_active`, which stays true during space heating (coordinator.py:3866). Where a ceiling is configured, samples with supply within 2 K of it are dropped. Clipped to [0, 25] K.
- **Default 10 K**, by kind:
  - separate tank with diverter, and wood coil: 10 K;
  - combi store: 5 K, the space prior, because the pump charges the store water directly.

  The 10 K is the usual design approach of a heat-pump cylinder's jacket or coil at rated heat. It is also the low end of the owner's measured 10-12 K. It is documented in `docs/configuration.md`.

  The default is used:
  - below 5 samples, where the supply entity is configured;
  - where no supply entity is configured **but a ceiling is**, because the owner who sets a ceiling is opting in to the taper.
- **No supply entity and no ceiling**: 0.

**Hot-water taper (carry 0).**
- It is evaluated only where a ceiling is configured and offset_dhw ≥ 0.5 K.
- Q = clip(Q_pump × (ceiling − T_tank) / offset_dhw, 0, Q_pump). This is a heat exchanger of UA = Q_pump / offset. The charge slows above ceiling − offset and stops at the ceiling.
- The step's end temperature is also clipped at the ceiling.
- With an offset below 0.5 K there is no division and no taper. The tank only clamps at min(`rating_max_temp`, ceiling).
- Electrical power is scaled by Q / Q_pump, and the COP is priced at the outlet.
- It applies at every site that turns pump power into hot-water heat (§5).

**Tank coupling (gap 1).**
- It acts only when all of these hold: tanks joined, the inlet at the joining pipe, `two_tank_active` (valve_store.py:506), and the pump running.
- The flux is Q_x = phi × (Q_pump / s) × (T_buf + offset_space − T_wood), clipped at 0. Here s is offset_space, or 5 K where unlearned, and is never 0 while joined.
- Two clips: Q_x × dt ≤ C_eq × (T_out − T_wood), where C_eq = C_buf·C_w / (C_buf + C_w); and Q_x keeps the wood tank below `WOOD_TANK_MAX_TEMP`.
- `_two_tank_rates` subtracts Q_x from the buffer and adds it to the wood tank. The term is **absent**, not + 0.0, when the tanks are separate. With the pump off there is no term.
- **phi (r1-n1)**: phi = (C_w·dT_wood/dt + q_wood_loss + wood_draw) / ((Q_pump/s)·(T_out − T_wood)). It is computed on pump-on intervals with the detector idle, where wood_draw is the model's draw at the measured valve position (the expression `_two_tank_rates` uses). It is a windowed median, clipped to [0, 1]. Below 5 samples it is V_w / (V_w + V_buf).

**Wood provenance (r1-n2).**
- The step carries f, the wood tank's fire share:
  - Q_x adds pump-origin energy;
  - `ext` adds fire energy;
  - draws and losses debit both pro rata.
- At runtime, `external_heat.py` computes the pump-origin inflow with **the same `valve_store.py` coupling helper**, never a second Q_x. It keeps the two accounts on `wood_energy_kwh` and books `free_heat_kw` × f.
- f is stored with the detector's state. A restart without it restores f = 1, which is today's booking.
- `simulate_wood_slots` (wood_fuel.py:449) and `night_advice` (:302) read the modelled f.
- Where the tanks are separate, f ≡ 1 and is not applied.

```
setup tab -> apply_topology -> options{tanks joined, pump inlet} -> ThermalParameters -> _two_tank_rates(+Q_x)
supply,buffer,dhw tank,legs -> flow_lift offset & phi learners -> coordinator -> ThermalParameters
tank callers -> marginal_cop(store,T) -> valve_store outlet(T) -> compute_cop / compute_cop_dhw (known outlet)
measured supply -> space_reference_cop / 5321 / lift_factor -> compute_cop_dhw / lift at supply (no helper)
step f -> wood_fuel ; external_heat (valve_store coupling helper) -> wood_settlement
```

**Invariants.**
- Per step, ΔE_buf + ΔE_wood = (Q_pump + ext − delivery − losses)·dt, to 1e-6.
- 0 ≤ f ≤ 1.
- Q_x never reverses the order of the tank temperatures.
- No known-temperature caller passes through the outlet helper.
- The §8 null controls hold.

## 4. Alternatives, and why each lost

- **The offset inside `compute_cop_dhw` / `compute_cop`.** Lost because flow_meter.py:343, coordinator.py:1316 and :5321 would price at supply + offset (verdict item 1).
- **A keyword argument for the temperature kind.** Lost because the default would silently mis-price a missed caller in one direction or the other. `marginal_cop` already names the tank kind.
- **A constant share Q_x = phi·Q_pump.** Lost because it heats a wood tank that is already above the outlet.
- **Reusing `flow_limit.high_limit` as the ceiling.** Lost because that is the space set-point limit, which a hot-water charge legitimately exceeds.
- **Plumbing in the options flow.** Refused by the owner ruling of 2026-12-15.

## 5. Sibling sites

`git grep -n "compute_cop_dhw(" -- custom_components/` prints 12 lines. Each is marked T (tank kind: repointed to `marginal_cop`, and taper where it turns power into heat) or O (known outlet: unchanged):

| site | kind |
|---|---|
| coordinator.py:4522 (setpoint ranking at t) | T |
| coordinator.py:5321 (hot-water reference) | O: supply, else `marginal_cop` (§3) |
| accuracy.py:1485 (residual at the stored third element) | O |
| dhw_planner.py:455 (baseline at setpoint) | T |
| dhw_planner.py:728 (legionella need) | T, with taper |
| dhw_planner.py:1330 (per-step COP over the tank trajectory) | T |
| dhw_planner.py:1762 (top-up room bound) | T, with taper |
| dhw_planner.py:1858 (simulation step) | T, with taper |
| dhw_planner.py:2160 (requirement fill) | T, with taper |
| flow_meter.py:343 (`space_reference_cop`, measured supply) | O |
| thermal_model.py:2250 (`dhw_charge_kw`) | T, with taper |
| thermal_model.py:3322 (`marginal_cop`) | the conversion site |
| thermal_model.py:3333 | the definition |

`git grep -n "flow_temp=\|lift_factor(\|_batch_cop(" -- custom_components/`:
- **T**: thermal_model.py:3703, :3800, :3329, :4482, :4547 (T_buf through the helper); heat_price.py:50; optimizer.py:1270.
- **O**: coordinator.py:1316.

Also covered:
- `git grep -n "_two_tank_rates\|two_tank_active(\|free_heat_kw\|wood_energy_kwh" -- custom_components/`, for the coupling and booking sites.
- `python3 -I tools/audit/enumerate.py d14-classes` on the new calls.

## 6. D12 matrix (`python3 -I tools/audit/enumerate.py d12-cells`; re-measure at the merge base)

| axis, level | behaviour | test |
|---|---|---|
| layout `no_valve`, `single_tank_valve`, `valve_upper_direct_slab` | no wood tank, so no coupling; `apply_topology` refuses the joined answer | features.py (g) |
| `two_tank_4way` × separate/joined × inlet buffer-bottom/joining pipe | Q_x only when joined with the inlet at the joining pipe; otherwise byte-identical | features_model.py (a) |
| buffer small / absent | Q_x bounded by C_eq; absent means no coupling | features_model.py |
| secondary heat: none, wood + tank, wood coil, generic external heat, PV | f only with a wood tank; booking unchanged otherwise | features_inputs.py (d) |
| fire on, or fading, while joined | ext and Q_x add; only the fire share is booked | features_inputs.py (d) |
| `mixing_valve_mode` throttling / absent | absent: compute_cop ignores flow_temp, so the offset has no effect | features.py (b) |
| supply present/absent × return present/absent × flow meter present/absent (space) | supply absent: offset_space 0 (OD1), byte-identical. Present: the plan prices at buffer + offset and the evidence is judged at the supply. Return: sample bound. Flow meter: measured heat replaces Q_pump in Q_x. | features.py (b), (f) |
| DHW none | no-op | features_plan.py (h) |
| DHW separate tank with diverter × supply absent/present × ceiling absent/present × setpoint below/above ceiling − offset | HW-N1/N2/N3 as §8; above the knee: slows, then stops | features_plan.py (c), (h) |
| DHW combi store (same 2×2×2) | as above, with a 5 K default | features_plan.py (h) |
| DHW wood coil (same 2×2×2) | as for a separate tank; only the pump's share is capped | features_plan.py (h) |
| emitters radiators/floor; zones one/two | the coupling acts on the store; `two_tank_4way` needs two zones | features_model.py |
| control surface `operation_mode`, `valve_write_target`, `compressor_modulation`, `pump_duty_mode` | values only; observe and off write nothing new | features_plan.py |
| cooling (summer_cool) | no offset learning, no coupling, no taper | features_inputs.py |

Not reached: `price_shape`, `grid_fee_mode`, the unit axes, `era`, `language`, and the room-source slots. None of them reads an input this change touches.

## 7. Evidence plan, size, order

Failing tests first; each is red at the head.
- **(a)** Joined, pump on, no fire: the wood tank warms, and ΔE_total equals pump heat − delivery − losses to 1e-6. Perturbation: drop Q_x.
- **(b)** The COP at a fixed buffer temperature falls as offset_space rises. Perturbation: price at the tank.
- **(c)** Jacket tank with a ceiling: the rise slows above ceiling − offset and stops at the ceiling. Perturbation: no ceiling.
- **(d)** The detector is **fading**: the fire has ended and the wood tank holds fire energy E_f. The tanks are joined, the pump runs, and the valve draws wood-first. The fixture's displacement makes `free_heat_kw` equal the modelled wood draw at each step. Two checks: booked wood with f < 1 is less than with f = 1, and Σ booked equals the fire-origin share of the draws to 1e-6. Perturbation: f = 1.
- **(e)** In `tests/card.mjs`: change a setup-tab answer and save, and the drawing and the service call change. Perturbation: no `apply_topology` call.
- **(f)** With a learned offset and a measured supply S: `space_reference_cop` equals `compute_cop_dhw(S)`, and the hot-water reference equals it at S. Perturbation: the offset placed inside `compute_cop_dhw`.
- **(g)** A Python test on `handle_apply_topology`: the two answers are stored in the entry options, and refused outside `two_tank_4way`.
- **(h)** HW-N1/N2/N3 (§8).
- **(i)** The phi estimator is unbiased on a fixture that draws wood-first. Perturbation: drop wood_draw.
- **(j)** A restart without stored f books with f = 1.

Null controls:
- §8 holds.
- `GOLDEN_MODE=drift` is byte-identical with every new key absent.
- Both claim files are byte-identical.
- The separate-tanks fixture is bit for bit the head's.
- Carry 1: an install that never opens the editor keeps its options and drawing.

Mutation targets:
- The sign of Q_x at both rate sites; the C_eq clip; the inlet gate.
- The helper call in `marginal_cop` and in `_batch_cop`; the 0.5 K guard.
- The taper's clip; the electrical scale.
- The supply branch at 5321.
- The f debit; the wood_draw term in phi.
- The 2 K band; the 5-sample gate.

**Split.** It is above one L, so three parts, all in the store-model seam:
- **P1, charging law** (gap 2 and carry 0): thermal_model.py, valve_store.py, dhw_planner.py, flow_lift.py, coordinator.py, const.py, config_flow.py.
- **P2, coupling and provenance**: thermal_model.py, valve_store.py, flow_lift.py, external_heat.py, wood_fuel.py, services.py, topology.py, const.py. It goes after P1, because it reads offset_space.
- **P3, setup-tab editor**: the card, `tests/card.mjs` and test (g). It goes after P2.

All three go after #4301. Hot files: `thermal_model.py`, `valve_store.py`, `coordinator.py`, `dhw_planner.py`. This group owes no carry. It receives carry 0 and carry 1, and answers verdict items r1-n1 to r1-n4 above. No pinned grader is known to register these keys, so there is no p1/p2 split. The words land in `docs/how-it-works.md` and `docs/configuration.md`.

## 8. Null controls, and decisions for the owner

| control | configuration | identical |
|---|---|---|
| space null | no supply entity | whole plan (offset_space 0) |
| HW-N1 | no supply entity, no ceiling | whole plan: COP and charge (offset_dhw 0, no taper) |
| HW-N2 | ceiling configured, setpoint ≤ ceiling − offset_dhw | **charge only**: heat per step is Q_pump; the COP moves to the outlet |
| HW-N3 | supply entity configured, no ceiling | **charge only**: no taper; the COP moves to tank + offset |

- **OD1** (routed by the verdict). Gap 2 asks for "a documented default spread otherwise". The null control asks that an install "with no supply entity plans byte-identically". This note applies the null control: offset_space is 0 with no supply entity, and 5 K only as a prior where a supply entity exists. If the owner rules for the default instead, only that one source row changes, and every throttled install's goldens move and are claimed.
- **OD2.** Carry 0 says an install with its setpoint below the knee "plans byte-identically". It also says "the DHW COP priced at that outlet". These conflict wherever offset_dhw > 0. This note holds that control to the charge only (HW-N2, HW-N3). The alternative is to price the hot-water COP at the outlet only where a ceiling is configured, which keeps HW-N3 whole-plan identical.

Pending owner confirmation for both. The fixer does not dispatch until the owner rules.
