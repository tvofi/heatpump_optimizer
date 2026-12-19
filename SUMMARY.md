STATUS: FINAL
# D2 slice 1 of 3 — seat s1, step M1 (thermal model) — baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

## Items covered
Enumerator: `python3 tools/audit/enumerate.py d2-identities --cells` prints 587 lines. scopes.json D2 has seats s1, s2, s3; slice 1 owns index 0 (s1), which is step M1: the 227 lines starting `M1`.
**universe=227 examined=227 not_reached=0**

| identity | cells | held | violated (finding) |
|---|---|---|---|
| batch-parity | 7 | 7 | 0 |
| buffer-cap-rate | 5 | 5 | 0 |
| switch-back-slab | 15 | 9 | 6 (D2-k1-1: no_valve x3, valve_upper_direct_slab x3) |
| energy-conservation | 50 | 50 | 0 golden; operating point off the golden set -> D2-k1-2 |
| dt-invariance | 50 | 50 | 0 |
| power-monotone | 50 | 50 | 0 (the wood-tank inversion in 3 wood goldens is the documented mixing law: non-finding, plus a register lead) |
| store-bounds | 50 | 50 | 0 golden; operating-point sweeps -> D2-k1-3 (combi floor), D2-k1-4 (direct ceiling) |

## Findings: 4
- D2-k1-1 (low): an unobserved DHW run during switch-back is detected by a fixed 1 K probe rise; below that, the run's energy is replayed into the unsensed slab (heat_energy.py:72).
- D2-k1-2 (medium): apply_dhw_coil's unbooked wood-tank inlet clamp fabricates up to 0.95 kWh per step and overstates published DHW temperature by up to 2.73 K on small wood tanks with concentrated draws (thermal_model.py:4763-4765).
- D2-k1-3 (low): the combi store has no inlet/ambient floor under draws (thermal_model.py:4657/4692/3806 vs store_step :2207).
- D2-k1-4 (low): direct unvalved delivery has no supply-temperature ceiling; slab/room pass 55 C at sustained p_max (thermal_model.py:4062, :3845).

Each finding's harness was re-run by this seat, baseline and perturbed, and both readings reproduced. Harnesses are under `harnesses/`; they run from the baseline root as `dev/audit/rounds/round12/D2/s1/<file>` with PYTHONPATH=tests/hastub. Every run has thread_factor 1.000-1.003; all numbers are counts, energies or temperatures (load-immune).

DX0 (security/privacy) findings: 0.

## Coverage gaps
None among the 227 cells. Paths vacuous on the golden set, and covered only by operating-point sweeps: the combi store (no golden enables combi_tank_active), and the SecondSource / room_heat_kw / metered house-heat inputs (None in every golden; no executed number backs them; next round's lead). The switch-back-slab combi_tank axis is vacuous on no_valve (combi needs a throttling valve, thermal_model.py:316-321). slab_shunt resolves to single_tank_valve (thermal_model.py:1104-1119).

## Non-findings and leads per identity
### batch-parity (7/7 held) — `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/pc_batch_parity.py [--perturb]`
Bitwise (tol 0) simulate_trajectory_batch vs simulate_trajectory vs chained simulate_step; fields room, slab, upper, lower, buffer, wood, refused. One-ulp perturbation of _batch_cop/_valve_two_zone_batch q_rad gives 59k-374k mismatching cells (sensitivity control).
- space_only: 0 mismatches / 4144 rows (incl. 72 rows from production solves of goldens winter_single_no_dhw, winter_two_zone_no_dhw)
- dhw: 0 / 2452 (combi active, signed buffer_exo_kw; goldens winter_single_dhw, winter_two_zone_dhw, legionella_due)
- valve: 0 / 5944 (manual & smart_write, 35 L tank n_sub 9-35; valve goldens)
- wood: 0 / 2416 (two_tank_4way, wood above cap; wood goldens)
- coil: 0 / 652 (coil acts only in simulate_trajectory_with_dhw, which batch never calls; space physics unchanged)
- external_heat: 0 / 2992
- pv: 0 / 1840 (PV surplus enters only price; solar_radiation is the physics input)
### buffer-cap-rate (5/5 held) — `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/pc_buffer_cap.py [--perturb]`
- no_valve: snap 0, rate_viol 0 over 2816 steps; vacuous as clamp (cap only on throttled step, thermal_model.py:3885-3895)
- single_tank_valve: snap 0, rate_viol 0 over 9208 steps / 86756 sub-steps; perturbed (headroom max(0,.) removed) 6666 sub-step snaps, max 30 K
- slab_shunt: from_config drops 'slab_shunt' (thermal_model.py:1104-1119), resolves to single_tank_valve; snap 0; perturbed 1880
- two_tank_4way: snap 0 over 65024 sub-steps; perturbed 2136
- valve_upper_direct_slab: snap 0 over 7680 sub-steps; perturbed 586
### switch-back-slab (9/15 held, 6 violated -> D2-k1-1) — `pc_switch_back.py`
- single_tank_valve, slab_shunt, two_tank_4way x 3 combi kinds: all arms leak 0 (arm D 0/96)
- no_valve x3: combi axis vacuous (combi_tank_active needs a throttling valve, thermal_model.py:316-321); arms A/B/C/null 0, arm D = finding
- valve_upper_direct_slab x3: A/B/C/null 0, arm D = finding
### Leads from pc (outside cells / not findings)
- Detected-charge side: when probe rise >1 K, slab_space_split books served=False and drops post-switch-back space minutes; slab under-advances up to 1.30 K. Matches documented #3760 refusal (features_model.py asserts zero booking) — lead only.
- Same fixed-K unplanned_charge test gates coordinator._interval_measured_heat_kw (heat-loss learners receive undetected-run heat as space heat). Not measured (M5 territory).
- simulate_trajectory_batch clamps wood tank at WOOD_TANK_MAX_TEMP but returns no refused-wood-heat field (scalar books _step_wood_refused). Unverified whether any batch caller needs it.

### energy-conservation (50/50 golden cells held; 1 violation at an operating point off the golden set -> D2-k1-2) — `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/ec_energy.py`
RESULT ec_golden_held=50 violated=0 error=0, tol 1e-9 kWh, worst 4.628e-14 kWh (valve_storage_small_tank@50). The replayed published walk is bit-identical to OptimizationResult on all 50. Worst per scenario (kWh@step): winter_single_dhw 2.389e-14@19, winter_two_zone_dhw 1.716e-14@53, winter_single_no_dhw 2.465e-14@15, winter_two_zone_no_dhw 1.932e-14@58, summer_dhw_only 2.359e-14@76, shoulder 2.207e-14@36, shoulder_two_zone 1.844e-14@57, extreme_prices 2.389e-14@19, negative_prices 2.302e-14@88, flat_prices 2.520e-14@62, mild_windy_rain 2.563e-14@41, cool_rainy_summer 2.616e-14@24, legionella_due 2.515e-14@25, legionella_off 2.270e-14@56, legionella_due_low_setpoint 2.698e-14@25, dhw_schedule_off 2.707e-14@19, dhw_learned_windows 2.642e-14@61, dhw_cold_tank 2.367e-14@39, dhw_large_tank 2.870e-14@38, start_below_band 2.248e-14@70, start_above_band 2.409e-14@28, narrow_band 2.389e-14@19, wide_band 2.389e-14@19, horizon_48h 2.487e-14@127, horizon_6h 2.424e-14@15, capacity_tariff 2.385e-14@8, capacity_tariff_15min 2.470e-14@86, cycling_cost 2.394e-14@15, external_heat_active 2.380e-14@42, cop_scale_learned 2.554e-14@21, away_setback 2.354e-14@29, building_preset 3.588e-14@14, valve_storage 1.710e-14@67, valve_storage_low_target 2.087e-14@85, valve_storage_flat_prices 1.704e-14@61, valve_storage_small_tank 4.628e-14@50, valve_storage_smart_write 1.904e-14@81, wood_two_tank 1.754e-14@36, wood_two_tank_smart_write 1.577e-14@46, wood_coil 1.803e-14@79, valve_upper_direct_slab 1.732e-14@68, tariff_plus_two_zone 1.873e-14@14, everything_on 2.059e-14@75, peak_masked 2.389e-14@19, price_risk 2.389e-14@19, fuse_guard 2.415e-14@91, capacity_curve 2.259e-14@25, precip_snow 2.512e-14@66, confidence_margins 2.389e-14@19, direct_flow_carnot 2.267e-14@12.
Sensitivity: buffer_capacity x1.05 moves valve_storage to 1.397e-01 and wood_two_tank to 1.430e-01, while winter_single_no_dhw stays (null). DHW capacity x1.05 moves winter_single_dhw to 9.428e-02.
Extra sweep (`--no-golden --sweep`): 12 topologies x 6 initial states x 3 power arms x 2 dt = 288 points, 0 violated, max 1.183e-13 kWh. --perturb (two-zone buffer refusal left unbooked) gives 22 violated, up to 6.749 kWh.
Coverage gap (noted, not a cell): no golden scenario or sweep point exercises the SecondSource branch, room_heat_kw or metered house heat.
Lead: the combi store has no inlet/ambient floor under hot-water draws, while the separate tank does (store_step at thermal_model.py:2168 vs the combi branch in simulate_trajectory_with_dhw). Not measured here; passed on to store-bounds.

### dt-invariance (50/50 held) — `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/dt_dt_invariance.py [--perturb|--null]`
RESULT cells_violated=0 of cells_examined=50, over 600 operating points (12 golden steps per scenario x plan/off/nameplate arms, plus clamp arms). The integrator is explicit Euler, first order (thermal_model.py:3729, :3903, store_step :2168). Space stores are sub-divided for stability (:4200); the DHW store is not. Every clamp divides by dt and books what it refuses, so each is a rate clamp: :3891, valve_store.py:149, :3872, :2202, :2210, valve_store.py:104; the coil debit :4764 is dt-scaled. Measured order on the temperature stores is 0.95-1.01. The exceptions are pre-asymptotic (wood_two_tank_smart_write p=0.69 at errors <0.02 mK; valve_storage_small_tank stability-capped h_eff ~1/36 h, D=3.2 mK). Typical worst 1 h vs 4x15 min: zones 0.15-0.37 K; valve buffer -0.98 K; valve_upper_direct_slab buffer -2.71 K; wood -0.89 K; dhw +2.75 K (dhw_cold_tank, e(1/64 h)=0.069 K). All decay at first order. The scalar loop, the with_dhw walk, batch and dhw_only agree. Verdict rule: in the harness header. Sensitivity: --perturb (an un-scaled +0.01 K per call) gives cells_violated=50; --null (0.01*dt) gives 0. Combi and SecondSource paths are vacuous on the goldens.
### Leads from dt
- DHW charge COP is evaluated at the start-of-step tank temperature: the largest first-order constants in the model. At dt=0.25 h the published DHW runs ~1.1 K ahead during a cold-tank nameplate charge (dhw_cold_tank), and refused DHW heat near the rating is over-booked by ~0.84 kWh/h (negative_prices k=80). A midpoint COP or DHW sub-division would shrink both; owner step M2/M3, cost/accuracy check.
- away.py:295 recovery-hours loop and the coordinator learner replays (coordinator.py:1037, sysid.py:299) call simulate_step with dt != 0.25 h; the first-order error (~0.2 K per hour-step on room/slab at nameplate) applies there. D17/M5, not measured.

### power-monotone (50/50 examined; held on every store except the wood tank in 3 wood scenarios, which is the mixing law) — `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_power_monotone.py [--perturb]`
- 47 scenarios: 0 violations at 1e-12 K over 57,203 perturbation cases (space, DHW and external heat raised per step and globally by +1e-4 kW, +0.5 kW and to p_max, at plan/zero/0.5*p_max bases, plus an above-nameplate arm). Stores room, slab, upper, lower, buffer, dhw. Worst diff -4.3e-14 K (shoulder_two_zone; last-ulp on the unvalved two-zone buffer). The --perturb self-test (non-monotone heat_per_cop_kw) gives 7 violations, min -0.112 K.
- wood_two_tank, wood_two_tank_smart_write, wood_coil: room/slab/upper/lower/buffer/dhw 0 violations. The wood tank inverts in 168/843, 492/870 and 257/1305 cases (worst -3.35 K); 397 of 398 are in wood_share region 2, where the mixing law f_w=(T_hp-T_flow)/(T_hp-T_wood) (thermal_model.py:2780) draws more wood water to temper a hotter HP tank. This is consistent with mixing physics, so it is a non-finding (`mb_wood_valve.py [--perturb]`: an HP-blind wood_share gives 31). Combined two-tank stored heat fell in 2/1254 cases, by at most 8.8e-5 kWh.
### store-bounds (50/50 golden cells held) — `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_store_bounds.py [--perturb]`
0 violations on all 50 recorded fixtures and all 50 fresh solves; 0 non-finite values. Bounds, tol 1e-9 K: zones >= min(initial, min outdoor); buffer >= min(initial, buffer_room, min outdoor, coldest zone); valved buffer <= max(initial, buffer_max_temp); dhw in [min(initial, inlet, tank_room), max(initial, rating_max)]; wood in [.., max(initial, 95)]; valved zones <= max tank; unvalved zones <= configured_flow_heat_c. The --perturb self-test (store_step rating removed) raises the sweep count from 24 to 634. Operating-point sweep findings: D2-k1-3 (combi floor) and D2-k1-4 (direct ceiling).
### Leads from mb
- identities.json power-monotone: for topologies where a store acts as mixing water, the identity should name the summed stored heat; as worded, it flags the documented valve law.
- D16/D2: the valved HP tank is charged to 60.37 C (wood_two_tank), above pump_arbiter.FLOW_HEAT_C = 55 C; the model's cap is buffer_max_temp = 70. Worth checking actuator deliverability on a water-unit valved install.
