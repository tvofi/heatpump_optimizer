R11-OWNER-TWO-TANK-COUPLING-COP part P1 (design 62a8dc6759, section 7; design verdict ba5e80c4 approve): one charging law at the pump outlet. A store is priced at store + charging offset, capped at the pump's maximum outlet; every hot-water power<->heat conversion runs through one forward/inverse pair bounded by the taper above ceiling − offset. Parts P2 (coupling, provenance) and P3 (setup-tab editor) are the design's named split parts and are not in this pull request. Stacked on #4301 (R11-OUTSIDE-WOOD-MASONRY-HEATER) at 01d0862e04 (merge 7920f64265); opened only after #4301 merges.

What changed, by owner seam:
- `valve_store.py`: `charging_outlet_c`, `dhw_heat_cap_kw`, `CHARGE_OFFSET_MIN_K` (pure).
- `thermal_model.py`: `ThermalParameters.charge_offset_space_k` / `charge_offset_dhw_k` / `pump_max_outlet_c` (from_config: the ceiling key and `flow_lift.charge_offset_priors`); `marginal_cop` applies the outlet for `"buffer"` and `"dhw"`; both scalar steps and `optimizer._reference_cop` route through `marginal_cop`; `_batch_cop` applies the helper to the tank; the hot-water law `dhw_cap_per_cop_kw` / `dhw_heat_kw` (forward) / `dhw_added_power_kw` (inverse; `dhw_power_kw` is its top-up from zero power); `dhw_charge_kw` and `extend_dhw_temps` call the forward law; `simulate_dhw_step` clips the pump's heat at the ceiling.
- `dhw_planner.py`, `dhw_charges.py`: every section-5 TT/T site through the law.
- `flow_lift.py`: priors, the `ChargeOffset` learner, `FlowCurveBias.charge_space` / `charge_dhw` (persisted in the flow-bias store), `fold_charge`; `flow_meter.observe_water` passes the return; `flow_meter.dhw_reference_temp` (the hot-water evidence temperature).
- `coordinator.py`: the charging sample folded inside `_fold_flow_lift`, past its shared gates; the offsets pushed per cycle; the setpoint ranking and the hot-water COP reference through the law.
- `heat_price.space_cops`, `hybrid_source._cops_at_tank`: priced through `marginal_cop("buffer", ...)` (section 5 siblings found at the fix head).
- `config_flow.py` + 7 translation files: the pump's maximum outlet temperature on the options flow's thermal-model page.
- Docs: `docs/how-it-works.md` (the charging outlet), `docs/configuration.md` (the option row).

## Head

d3742dbf4f599f29e420b7efe23cfff2c4140039, measured on origin/main 173db73555bcffc771bffa235a073468fe63deec (2026-12-17T08:09Z), with #4301 at 01d0862e04 merged in (7920f64265).

## Mutation proof

Fix-line reverts (`mutant_run.py --probe --diff 7920f64265...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`):

- `thermal_model.py` `extend_dhw_temps` forward call (`dhw_power_thermal=dhw_heat_kw(...)` → `cop * heat_per_cop[i]`): PROOF custom_components/heatpump_optimizer/thermal_model.py:3690 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` `_clamp_dhw_to_capacity` forward call: PROOF custom_components/heatpump_optimizer/dhw_planner.py:1892 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` LP power through the inverse: PROOF custom_components/heatpump_optimizer/dhw_planner.py:1516 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` legionella run-up through the forward law: PROOF custom_components/heatpump_optimizer/dhw_planner.py:730 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `thermal_model.py` `_simulate_step_two_zone` through `marginal_cop`: PROOF custom_components/heatpump_optimizer/thermal_model.py:3840 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `coordinator.py` `_dhw_setpoint_sweep` at the outlet: PROOF custom_components/heatpump_optimizer/coordinator.py:4528 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `hybrid_source.py` `_cops_at_tank` through `marginal_cop`: PROOF custom_components/heatpump_optimizer/hybrid_source.py:325 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` `_plan_dhw_min_cost` refined cap temperatures (`cop, cop_temps = refined, temps[:-1]` → `cop = refined`): SURVIVED, see `## Unpinned sites`.

Added lines, mutated by hand in a detached copy of the head (`/root/hand.py` pattern: one exact-string replacement, `tests/features_model.py`, restore), each red:
- `marginal_cop` dhw helper call removed (tank instead of outlet): KILLED, 2 reds — `HW-N3 ...`, `(h) r2-n2 ...`.
- `marginal_cop` buffer helper call removed: KILLED, 2 reds — `(b) a throttled buffer's COP falls ...`, `(b) the batch twin prices each tank ...`.
- `_batch_cop` helper line → `pass`: KILLED, 1 red — `(b) the batch twin prices each tank ...`.
- forward law's cap min dropped (`cop * heat_per_cop`): KILLED, 1 red — `r3-n2: a ceiling under the disinfection top demands no pump run-up ...`.
- inverse min dropped (`dhw_added_power_kw`'s clip → `pass`): KILLED, 1 red — `(c) inverse leg ...`.
- `simulate_dhw_step` ceiling clip → `if False:`: KILLED, 1 red — `r3-n2: the pump adds no heat to a tank at or above its ceiling ...`.

## Null control

- HW-N1 (no supply probe, no ceiling): offsets 0, no taper, the hot-water trajectory bit for bit the pre-change law's (`tests/features_model.py`, check `HW-N1`).
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` at the head: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`. Only `config_flow` is claimed (float-free, ADD-ONLY: the one options row), joining #4301's claim on the same fixture.
- Every new check fails at the pre-change behaviour: the hand mutants above are those perturbations; (f)'s perturbation, the offset inside `compute_cop_dhw`, is the check's equality with the default-offset model.

## D12 matrix

Axes this diff reaches (design section 6 rows; P2's coupling rows are P2's). Each row's test is a named check in `tests/features_model.py`'s section "R11-OWNER-TWO-TANK-COUPLING-COP".

| axis, level | behaviour | test |
|---|---|---|
| `mixing_valve_mode` throttling | the buffer COP at tank + offset, scalar and batch bit for bit | `(b)` ×2 |
| `mixing_valve_mode` absent | `compute_cop` ignores the flow; the offset changes nothing | `D12 valve absent ...` |
| supply absent (space) | offset_space 0 (OD1), whole plan identical | `priors ...`, `HW-N1`, golden drift |
| supply present (space) | plan at buffer + offset (5 K prior, learned median); evidence at the supply | `priors ...`, `learner ...`, `(f)` |
| return present / absent | a supply not above the return gives no space sample; absent, no bound | `learner ...` |
| flow meter / COP sensor present | evidence judged at the supply it ran at | `(f)` ×2 |
| DHW none | the law is never called; no hot-water sample | `HW-N1` (`dhw_enabled` False default), golden drift |
| DHW separate tank × supply absent × ceiling absent | whole plan identical | `HW-N1` |
| DHW separate tank × supply present × ceiling absent | COP at tank + 10 K; no taper (OD2) | `HW-N3` |
| DHW separate tank × ceiling present × setpoint below ceiling − offset | full heat, the cap never binds | `HW-N2` |
| DHW separate tank × ceiling present × setpoint above the knee | the charge slows, then stops, in the plan and every refresh; the inverse buys only the taper | `(c)` ×3 |
| DHW separate tank × ceiling under the disinfection top | no pump run-up demanded; the cycle keeps its top (r3-n2) | `r3-n2` ×2 |
| DHW combi store | 5 K default; same law | `priors ...` (combi row) |
| DHW wood coil | only the pump's share is clipped at the ceiling | `r3-n2: the pump adds no heat ...` |
| hot-water approach (supply under the tank) | no sample until the supply passes the tank (r3-n3) | `r3-n3` |
| cooling | supply under the store: no sample | `r3-n3` (cooling leg) |
| secondary heat: hybrid source | the comparison prices the pump's charge at the outlet | `hybrid source ...` |
| published heat price | space at the outlet; hot water follows the planner's profile (r2-n2) | `heat price ...`, `(h) r2-n2` |
| control surface, zones, emitters | values only; no new write | n/a: no actuator path in this diff |

## Figures

- Section 5 enumerator at the head (`git grep -nwE "compute_cop|compute_cop_dhw|marginal_cop|_batch_cop|lift_factor|flow_lift_factor|_dhw_cop_profile|dhw_charge_kw|extend_dhw_temps|simulate_dhw_only|heat_per_cop_kw|power_for_heat_per_cop_kw|added_power_for_heat_per_cop_kw|delivered_heat_kw|dhw_power_thermal|refill_power_kwh|_refill_law|_bought_back|dhw_heat_kw|dhw_power_kw|dhw_added_power_kw|dhw_cap_per_cop_kw|charging_outlet_c|dhw_reference_temp" -- 'custom_components/*.py' | wc -l`): 185 lines; the design's word list plus r3-n1's three names plus the law's six. Disposition by kind (each line classified by its enclosing function against section 5's table): D 100, TT 22, T 13, S 17, O 5, N 18, V 10 (V: the buy-back sites of r3-n1, the tank loop and the setpoint sweep's daily inverse). Two lines read open at the head and are closed here: `heat_price.space_cops` and `hybrid_source._cops_at_tank` (both a direct `compute_cop(flow_temp=tank)` → `marginal_cop("buffer", tank)`). The setpoint sweep's daily inverse (`coordinator.py`, `_dhw_setpoint_sweep`'s `power_for_heat_per_cop_kw(..., hours=24.0)`) is a day's energy, class V below, not a step charge.
- `python3 tests/structure.py`: class_excess_loc 16452 → 16459, max_class_loc 7471 → 7473, module_excess_loc 21539 → 21582 (raised; see `## Raise justification`).
- `python3 tools/audit/archscore/score.py --diff 7920f64265`: `Architecture score: dS -0.0017 WORSENS (inadmissible: coord_footprint 2514->2517)`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 273 FEATURE CHECKS (MODEL SEAM) PASSED`.
- Scoped gate (`python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`): SCOPE_LINE; local runs: RUNS.

## r2-n1 restatement

Each `marginal_cop` call that predates this change passes a tank temperature, never an outlet, so the offset is applied once, inside `marginal_cop`: `dhw_planner.py` `_repair_dhw_floor` (`temps[j]`, the tank trajectory); `optimizer.py` the cap-or-trajectory `marginal_cop("buffer", ...)` sites in the settlement and stored-heat terms (cap or `buffer_tank_temperature`); `optimizer.py` the tank loop over `("buffer", "dhw")` (the tank's cap, the setpoint, or the end temperature).

## r3-n1: the buy-back valuation

`refill_power_kwh`, `_refill_law`, `_bought_back` (optimizer.py) turn stored heat over COP into the electricity that buys it back, at the COP from the tank loop's `marginal_cop(store, ...)` (now at the outlet). Classified V with that loop: an untapered stored-kWh valuation. The taper bounds the charge's rate near the ceiling, not the energy a kWh of stored heat costs at a COP, so the valuation pays no taper.

## Design departures

1. The taper's full heat is `params.max_electrical_power` (heat per COP at the pump's full draw), not `p_dhw_max`: the forward law has no `p_dhw_max` in reach, and in the per-COP form the COP cancels.
2. Hot-water offset samples are gated by the interval's attribution (`dhw_share >= 1 − _COP_CURVE_SHARE`) and supply above the tank, not by the `dhw_approach.Episode` window (verdict r3-n3): the episode's pass is the supply passing the tank, which this gate tests directly per sample. Pinned by `r3-n3` (a long approach gives no sample until the pass).
3. The ceiling clip is applied to the pump's heat in `simulate_dhw_step`, not to the store's rating: a rating clip would stop an immersion disinfection above the ceiling.
4. r3-n2: the run-up walk is unchanged. Starting it at the ceiling was built and measured: at the ceiling the taper's heat is 0 while standby loss runs, so the walk demanded floors above the ceiling (55.1–55.9 °C under a 55 °C ceiling) the pump cannot hold. The pinned behaviour: no pump ramp is demanded; the cycle step keeps its top for the disinfection element.
5. The charging sample rides inside `_fold_flow_lift` after its supply, running-floor, distortion and attribution gates, rather than in a parallel coordinator function; the flow-lift fold's own gates (valve, freeze, space share) follow it, reordered only among side-effect-free returns.

## Raise justification

Mandate 7761231887 (scope all). Payments taken: the charging fold merged into `_fold_flow_lift` (one gate set and one attribution instead of a parallel `_fold_charge`; module −8, class −1); the hot-water evidence temperature moved out of the coordinator class into `flow_meter.dhw_reference_temp` beside `space_reference_cop` (module −2, class −1); `dhw_power_kw` collapsed onto `dhw_added_power_kw` at zero power (one inverse clip, measured bit for bit: `heat_per_cop_kw(params, 0.0)` is 0.0). Payments tried and refused: the four law functions into `valve_store.py` (an import cycle: `heat_per_cop_kw` lives in `thermal_model.py`, which imports `valve_store`); a new module for the law (a move that improves nothing, fixer.md step 17). The remainder is the feature's own law, parameters and options row.
Architecture score: dS -0.0017 (coord_footprint 2514 -> 2517); at the resumed WIP head 5bd1b69c43: dS -0.0034 (2514 -> 2520)

## Architecture score

- `coord_footprint` 2514 -> 2517: the charging sample's one fold call and its two probe reads inside `_fold_flow_lift`, and the hot-water reference's observed flag; the separate `_fold_charge(coord, ...)` the previous WIP carried (2514 → 2520) is gone.

## Unpinned sites

- `custom_components/heatpump_optimizer/dhw_planner.py` `_plan_dhw_min_cost`, `cop, cop_temps = refined, temps[:-1]` LINE_REVERT: SURVIVED under `tests/features_model.py`. Value check added (`min-cost plan: no step buys more than the taper at the tank temperature the plan itself reaches`), which the revert does not move on its fixture: the refine loop's first COP guess already reaches the 2 % `allclose` break there. Disposition: pinned by `mutation-autofix` once a killing fixture exists; open for the reviewer.

## Red checks

none

## Forward-carry

- P2 (coupling keys, provenance) reads `charge_offset_space_k`; it starts from this part's merge. Carry: R11-OWNER-TWO-TANK-COUPLING-COP
- P3 (setup-tab editor) after P2. Carry: R11-OWNER-TWO-TANK-COUPLING-COP

## Friction

- fire-identity: contradiction: the fire body pins `git config user.name hpo-fixer`, the brief's standing terms say `tvofi`; commits carry hpo-fixer, the fire body's newer explicit line. Carry: dismissed: identity of the seat's commits only, the App authors the PR

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
