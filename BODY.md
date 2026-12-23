One owner per physical law in the plant model (`R12-SEAM-plant-laws`), built to the approved note `design/R12-SEAM-plant-laws` 781b4e5dc1. Heat at a draw, its inverse, the part-load level, the supply ceiling, the combi and coil floors, the Carnot bound and three duplicated terms each have one spelling, read by the scalar steps, the batch, the planner, the published prices and the experiment.

- #4651, #4706, #4656: `cop_law.derated_cop` floors the derated COP at 1.0; `delivered_heat_kw` and `power_for_heat_per_cop_kw` are the forward law and its inverse everywhere, floored alike. The factor is read at the compressor's level: both walks pass it, and `WeatherSeries.dhw_power_kw` carries the hot-water draw into the space solve and into the buffer-cap repair, which inverts for one leg beside the other.
- #4706, the experiment: `HousePlant.pump` carries the band and derate, so the bookings, the sizer, the probe's top heat and the adoptability check use the delivered heat, and `_valve_drive` replays a booking as the draw that ran.
- #4650: an unvalved circuit takes at most `min(ua, C/dt) * (ceiling - T)`, the valved branch's law at the hottest flow. The excess comes off the pump's heat, the circuit and the balance, and is booked as refused.
- #4649: a combi's net draw is held at each stability sub-step, scalar and batch, to what the store has above min(inlet, ambient).
- #4648: a coil debit is held to the wood tank's heat above inlet, on the walk and in the planner's credit; the rest stays on the draw.
- #4652: a map cell above the Carnot COP is refused, with its own message in all six languages.
- #4693, #4549, #4695: `buffer_loss_kw`, `floor_weighted_room`, `_single_zone_rates`, `battery._soc`, `entity.KeyedHeatPumpOptimizerEntity` (the note's `KeyedEntity`, named so the round instruments that count the base's users keep counting it), `optimizer._capped_value`, `wood_fuel._no_advice`.
- #4729: production was right and unpinned; the check is added.

Closes #4549
Closes #4648
Closes #4649
Closes #4650
Closes #4651
Closes #4652
Closes #4656
Closes #4693
Closes #4695
Closes #4706
Closes #4729
Closes #4769

Behaviour per setup. In every row, with no derate and below every bound, the floats are main's.

| setup | what differs | cell |
|---|---|---|
| no hot water | ceiling if unvalved; floor and inverse with a derate | `4769 sweep`, hot water `none` |
| one zone, unvalved | slab held at the ceiling | `unvalved direct plant caps slab ... (two_zone=False)` |
| several zones, unvalved | upper floor and slab each held by their own share | the same check, `two_zone=True` |
| valved | ceiling not reached: the tank bounds the flow | `4769 sweep`, valve `manual` |
| combi tank | draw held at the floor; charge derated at both legs' level | `a combi's net draw is held at each stability sub-step`, one and two zones |
| separate tanks | two-leg steps derated at the combined level | `the space solve's simulations derate at space + hot water` |
| wood tank with coil | relief and debit bounded, plan and walk | `the planner's coil credit is the walk's own` |
| hybrid source | pump heat compared at the combined level | `D12 P5 DHW axis` and `tests/wood_advisor.py` |

A stored map that holds a super-Carnot cell falls back to the modelled curve, as any refused map does, until the cell is corrected.

## For the owner: the solver work the supply ceiling costs

The ceiling of #4650 makes the solver take more steps in six stress scenarios. It is the approved law's own price, not duplicated work, so no budget or baseline is touched and `tests/stress.py` stays red on it.

Refused heat warms nothing, so a start that holds the slab at the ceiling gives L-BFGS-B a flat stretch it used to cross in one iteration. With only `direct_excess_kw` returning 0 at this head, each row reads main's steps, evaluations, objective and plan exactly.

| scenario | steps, main | law off, this head | this head | growth | evaluations | shipped plan |
|---|---|---|---|---|---|---|
| `light_new/shoulder` | 1337190 | 1337190 | 2482470 | 1.86x | 314 to 558 | at most 0.0011 kW apart; objective 1131.655903 to 1131.655925 |
| `summer/1z/dhw` | 210616 | 210616 | 434104 | 2.06x | 62 to 110 | identical |
| `summer/2z/dhw` | 80440 | 80440 | 154936 | 1.93x | 42 to 58 | identical |
| `summer/2z/dhw/pin-off` | 79672 | 79672 | 153400 | 1.93x | 42 to 58 | identical |
| `summer_negative/1z/dhw` | 211146 | 211146 | 434634 | 2.06x | 62 to 110 | identical |
| `summer_negative/2z/dhw` | 80970 | 80970 | 164778 | 2.04x | 42 to 60 | identical |

Bisect of `summer/1z/dhw` evaluations: 62 at c2f41ca8ac, 70 at ddf02f2bbd (the prototype's ceiling), 110 from e94ee8ce2c (the approved `min(ua, C/dt) * (ceiling - T)`) onward. The choice is to accept the cost, or to have a design say how a start over the ceiling is trimmed before the descent. Neither is made here.

## Head

`a585cd63b72992d2d37ace6a5e67ced2a154927f` merges origin/main `d5d04e266d5ac7d3baefa095c5c240dec232f96b` into `216040cbe4005c3c03960dc71c2ab1474e68ddb9`, resolved by hand in one file. `tests/wood_advisor.py`: this branch's `_no_advice` check and main's four boundary checks (#4808) were both appended at the end of the file and shared one closing parenthesis; both blocks are kept, this branch's first. Relative to `216040cbe4`, this head changes no file under `custom_components/` or `tests/mutation_ledger/` other than by the merge of main: `git diff --name-only $(git merge-tree --write-tree 216040cbe4 d5d04e266d | head -1) HEAD` names `tests/wood_advisor.py` alone, so every other path is the automatic merge's. The figures below that name an earlier head were not re-taken.

At this head:

- `tests/wood_advisor.py`: `grep -c '^ *R.check('` reads 39 at the base e24da1b7f0, 40 at 216040cbe4, 43 at main and 44 here, one from this branch and four from main; the script passes.
- Hand mutants of `wood_fuel.py` against it: `_no_advice` returning one shared dict reds this branch's check; `_no_advice` returning `None` fails the script; `_scan_wood_night` with `<` made `<=` at now, and `>=` made `>` at the horizon, each red main's boundary check. Null: an inert comment, all green.
- The `PROOF` line under `## Mutation proof` was re-taken here and reads the same.
- The scoped gate's list (`closure.py select --diff d5d04e266d`: 39 scripts): 38 run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=d5d04e266d`, each exit 0, `tests/structure.py` on the merged budget file among them, and `tests/harness_headers.py` alone under its lease. `tests/stress.py` was not run here: CI decides it, and the owner section says why it reads red.

`a585cd63b72992d2d37ace6a5e67ced2a154927f` re-keys 2 `## Unpinned sites` line(s) the main merge moved from `216040cbe4005c3c03960dc71c2ab1474e68ddb9`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/coordinator.py:5143 CLAMP_DROP -> custom_components/heatpump_optimizer/coordinator.py:5137 CLAMP_DROP; custom_components/heatpump_optimizer/coordinator.py:9095 CLAMP_DROP -> custom_components/heatpump_optimizer/coordinator.py:9086 CLAMP_DROP.

`216040cbe4005c3c03960dc71c2ab1474e68ddb9` merges origin/main `e24da1b7f0` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`216040cbe4005c3c03960dc71c2ab1474e68ddb9` re-keys 1 `## Unpinned sites` line(s) the main merge moved from `486518d0f1bf84cec4776c13f5548efc90b9e5e9`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/coordinator.py:9098 CLAMP_DROP -> custom_components/heatpump_optimizer/coordinator.py:9095 CLAMP_DROP.

`486518d0f1bf84cec4776c13f5548efc90b9e5e9` merges the authored code head `ba49df2ea98f86574c309f28640c9ee05b1b4178` and then merges origin/main `733cc7fc7f` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

ba49df2ea98f86574c309f28640c9ee05b1b4178, base `origin/main` d61fb33c08b266c1ac2491076769d8ee5d32e895, measured 2026-12-23T09:06:40Z. `origin/main` is merged in; the one conflict, `tests/features_model.py`, keeps both sides, main's block first: 371 checks at f81b7b73a2 and 333 at main over a base of 332 make 372, plus 9 new here, 381.

## Mutation proof

`PROOF custom_components/heatpump_optimizer/scenario_savings.py:431 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

This repair's lines, mutated by hand against `tests/features_model.py`: the certificate widened by half, its `min` made `max`, the batch reading the cooler circuit, the scalar step reading the slab alone: each reds `the ceiling law is skipped only where it refuses nothing ...`. The stability count's 1.0 made 1.5 reds `the stability count is 1 up to the monotone bound ...`. `direct_excess_kw` without its last clamp: 15 checks. The limits read per sub-step, the code before this fix, reds `a lone step takes the ceiling's limits once ...`. Null: the certificate's margin at 2e-9, all green.

The group's added lines, mutated by hand, with the checks of `tests/features_model.py` that go red:

- `derated_cop` returns the bare product: `part-load derate floors delivered COP at 1.0 ...`, `power_for_heat_kw inverts delivered_heat_kw ...`, `the hot-water and top-up inverses undo the floored forward law ...`, 5 in all.
- `direct_excess_kw` returns 0: `unvalved direct plant caps slab and upper at flow_heat_c ...` on one and two zones, `the ceiling's excess is booked ...`, 6 in all.
- `combi_net_floored_kw` returns its input: `combi store draw stays at or above min(inlet, ambient) ...`, `a combi's net draw is held at each stability sub-step ...`, 6 in all.
- `dhw_coil_debit` returns no excess: `apply_dhw_coil caps debit ...`, `dhw_coil_debit: a tank at or under inlet gives nothing ...`.
- `_grid_refusal` without the Carnot test: `4769 sweep: a wood tank ... every COP reader at or under Carnot ...`.
- the level dropped from the combi charge, from the hot-water leg, and from the batch: one check each, `a combi store's hot-water charge beside space heat ...`, `part-load derate floors ...`, `the space solve's simulations derate at space + hot water ...`.
- `_valve_drive` back to `q / cop`: `a booked draw replays as itself behind a valve ...`. The step booking back to `P * cop`: `sysid books the step, sizes it and tops a probe ...`.
- the buffer-cap repair on the bare weather: `the buffer-cap repair replays and cuts at space + hot water ...`.
- `presets.derive`'s `upper_emitter == EMITTER_FLOOR` off: both `two-zone preset with upper_emitter=floor ...` checks.

## Null control

- An inert comment on `derated_cop`: every check green.
- Goldens: `tests/env_drift.py --all` reads no unclaimed drift and no stale fixture; no fixture is claimed and both claim files are main's.
- Derate 0: the harnesses' own null arms read 0 at both ends, and the round-trip, sizer and level checks carry derate 0 as a row.

## Figures

This repair, against main d61fb33c08:

- Production calls (`stress.py`'s own meter, one solve per scenario, main then f81b7b73a2's code then this head); plans and step counts equal to main's in every row: `summer/1z/space` 84521, 119963, 78712; `summer/2z/space` 107327, 176839, 108162; `heavy_old/winter` 1439212, 1945233, 1277981; `winter/tariff+cycle` 4023269, 7090160, 3829834; `winter/pv+cycle` 5482094, 9724444, 5213673; `summer/1z/space/valve` 214501, 230483, 217033; `summer/2z/space/wood-two-tank` 433359, 465598, 419120. The largest ratio to main over the 12 equal-step scenarios driven is 1.012.
- What changed: `direct_limits` is taken once per trajectory and carries the conductance that certifies a step, so the ceiling law runs only where it can bind; the batch takes its unvalved heat and its per-step floats once; the stability count takes no ceiling division at a ratio of 1 or less; a step called on its own takes the limits once for its sub-steps and never for a pump at rest; `_step_pump_heat` and `_positive` are gone.
- `stress.metered_seam_cut()`: no uncovered leaf; f81b7b73a2 leaves `_simulate_step_single` and `_simulate_step_two_zone`, which `partial` hid.
- `tests/stress.py`, alone on one box under the gate lease: this head fails 2 of 133, the step-count check and its warm twin, on the rows of the owner section and nothing else; f81b7b73a2 failed 8 of 133 in the stand-in run. Main at d61fb33c08, against its own parent, fails 1 of 133, the whole-sweep ratio.
- That ratio, against its 68.54x budget: 68.35x at this head (123.2 s of solver CPU), 69.62x and 66.68x in two runs of main (124.2 s, 134.2 s), 70.69x one commit group earlier on this branch (133.5 s). The spread of the reference solve is wider than the margin, so it passes here by less than it varies.
- `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`, both trees side by side: 199.9 s of CPU at main, 198.1 s at this head, against the 240 s bound. One draw, least of nine: 0.743 s at main, 1.196 s at f81b7b73a2, 0.774 s here, the fitted loss identical in all three.
- Suites at this head, all rc 0: `features.py`, `features_plan.py`, `features_model.py`, `features_surface.py`, `features_inputs.py`, `entities.py`, `env_drift.py --all` against main, `doc_claims.py`, `optimality.py`, `structure.py`, `typing_ruler.py`, `guard_pins.py`, `finite_boundary.py`, `class_ratchet.py`, `backtest.py`, `boost_drift_replay.py`, `cycle_lane.py`, `edge.py`, `validate.py`, `config_flow_steps.py`, `block_duty.py`, `manual_plan.py`. The other scoped lanes, the card lanes included, were rc 0 earlier on this branch, before its last two production edits.
- Scoped prepr at the head: `PRE-PR: ba49df2ea98f86574c309f28640c9ee05b1b4178 0000000000000000000 rc=0`, code and closure steps skipped as ruled.

The group's figures, taken at 05b5085eb5 and not re-taken, since this repair leaves every law's floats as they were:

Finder harnesses, main then head. Each runs from a worktree root with the source at the named ref.

- `ec_energy.py --no-golden --coil-config` (`r12pre/find/D2-k1`, sha1 fa64859977): 50 L, 1000 L/day, one hour: residual 9.499e-01 to 1.895e-14 kWh, tank overstated 2.7297 to 0.0000 K. 500 L/day in half an hour: 1.583e-01 to 1.952e-14 kWh. The 500 L null arms are equal at both ends.
- `mb_combi_floor.py` (`r12pre/find/D2-k1`, sha1 17a0b5c68f): violations 2702 to 75, margin -162.1897 to -0.1222 K. The 75 are the seam the issue excludes: an unheated two-zone house below 10 C draws on the tank. At 100 L with no hot-water draw the store still reads 9.9420 C, and 9.9117 C with combi off, beside a zone or slab at 9.85 C or less.
- `mb_direct_ceiling.py` (`r12pre/find/D2-k1`, sha1 1233f58499): `direct_over_ceiling_total` 1356 to 0; `valved_over_ceiling_total` 0 at both ends.
- `m2_copcarnot_partload_floor.py` (`r12pre/find/D2-k2`, sha1 e123d4fba9): winter_cold at derate 0.15, `sim_dhw`, `pub_dhw` and `pub_price` 56, 56, 56 to 0, 0, 0, least delivered COP 0.873591 to 1.000000; at derate 0, 0 and 1.027754 at both ends.
- `m2_copcarnot_map_admits.py` (`r12pre/find/D2-k2`, sha1 0cee4bf5f0): `map_typo_accepted` 1 to 0, `super_carnot_typo[winter_cold]` 127 to 0; `map_doc_accepted` 1 at both ends.
- `m2_priced_bothstep.py --partload 0.3` (`r12pre/find/D2-k2`, sha1 ff856d68ad): `both_partload_overstate` 0.0719 to 0.0819 on main, 0.0000 at head, where the plans it solves no longer hold a two-leg step at that derate. It computes its ratio from the schedule, not from the booking, so it cannot show the booking: the `part-load derate floors ...` and `the space solve's simulations ...` checks do, on a fixed two-leg schedule.
- `M8-C_physics_money_agreement.py --repo .` (`r12pre/find/D7-k3`, sha1 ea09d11362): `_max_pump_rise` 6 to 0, `_thermostat_weight` 7 to 0, `SystemIdentification.step` 12 at both ends, total 25 to 12; the derate 0 null 0 at both ends. It calls `step` with no `house`, so its 12 read the bare product by design; `sysid books the step ...` and `a booked draw replays as itself ...` cover that seam.
- the `N-duplicated-rule` whole-body census (`r12pre/find/D14-k1`, sha1 a6d183f22e): instances 3 to 0.
- `probe.py presets264` (`r12pre/find/D3-k3`, sha1 727ed58f19): flat at both ends, since production is unchanged; the check it asked for is added.

Sweep for #4769: the `4769 sweep` checks in `tests/features_model.py` drive 144 store cells (one and two zones, valve or none, no, separate or combi hot water, 35 and 55 C heating flow, full power and a 60 kW tap), a wood tank with its coil, and 360 COP cells against Carnot. Over the bound at main: 40 store cells (32 unvalved ceilings, 8 combi floors) and 14 COP cells. At head: 0 and 0. The class has no `class_ratchet.json` entry; this census is its enumerator.

Census of the inverses: `every production call of a power inverse carries the COP that floors it` reads the package's tree and refuses a call without one.

- Suites the scope names, each at the head or at a parent whose later delta does not reach it, all rc 0: `features.py` and `features_plan.py` at 6a77b6e16c, `entities.py` at fa60606dec, `env_drift.py --all` (57 scenarios, no drift) at 6a77b6e16c, and `features_model.py`, `guard_pins.py`, `optimality.py`, `finite_boundary.py`, `features_surface.py`, `backtest.py`, `typing_ruler.py` and the smaller lanes. `harness_headers.py` read two reds: one was this branch's class name, repaired, with both `qs_rules.py` instruments back at main's figures; the other is a CPU bound on a loaded box (255 s against 240 s).
- `python3 tests/structure.py`: ratchet passed; `class_excess_loc`, `max_class_loc` and `in_function_copies` recorded lower by the group, `class_excess_loc` 16337 to 16320 by this repair, no budget raised.
- `python3 tools/audit/archscore/score.py --diff origin/main`: the score line below.

## Architecture score

Architecture score: dS +1.5577 IMPROVES (`duplication_copies` 8 to 7, `literal_clone_copies` 107 to 104)

Alternatives and why each lost are in the design note. The prototype's move of compressor-level functions into `valve_store.py` is undone; the lines are paid by reducing `flow_setpoint_for_level` to its guards and giving both trajectories one return type.

## Unpinned sites

Left for `mutation-autofix` to record. Each was driven on its own; the script named takes the mutant from green to red. Two equivalence triages main carries (`_plan_dhw_min_cost` CLAMP_DROP, `_pump_unreachable` CMP_BOUND) are re-keyed to their edited lines.

- `custom_components/heatpump_optimizer/battery.py:39 CMP_BOUND: if usable_capacity_kwh <= 1e-9:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:39 GUARD_OFF: if usable_capacity_kwh <= 1e-9:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:41 CLAMP_DROP: return min(1.0, stored_kwh / usable_capacity_kwh)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:41 RETURN_DEL: return min(1.0, stored_kwh / usable_capacity_kwh)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:73 RETURN_DEL: return _soc(self.stored_kwh, self.usable_capacity_kwh)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:392 CLAMP_DROP: charge_heat_per_cop_kw=heat_per_cop_kw(params, params.max_electrical_power, max(cop, 0.1)),` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/coordinator.py:5137 CLAMP_DROP: thermal_kw = float(delivered_heat_kw(params, max(cop, 1.0), params.max_electrical_power))` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/coordinator.py:9086 CLAMP_DROP: cap_i = float(np.clip(power_for_heat_kw(model.params, cop_i, float(entry[0])), floor, p_max))` -- killed by `tests/features.py` on the line this one replaces (main's record), not driven here
- `custom_components/heatpump_optimizer/cop_law.py:135 CMP_BOUND: return (supply_c + 273.15) / (supply_c - outdoor_c) if supply_c > outdoor_c else math.inf` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:135 RETURN_DEL: return (supply_c + 273.15) / (supply_c - outdoor_c) if supply_c > outdoor_c else math.inf` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:141 CLAMP_DROP: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0), prod)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:141 CMP_BOUND: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0), prod)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:141 RETURN_DEL: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0), prod)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:147 CLAMP_DROP: return np.where(np.asarray(cop) >= 1.0, np.maximum(factor, 1.0 / cop), factor)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:147 CMP_BOUND: return np.where(np.asarray(cop) >= 1.0, np.maximum(factor, 1.0 / cop), factor)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:147 RETURN_DEL: return np.where(np.asarray(cop) >= 1.0, np.maximum(factor, 1.0 / cop), factor)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:163 CMP_BOUND: if v > carnot_cop(s, o):` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:163 GUARD_OFF: if v > carnot_cop(s, o):` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/dhw_charges.py:189 RETURN_DEL: return dhw_power_kw(self.params, temp, np.where(fills, share, 0.0) * full, cop), fills` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/heat_price.py:86 RETURN_DEL: return [float(derated_cop(c, f)) for c, f in zip(cops, partload, strict=False)] + cops[len(partload)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/heat_price.py:100 BOOLOP: both = own + finite_float(other[i], 0.0) if own > 0.0 and i < len(other) else own` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/heat_price.py:100 CMP_BOUND*2: both = own + finite_float(other[i], 0.0) if own > 0.0 and i < len(other) else own` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/heat_price.py:102 RETURN_DEL: return derated_cops(out, levels)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1172 RETURN_DEL: return bool(power_for_heat_kw(p, cop, made_kw) > p.max_electrical_power)` -- killed by `tests/features.py` on the line this one replaces (main's record), not driven here
- `custom_components/heatpump_optimizer/optimizer.py:1343 CLAMP_DROP: need += max(0.0, buffer_loss_kw(p, state.buffer_tank_temperature))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1972 BOOLOP: if buffer_exo_kw is None and dhw_power_kw is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1972 GUARD_OFF: if buffer_exo_kw is None and dhw_power_kw is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1974 RETURN_DEL: return replace(weather, buffer_exo_kw=buffer_exo_kw, dhw_power_kw=dhw_power_kw)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1992 RETURN_DEL: return combi_dhw_net_series(model, temps, schedule, draw_rates, h.outdoor_temps, h.humidity, dt_hour` -- killed by `tests/features.py` on the line this one replaces (main's record), not driven here
- `custom_components/heatpump_optimizer/optimizer.py:2355 CLAMP_DROP: return min(value, cap) if cap is not None else value` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:2355 RETURN_DEL: return min(value, cap) if cap is not None else value` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:3627 RETURN_DEL: return lambda heat_per_cop, heat: refill_power_kwh(params, heat_per_cop, hours, heat)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:3636 RETURN_DEL: return heat_per_cop if law is None else law(heat_per_cop, heat)` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:3703 CLAMP_DROP*2: bought = deficit / max(cop_end, 1e-6) + buffer_deficit / max(cop_buffer, 1e-6)` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:3704 RETURN_DEL: return refill_price * (bought if refill is None else refill(bought, deficit + buffer_deficit))` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:3707 CLAMP_DROP: return refill_price * refill(deficit / max(cop_end, 1e-6), deficit)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:6321 CLAMP_DROP: return heat - q_house - max(0.0, float(buffer_loss_kw(p, temp)))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:6321 RETURN_DEL: return heat - q_house - max(0.0, float(buffer_loss_kw(p, temp)))` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:6524 CLAMP_DROP: power = min(power_for_heat_kw(p, cop, required_thermal), p.max_electrical_power)` -- killed by `tests/features.py` on the line this one replaces (main's record), not driven here
- `custom_components/heatpump_optimizer/scenario_savings.py:431 CLAMP_DROP*2: return min(p.max_electrical_power, max(0.0, power_for_heat_kw(p, cop_h, demand_th)))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/scenario_savings.py:431 RETURN_DEL: return min(p.max_electrical_power, max(0.0, power_for_heat_kw(p, cop_h, demand_th)))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/sysid.py:386 RETURN_DEL: return cop * power_kw if self.pump is None else float(delivered_heat_kw(self.pump, cop, power_kw))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/sysid.py:390 RETURN_DEL: return heat_kw / cop if self.pump is None else power_for_heat_kw(self.pump, cop, heat_kw)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/sysid.py:2073 CLAMP_DROP: unadoptable = self._unadoptable(house.delivered_heat(max(cop, 0.1), sized), outdoor_temp)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/sysid.py:2170 CLAMP_DROP: self.samples[-1].power_kw = house.delivered_heat(thermal_cop, max(plan_power_kw, 0.0))` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1852 GUARD_OFF: if planned is None or lo is None or hi is None or floor is None or not math.isfinite(heat):` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1854 CMP_BOUND*2: if planned <= 0.0 or hi - lo <= 0.1:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1854 GUARD_OFF: if planned <= 0.0 or hi - lo <= 0.1:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1856 CLAMP_DROP: low = min(floor, heat)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1857 CLAMP_DROP*2: return low + min(max((planned - lo) / (hi - lo), 0.0), 1.0) * (heat - low)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1857 RETURN_DEL: return low + min(max((planned - lo) / (hi - lo), 0.0), 1.0) * (heat - low)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2083 RETURN_DEL: return [absent] * n_steps if series is None else np.asarray(series, dtype=float).tolist()` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:2233 RETURN_DEL: return float(combi_net_floored_kw(store, temp, charge - draw, dt_hours))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2245 RETURN_DEL: return float(dhw_heat_kw(model.params, cop, temp, dhw_power_kw, level_kw))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2585 GUARD_OFF: if not params.cop_partload_derate:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2588 RETURN_DEL: return electrical_power * (factor if cop is None else cop_law.derated_factor(cop, factor))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2601 RETURN_DEL: return float(delivered_heat_kw(model.params, cop, power_kw))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2634 GUARD_OFF: if cop is not None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2635 CLAMP_DROP: power = np.where(np.asarray(cop) >= 1.0, np.minimum(power, h * cop), power)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2635 CMP_BOUND: power = np.where(np.asarray(cop) >= 1.0, np.minimum(power, h * cop), power)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2636 RETURN_DEL: return float(power) if np.ndim(power) == 0 else power` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2651 BOOLOP: cop = abs(heat_kwh / heat_per_cop_kwh) if heat_kwh and heat_per_cop_kwh else None` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2652 RETURN_DEL: return math.copysign(power_for_heat_per_cop_kw(params, abs(heat_per_cop_kwh), hours, cop), heat_per_` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2686 CLAMP_DROP: return per_cop if cap is None else np.minimum(per_cop, cap)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2686 RETURN_DEL: return per_cop if cap is None else np.minimum(per_cop, cap)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2696 CLAMP_DROP: return heat if cap is None else np.minimum(heat, cop * cap)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2696 RETURN_DEL: return heat if cap is None else np.minimum(heat, cop * cap)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2703 RETURN_DEL: return dhw_added_power_kw(params, temp, 0.0, heat_per_cop, cop)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2711 CLAMP_DROP*2: heat_per_cop = np.minimum(heat_per_cop, np.maximum(cap - heat_per_cop_kw(params, power_kw, cop), 0.0` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2712 RETURN_DEL: return added_power_for_heat_per_cop_kw(params, power_kw, heat_per_cop, cop)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2729 GUARD_OFF: if not params.cop_partload_derate:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2731 GUARD_OFF: if factor is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2733 RETURN_DEL: return cop_law.derated_cop(cop, factor) * electrical_power` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2741 RETURN_DEL: return float(power_for_heat_per_cop_kw(params, heat / cop, hours, cop))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2763 GUARD_OFF: if metered or not pump_heat_kw:` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:2766 CMP_BOUND*2: if pump_heat_kw <= limits[2] * (limits[1] - (upper_c if upper_c > slab_c else slab_c)):` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:2766 GUARD_OFF: if pump_heat_kw <= limits[2] * (limits[1] - (upper_c if upper_c > slab_c else slab_c)):` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:2768 RETURN_DEL: return _direct_two_zone_excess(p, limits, pump_heat_kw, upper_c, slab_c, dt_hours)` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:3831 GUARD_OFF: if not throttled and measured_heat_kw is None and electrical_power:  # a pump at rest has nothing to` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4005 CLAMP_DROP*2: dT_wood_cap = max(0.0, WOOD_TANK_MAX_TEMP - wood_temp) / max(dt_hours, 1e-6)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4143 CMP_BOUND: if limits is None and electrical_power and n_sub > 1:` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4143 GUARD_OFF: if limits is None and electrical_power and n_sub > 1:` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4148 CMP_BOUND: exo_kw = buffer_exo_kw if buffer_exo_kw >= 0.0 else float(` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4299 GUARD_OFF: if p.mixing_valve_mode in mixing_valve.THROTTLING_MODES:` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4311 CMP_BOUND: return 1 if ratio <= 1.0 else int(np.ceil(ratio)), u_upper, u_lower` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4311 RETURN_DEL: return 1 if ratio <= 1.0 else int(np.ceil(ratio)), u_upper, u_lower` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4537 GUARD_OFF: if not throttled:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4547 CLAMP_DROP: ext, exo_i, vt = np.maximum(0.0, ext_kw[i]), exo_kw[i], targets[i]  # vt: None falls back to the con` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4562 CMP_BOUND: exo_sub = exo_i if exo_i >= 0.0 else combi_net_floored_kw(store, T_buf, exo_i, dt)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4587 CLAMP_DROP: if peak[i] > sure * (ceiling_c - max(T_slab.max(), T_upper.max())):` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4587 CMP_BOUND: if peak[i] > sure * (ceiling_c - max(T_slab.max(), T_upper.max())):` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4587 GUARD_OFF: if peak[i] > sure * (ceiling_c - max(T_slab.max(), T_upper.max())):` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4635 BOOLOP: if not throttled and peak[i] > sure * (ceiling_c - T_slab.max()):` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4635 CMP_BOUND: if not throttled and peak[i] > sure * (ceiling_c - T_slab.max()):` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4635 GUARD_OFF: if not throttled and peak[i] > sure * (ceiling_c - T_slab.max()):` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/thermal_model.py:4669 GUARD_OFF: if wood is not None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:38 RETURN_DEL: return p.buffer_tank_heat_loss_coefficient * (tank_temp - p.buffer_room_temp)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:44 RETURN_DEL: return upper * area_ratio + lower * (1.0 - area_ratio)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:52 CLAMP_DROP*2: held = np.maximum(temp - min(store.inlet_c, store.ambient_c), 0.0) * store.capacity_kwh_per_c` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:54 CLAMP_DROP*3: return np.maximum(net_kw, np.minimum(loss - held / max(dt_hours, 1e-6), 0.0))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:54 RETURN_DEL: return np.maximum(net_kw, np.minimum(loss - held / max(dt_hours, 1e-6), 0.0))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:65 CLAMP_DROP*2: served = min(asked, max(0.0, wood - inlet) * mass)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:66 CLAMP_DROP: return wood - served / mass, (asked - served) / max(scale * dt_hours, 1e-9)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:66 RETURN_DEL: return wood - served / mass, (asked - served) / max(scale * dt_hours, 1e-9)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:194 CLAMP_DROP: ceiling = p.flow_heat_c if p.pump_max_outlet_c is None else min(p.flow_heat_c, p.pump_max_outlet_c)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP: sure = min(ua, p.upper_floor_thermal_mass / max(rad * dt_hours, 1e-6),` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/valve_store.py:197 CLAMP_DROP: p.slab_thermal_mass / max((1.0 - rad) * dt_hours, 1e-6))` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/valve_store.py:198 RETURN_DEL: return ua, ceiling, sure * (1.0 - 1e-9)` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/valve_store.py:211 CMP_BOUND*2: over = heat_kw - (ua if ua * dt_hours <= mass else mass / dt_hours) * (room * (room > 0.0))` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/valve_store.py:212 CMP_BOUND: return over * (over > 0.0)` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/valve_store.py:212 RETURN_DEL: return over * (over > 0.0)` -- line of this repair, or edited by it: not driven one by one here, measured at this head by the pins lane
- `custom_components/heatpump_optimizer/wood_fuel.py:305 RETURN_DEL: return {"action": "none", "text": "", "when": None, "reason": ""}` -- killed by `tests/wood_advisor.py`
- `custom_components/heatpump_optimizer/wood_fuel.py:343 RETURN_DEL: return _no_advice()` -- killed by `tests/wood_advisor.py`

## Red checks

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It is on `main` at `6502411cdb`, `tests/entities.py:14955` (opened 2026-12-23T08:34Z), and this pull request does not add or change that line. The flagged environment renders blueprint templates inside a test; its output is compared as text and is not served as a page. No cheaper detector exists here: the alert is CodeQL's own, and its disposition belongs with the change that added the line.
- `gate` (job `158317127953`, at `f81b7b73a2`): the gate ran while run `51234696911` at this head was still unfinished and printed "at this head are still being judged; their gate decides"; it concluded cancelled. No job's own verdict is in this red; no cheaper detector, since it is the order of two runs.
- `gate`: job 158317127953 failed only because run 51234696911 at this head was still being judged when this edit run's gate ran; no defect of this diff and no detector owed. A re-run of the job is asked for once that run concludes.
- `tests / fast (3.14, 4/4)`: job 158300090057, real: the comment ratchet refuses one new sentence over 40 words in valve_store.py (long units 3 to 4). The cheaper detector is tests/comment_ratchet.py (88 s on a loaded host); prepr.sh does not run it, and that is its standing cost if added.
- `tests / fast (3.14, 3/4)`: job 158300090037, one harness header check of 112: sysid_estimator_frontier.py cost 241.1 CPU-s against a 240 s limit. Whether this diff slowed it is not established. No cheaper detector: the bound is a CPU figure of the CI runner.
- `tests / stress`: red on the six rows of the owner section and on what follows from them; the other three causes the stand-in run named (calls, the unmetered leaves, the CPU they cost) are repaired. The cheaper detector is one scenario's step and call count against the merge base, under a minute, and `stress.py` already holds the meter; its standing cost would be that minute on every solver diff, for a red this gate already finds. None is built.
- `harness_headers.py`: the 352 s was partly this branch's and not only the box's. The experiment calls `simulate_step` on its own, and each of its three sub-steps re-derived ceiling limits for a pump at rest. Repaired: main and this head now cost the same, and both sit under the bound on this box when run side by side, though main alone read 253.6 s in an earlier run here, so the bound stays marginal on a slow host. No cheaper detector than this harness exists; the new check on a lone step pins the cause.
- `doc_claims.py`: one docstring sentence over 40 words, split. The check is itself the cheapest detector.
- `mutation`: the sites listed under `## Unpinned sites` carry no recorded killer until `mutation-autofix` writes it. The cheaper detector exists: `prepr.sh` names each site in under a minute. No new detector is owed.
- `tests / mutation` at ba49df2ea98f: red by construction on the 113 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- The hot-water planner prices a charge before a space plan exists, so its search derates at its own draw; the walk re-prices what ships. Opt-in, derate above 0. It lands in `custom_components/heatpump_optimizer/dhw_planner.py`. `Carry: R12-SEAM-solver-dhw-legs`. Carry: dismissed: R12-SEAM-solver-dhw-legs is in the round-12 plan and on no roster yet, so its marker cannot resolve; the orchestrator routes it.
- `optimizer._deferred_energy_cost` now calls `_capped_value` and hands `_bought_back` the heat it buys: the later of the two groups re-reads this. `Carry: R12-SEAM-solver-objective`. Carry: dismissed: R12-SEAM-solver-objective is in the round-12 plan and on no roster yet, so its marker cannot resolve; the orchestrator routes it.
- `valve_store.direct_excess_kw` is per circuit, for the zone module to take per zone. `Carry: R12-NZONE-PHYSICS`. Carry: dismissed: R12-NZONE-PHYSICS is in the round-12 plan and on no roster yet, so its marker cannot resolve; the orchestrator routes it.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`



