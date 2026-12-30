patch ready

# patch-brc-dead-tests

`patch.diff` applies to 820242c65bb0f6e8631a0d9b985768e3d2442776 with `git apply`. Base for every comparison: a5b4956115a9. It touches `tests/` and `dev/audit/harnesses/` only.
No listed script ends in a traceback any more. Several checks are red, and they stay red on purpose: the product is what fails them.

## Findings on the product

**F1. A zone with a radiator and a floor circuit gets a wrong valve curve: the house settles up to 4.5 K too warm.**
`valve_store._straight_flows` weighs a zone through one conductance (`_flow_balance`, `_zone_balance`) and puts all of it in series with the slab. The radiator circuit does not pass the slab, so the curve comes out too hot. The base (`_held_flow`) took each circuit alone.
Oracle: the engine itself, tank held hot, constant weather, curve asked for 21.0 C, 600 h.

| house behind one valve | outdoor | base settles | head settles | base flow | head flow |
|---|---|---|---|---|---|
| one zone, radiator + floor | -15 | 21.00 | 25.48 | 26.54 | 31.75 |
| one zone, radiator + floor | -5 | 21.00 | 24.16 | 24.91 | 28.59 |
| two zones, both radiator + floor | -15 | 21.00 | 24.01 | 28.01 | 31.63 |
| two zones, floor / radiator + floor | -15 | 21.00 | 22.87 | 29.31 | 31.63 |

Null: every one-tank house with one circuit a zone settles at 21.00 on both trees, with equal flows.
Red: guard_pins `holds the house at the target, two circuits in a zone`.

**F2. With the slab fed around the valve, a bent (learned) radiator curve is ignored.**
`nzone_flow_set` skips `_bent_flows` when `slab_fed_direct` is set. Two radiator zones, evidence 1.0: base settles at 21.00 at -15 C and -5 C, head at 21.50 and 20.28. Null: the same house in the one-tank layout, 21.00 on both trees.
Red: guard_pins `asks one curve of a direct slab and a valved one, bent`.

**F3. The learned valve shift does nothing in a cold room with floor heating.**
`zone_physics._valved_flows` hands `shifted_flow_set` the heated nodes, which for a floor circuit is the slab, where the base handed it the rooms. Room 19 C, slab 23 C, 500 l tank at 55 C, shift +4 K, one quarter: the tank drops 3.70 K with and without the shift on the head; on the base 3.70 without and 5.71 with. The same in two zones (2.44 and 2.44; base 2.44 and 4.45). Null: radiators read alike on both trees (2.95 and 4.96).
Red: guard_pins `the learned curve shift opens the valve in a cold room only, floor heating`.

**F4. A two-zone house without a valve: the buffer tank no longer cools.**
`zone_physics._unvalved_flows` says the tank "only stands and cools" and returns it unchanged. 500 l from 45 C after 48 h: base 38.27 C, head 45.00 C. The reference thermostat still adds that loss (`_thermostat_demand`, 0.095 kW at 45 C), so the pump's reference pays for heat the model never loses. The first-law oracle reads a constant residual of 0.0575 kW, 2.76 kWh in two days, only for `2z_no_valve`.
Red, unchanged checks that pass on the base: features_model `first-law energy balance`, the physics oracles run by it, the 144 D12 rows. One zone without a valve keeps its tank on both trees.

**F5. A combi store's plan misses hot water while a plan without a miss exists, and the solve says `optimal`.**
Eight cells of 12 h at 0 C (200 l + 300 l, from 50 C). Breach cost: base 0.0 in all eight; head 2 130, 5 965, 7 134 and 19 974. Ceiling 23.0, prices (0.5, 1.5), no outlet limit: the requirement is 55.9 C at step 23 and the tank stands 0.85 K under it. The plan charges at step 15 and again at step 24, one step after the need. Full power on hot water clears it by 4.1 K (feasible).
With an outlet limit of 55 C the requirement itself is 55.0 C and full power reaches 54.9 C: 0.1 K cannot be had, yet the plan misses 1.24 K.
Red, kept word for word: features_plan `serves the hot water in every cell where a plan can`, the late-heat checks of 21.2 to 23.0 C and of 1000 l (their heat, objective and cost clauses hold, the miss clause fails).

**F6. Sixteen check functions of tests/guard_pins.py had been disconnected or deleted, so the script read green over them.**
Commit e9e40a3857 took the calls of `_r12_batch_e_*` out of `main()`; its message does not say so. Ten functions were left in the file and never reached, six of them raising when called; `_r12_batch_e_pins`, `_emitters_pins`, `_el_core_pins`, `_tighten_b_pins`, `_r12_batch_i2_r10_pins` and `_r12_i2_over_batche_pins` were gone. Most of them check things the new engine did not touch (topology, slab seed, away, emitter learner). All are back and called: 937 checks before, 1086 now. Not restored: `_r12_pr4952_zero_sites_pins`, dropped by name in 8b6d053ba3 as obsolete.

**F7. The combi rows of tests/generality_matrix.py planned no combi store.** They still set the old key, which `from_config` ignores: 0 of 28 rows had `one_store`; now 28 of 28.
Four of them then fail: buffer maximum 52 C, set-point 55 C, refused as `combi_store_max_below_dhw`, which the base does not do. **Question to the builder:** is that refusal meant for these rows? If yes, the rows are to change.

Small ones, no user effect found: `simulate_trajectory_with_dhw(end_state=)` stays empty when the tanks are uncoupled (no production caller); `direct_limits(house=)` is accepted and not read, and for a zone with two circuits its certificate looks at one mass (matters only under about 0.3 kWh/K); the `store_short` branch of `_lbfgsb_run` has no caller left.

## Checks rewritten

Every mutant was one edit in a copy of the product; "false" means that check alone read the mutated copy and failed. Line numbers are the head's.

### tests/guard_pins.py

Four helpers ask the new engine: `_engine_curve`, `_engine_delivery`, `_engine_unvalved`, `_engine_settles`.

| old call | truth | new check | mutant that makes it false |
|---|---|---|---|
| `two_zone_flow_set`, `valve_flow_set` | room heat lowers the curve; the curve holds the target | `nzone_flow_set`, and the house walked until it settles | valve_store:925 free heat 0; :837 weights by area |
| `_held_flow`, `valve_flow_set` (cap) | evidence raises the flow to 45 C with a floor behind the valve, else 55 C, never over the pump's outlet | exact 45, 55 and 40 C | :907 a direct slab counts; :909 outlet ignored |
| `valve_flow_set` on a direct slab | that slab is taken at the curve too | equal to the one-tank curve, straight and bent | red on the head for bent (F2) |
| `valve_two_zone_delivery`, `_batch` | a cold tank starves, a warm one serves; rows as alone | exact energy bound, exact conductance times excess, raw water past the valve | :1105, :1113, :1107 |
| `single_valve_rates`, `_coldest` | a shortfall is shared, counted down to the coldest node; the shift opens in a cold room only | exact shares; tank drop with and without shift | :1093 warmest node; zone_physics:300 shift off |
| `lift_delivery`, source | a source lifts only where the plant can | source above 0; four cases through the step | valve_store:1102; zone_physics:923 |
| `shared_heat`, `step_two_zone_excess`, `batch_excess` | heat over a circuit's limit is refused, never lost; nothing at the exact limit | `_unvalved_flows`: shares and refusals add to the pump's heat | zone_physics:272, :281, :286 |
| `_settled_two_zone` | circuits colder than their zone give nothing | `_settled_groups` | valve_store:991 |
| `step_legacy_two_zone` | no source booked without a lift | `step_implicit_nzone`, four cases | zone_physics:923 |
| `_thermostat_demand_single`, `_emitter_need` | the need at balance is the loss less the gains; none under a strong sun | `thermostat_demand_kw`, radiator, floor and both in one zone | zone_solver:516, :486 |
| `_substeps_and_loss` | a lighter zone needs more sub-steps | `nzone_substeps` beside a 2000 l tank | constant count |
| `end_state=` | the walk's end carries the upper slab | `WalkTrail` | zone_physics:609 |
| `direct_limits(house=)` | a light zone lowers the certificate | same, by the parameters | valve_store:242 |
| `kept_slabs` | which floor's slab the state keeps | `with_zone_temperatures` | upper slab dropped |
| `dhw_combi_tank_enabled=` | hot water into a shared store refuses a learning cycle | `one_store=` | emitter_learning:410 |
| two-tank wood draw | no draw from an empty wood tank | `nzone_valve_delivery` | valve_store:785 |

Removed: `less_heats`, `source_active` and three Newton constants: the functions are gone and nothing took their name; what they did is inside the checks above.
Two checks that were red for a wrong expectation, not for the product: a due cycle is held to the pump's outlet as well as the tank's maximum (52, not 54; tests/features_dhw.py states the rule), mutant: outlet ignored; and a valved tank given 4 kW was expected above 42.0 C though it gives 3.98 kW and loses 0.07 (41.974 on both trees, to the last printed digit), now the exact 4 kW x 0.25 h over the tank's capacity, mutant: zone_physics:307 charge x 0.9.

### tests/features_plan.py, plants.py, physics_metamorphic.py

| old call | truth | what was done | mutant |
|---|---|---|---|
| `_at_exo` (3311), `_COMBI_EXCHANGE_ROUNDS` | without the breach price the space plan of a two-tank store stands | plumbing dropped, check as it was | optimizer:640: delta 0.0 to 0.90 |
| `PlanLimits.beside` | hot water comes off the pump's limit and off a step's cap | drives `_space_scope` | optimizer:648: [5, 0, 1] to [5, 1.5, 1] |
| `_store_short` | kelvin under the requirement, no dead band | `owed_gaps(dead_band=0)` | dhw_planner:170: 1.02 to 1.0 |
| `_cbs_descent` | a steep price opens with a stride of 1 kW | kept, the branch is still there | optimizer:1390: 1.0 to 13.23 |
| `_hp_sim_cops` | the published COP is the simulator's | spies `compute_cop` | thermal_model:2798: 1.84 against 1.70 |
| `_combi_flux_exchange`, `combi_shortfall_steps`, `shortfall_price`, rows of `SwitchContext.combi` | the one-node store's flux exchange | removed: that store became two tanks on purpose (R12-OWNER-COMBI-LAYERED) | none |
| `combi_net_floored_kw` | a branch for negative flux | removed, nothing produces it | none |
| `_cr_fb`, `_cbs_loop` | unchanged | an argument and a stub field only | none run |

### tests/features_model.py, generality_matrix.py, harness_headers.py

| old | what was done | mutant |
|---|---|---|
| `coordinator._replay_step` (15852; not in the list) stopped the script | `thermal_learning.replay_step`, the function the coordinator calls | power scaled by the share below: 27.446 to 25.296 C |
| `dhw_combi_tank_enabled`, `DhwStore.combi`, `.limited` | `combi_store` with split volumes, `one_store` | old key back: 28 rows fail |
| exemption `thread_factor` for r10_combi_tank.py | removed, no longer needed (stricter) | the scan itself named it |

### dev/audit/harnesses

Mapped to the new code: `_floor_demand_at_target` (to `demand_terms`, equal to the base on 144 inputs), `combi_tank_active` (to `one_store`), the old key (to `combi_store` with the migration's volumes, also in disinfection_guarded_houses.json). Three importers beyond the list were repaired too.
Refuse with one line and code 2: r10_combi_tank.py `lp_flux`, `exchange`, `refused`, `split_attrs` and the last part of `equiv`; r11_honest_dhw_runs.py `combi`; the combi mutant of r10_duty_switch_price_section.py.
Still ending in an error: r10_combi_tank `legionella_eps`, r10_duty_switch `_ML_OFF`, learner_state_bits (all three also on the base); r11_nightly_cold_rank_p2 `combi` and r11_d0_combi_dhw_breach_price without arguments (`seen()` missing `first`; the call looks the same on the base, not run there).

## Runs, on the tree of the patch

`PYTHONPATH=tests/hastub`, Python 3.14.7, 4 cores, several scripts side by side.

| command | code | last line | on the head before the patch |
|---|---|---|---|
| tests/features_plan.py | 1 | 10 of 689 FEATURE CHECKS (PLAN SEAM) FAILED | AttributeError at 3311 |
| tests/features_model.py | 1 | 15 of 1180 FEATURE CHECKS (MODEL SEAM) FAILED | AttributeError at 15852 |
| tests/guard_pins.py | 1 | 3 of 1086 GUARD PIN CHECKS FAILED | 2 of 937 failed |
| tests/harness_headers.py | 1 | 1 of 120 HARNESS HEADER CHECKS FAILED | the same one |
| tests/structure.py | 0 | STRUCTURE RATCHET PASSED | the same |
| tests/closure.py no-copies | 0 | closure: no test file defines a symbol production also defines | the same |
| tests/physics_metamorphic.py | 1 | 1 of 38 PHYSICS METAMORPHIC ORACLES FAILED (F4) | the same one |
| tests/generality_matrix.py | 1 | RESULT ... rows=73 passed=73 failed=4 (F7) | not run |
| tests/generality_matrix.py --self-test | 0 | SELF-TEST passed (43 arms) | not run |

The FAIL lines are in `logs/`. The base's own features_model.py stops too, on `_oy_ev` (NameError), after six failures of its own; so for checks after that point there is no base reading.

## Red checks that were not diagnosed

They were not part of the dead calls; I neither changed nor explained them. A cause named here is a guess.

- features_plan: `two-tank arms ... byte-identical` (one arm runs where the check asks for two; the plans agree); `pays for the hold a combi store's cycle is credited on` (0 steps); `work is bounded` (14 104 tank steps against 10 000) and `reuse ... change the work alone`; `that house's hot water stays served` (2 653) and `a day whose every price is 0` (1 236 to 1 866), both perhaps F5; `a day of the reference from its held state` (0.092 and 0.467).
- features_model, pass on the base: `a lone step takes the ceiling's limits once` twice and `a step takes one COP` (the spies count 0; perhaps the prepared plant reads both itself, then the test is stale); `120 random houses step as they did` (11 differ, perhaps F4); `the state sysid starts from stands still` (0.0123 K, no valve); the reference thermostat with no valve and two radiator floors (0.045 K, perhaps F4) and with radiators beside floor heating in one zone (slab 0.97 K off, perhaps F1's reading of a zone as one circuit).
- features_model, no base reading: `reads the one slab a house may not have` (a like check fails on the base), #4929/#4930, the options census, the dhw_setpoint allowlist (`legionella_notices.py`, `published_plan.py`), `tank_levels covers all 4 combi answers`, and `a colder room ends every buffer colder` (its text differs on the base; both plants without a valve read 0.0, two zones is F4).
- harness_headers: dev/audit/rounds/round4/D6/claims says 59 selects, the head has 60. The file is outside this job and has to be recorded anew by the batch.

## Not run

- features.py, features_dhw.py, features_surface.py, entities.py, setup_outcomes.py (it uses generality_matrix.py's house builders), stress.py and the scoped gate.
- Mutants for the restored checks that were only copied back (the parts of the six functions with no engine call).
- Harnesses: `r12_slow_device_cycles.py` (its commits are not in the clone), `thermal_parity.py`, `r12_circulation_tank_stop.py` in full (time limit; its cases build), the solve modes that stop early as named above.
- Main has not been merged in; no pull request and no push to the frozen head.
