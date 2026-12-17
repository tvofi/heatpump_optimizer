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

ad84a19b0fa2449b7ec2d3551741aaa44989c78e, measured on origin/main 173db73555bcffc771bffa235a073468fe63deec with #4301 at 01d0862e04 merged in (7920f64265); stamped 2026-12-17T11:38Z, when origin/main was 2d8a4d093dd1c80de57d256f61254b739e57fd56 and #4301's head still 01d0862e04.

Repairs over the checkpoint d3742dbf4f (this seat, test and ledger files only; no production line moved):
- `tests/entities.py`: the `dhw_enabled` P2 owners entry dispositions `coordinator.py::_fold_flow_lift` (probe presence: the charging sample needs a tank reading); the confounded-learner registry lists `ChargeOffset.observe` and `FlowCurveBias.fold_charge` as guarded and `ChargeOffset.restore` as the census's `no_fold` restore kind.
- `tests/features.py`: this part's five added lines compacted to net 0 against 7920f64265 (the runtime-only offsets share `flow_curve_bias`'s row; `dataclasses.replace` for the replayed slab; `charge_fields` on the `_P5_READS` row); no budget moved.
- `tests/mutation_ledger/`: 14 marks whose sites this diff rewrote, named by `mutation_table.py --pin-killed`'s refusal (`disposition names no site the inventory generates`), removed.
- Killing checks for the four rule-C survivors: `features_model.py` (min-cost plan either side of the knee), `features_plan.py` (store program's step rise at the ceiling), `features_inputs.py` (`observe_water` hands the return on).
- Seam homes: the heat-price and hybrid checks moved to `features_surface.py`.

`git merge-tree --write-tree origin/main HEAD` at 2d8a4d093d: CONFLICT in `coordinator.py` and `optimizer.py`. The same command on #4301's head (`origin/main 01d0862e04`) prints the same two conflicts, and this branch onto #4301 (`01d0862e04 HEAD`) merges clean (rc 0): the conflict is #4301's, under its repair seat. This branch takes #4301's resolved head by merge, as the brief orders, rather than resolving #4301's conflict a second time.

## Mutation proof

Fix-line reverts (`mutant_run.py --probe --diff 7920f64265...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`):

- `thermal_model.py` `extend_dhw_temps` forward call (`dhw_power_thermal=dhw_heat_kw(...)` → `cop * heat_per_cop[i]`): PROOF custom_components/heatpump_optimizer/thermal_model.py:3690 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` `_clamp_dhw_to_capacity` forward call: PROOF custom_components/heatpump_optimizer/dhw_planner.py:1892 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` LP power through the inverse: PROOF custom_components/heatpump_optimizer/dhw_planner.py:1516 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` legionella run-up through the forward law: PROOF custom_components/heatpump_optimizer/dhw_planner.py:730 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `thermal_model.py` `_simulate_step_two_zone` through `marginal_cop`: PROOF custom_components/heatpump_optimizer/thermal_model.py:3840 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `coordinator.py` `_dhw_setpoint_sweep` at the outlet: PROOF custom_components/heatpump_optimizer/coordinator.py:4528 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `hybrid_source.py` `_cops_at_tank` through `marginal_cop`: PROOF custom_components/heatpump_optimizer/hybrid_source.py:325 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` `_plan_dhw_min_cost` LP energy bound through the forward law: PROOF custom_components/heatpump_optimizer/dhw_planner.py:1453 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` `_plan_dhw_min_cost` refined cap temperatures (`cop, cop_temps = refined, temps[:-1]` -> `cop = refined`): PROOF custom_components/heatpump_optimizer/dhw_planner.py:1525 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `flow_meter.py` `observe_water` passing the return probe: PROOF custom_components/heatpump_optimizer/flow_meter.py:375 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
- `dhw_charges.py` `_StoreProgram._rise` through the forward law: PROOF custom_components/heatpump_optimizer/dhw_charges.py:177 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit

The vacuous probe's rule-C sites, run as one spec (`vacuous_probe.py --spec-out`, then `mutant_run.py --spec <it> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`; its NULL mutant SURVIVED):

- custom_components/heatpump_optimizer/coordinator.py:983 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/coordinator.py:984 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/coordinator.py:4528 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:464 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:730 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1516 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1744 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1745 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1757 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1758 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1892 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:2169 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/heat_price.py:51 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/thermal_model.py:51 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/thermal_model.py:3691 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/thermal_model.py:3841 LINE_REVERT: killed by tests/features_model.py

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
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 271 FEATURE CHECKS (MODEL SEAM) PASSED` (273 at the checkpoint, less the three heat-price/hybrid checks moved to `features_surface.py`, plus the min-cost knee check).
- Scoped gate (`python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`, the merge base is main's, so #4301's files count): `MODE: SCOPED -- 39 script(s) run, 3 scoped out`, 271 changed files. Run at this head on the test-only delta since the checkpoint (production files unchanged since d3742dbf4f, where the previous seat ran the rest of the scope green): `features.py` (`ALL 6489 FEATURE CHECKS PASSED`), `features_model.py` (271), `features_surface.py` (`ALL 778`), `features_inputs.py` (`ALL 143`), `features_plan.py` (green on the head in the `dhw_charges.py:177` proof), `optimality.py` (`ALL 97 OPTIMALITY CHECKS PASSED`), `doc_claims.py` (`ALL 474 checks PASSED`), `structure.py` (`STRUCTURE RATCHET PASSED`), `entities.py` (`2 of 3113 ENTITY CHECKS FAILED`, the same two as at 7920f64265, both #4301's, see `## Red checks`; at the checkpoint d3742dbf4f it printed 10, and with this seat's first registry edit 5).
- Vacuous probe (`python3 vacuous_probe.py --repo . --head HEAD --base 7920f64265 --body BODY.md`, round note): 20 LINE_REVERT sites drawn, 16 rule-C lines unmeasured at the checkpoint. All 20 were run as one spec (`--spec-out`, then `mutant_run.py --spec <it> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`): 16 KILLED by `tests/features_model.py` (coordinator.py 983, 984, 4528; dhw_planner.py 464, 730, 1516, 1744, 1745, 1757, 1758, 1892, 2169; heat_price.py 51; thermal_model.py 51, 3691, 3841), 4 SURVIVED (dhw_charges.py 177, dhw_planner.py 1453 and 1525, flow_meter.py 375). Each of the 4 gained a killing check, with its PROOF in `## Mutation proof`. The spec's own `NULL` mutant SURVIVED (the null control).
- `features_freeze.home` (dev/audit/harnesses/features_freeze.py) at the head: the charging-law span in `features_model.py` reads `model` (flow_lift, thermal_model against one each of dhw, inputs, plan, surface); the moved span in `features_surface.py` reads `surface` (heat_price, hybrid_source); the `features_inputs.py` flow-heat span reads `inputs`. Null control: at the checkpoint the first read `surface` (3 surface modules against 2 model), and the flow-lift import this seat first added moved the inputs span to `model`.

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

`mutation_table.py --pin-killed --base origin/main` (coordinator's pre-handoff order): the first run refused on the 14 stale marks above; with them removed it passed the ledger check and ran its baselines (`tests/features.py` 1542 s, `tests/env_drift.py` 493 s) on this 4-core host, and was stopped at the harness's 2-hour ceiling before pinning: pins for this diff's new sites are mutation-autofix's lane (`ci-autofix.md`, fixer.md step 2).

none: every rule-C line the vacuous probe prints is killed (`## Mutation proof`, `## Figures`); the two survivors the previous checkpoint carried (`dhw_planner.py` 1525, and 1453, 177, `flow_meter.py` 375 found by the probe) each gained a killing check.

## Red checks

- `tests / coverage-ratchet`: red on #4301's head 01d0862e04 (run 49982575584): `Unable to download artifact(s): Artifact not found for name: coverage-json`, because that run's `tests / fast (3.14, 1/4)` failed before uploading it. This part has no run yet; the red is #4301's, read through the stack's ancestry. Cheaper detector: none; the ratchet only consumes the artifact of the job that failed, and that job's red is the earlier signal.
- none of this pull request's. `tests/entities.py`'s features-freeze check also names `tests/features_model.py`'s span 'R11-OUTSIDE-WOOD-MASONRY-HEATER: room heat in the planner, the walks and the valve laws', whose home reads `tests/features_surface.py`: #4301's span; and its `null control (copy)` check names `tests/features_plan.py`'s `_PaCoord`, a copy of a top-level binding of `tests/features.py` or `tests/plants.py`. Both are #4301's: `tests/entities.py` at 7920f64265 (main 173db73555 + #4301 at 01d0862e04) prints exactly these two, `2 of 3113 ENTITY CHECKS FAILED`. Carry: dismissed: #4301's head, under its own repair seat

## Forward-carry

Destination: `dev/programme/rosters/wave-r11-groups.json` (group R11-OWNER-TWO-TANK-COUPLING-COP, on `handoff/audit-r11-roster`).

- P2 (coupling keys, provenance) reads `charge_offset_space_k`; it starts from this part's merge. Carry: R11-OWNER-TWO-TANK-COUPLING-COP
- P3 (setup-tab editor) after P2. Carry: R11-OWNER-TWO-TANK-COUPLING-COP

## Friction

- prepr-closures: cost: prepr.sh ran with `PREPR_SKIP_CLOSURES=1` (owner ruling, round note); closures-autofix covers the pull request. Carry: dismissed: the standing ruling, no finding
- seat-timeouts: cost: `features.py`, `entities.py` and `mutation_table.py --pin-killed` were stopped at the harness's 30-minute background default on this 4-core host and re-run with a 2-hour bound; the figures above are the re-runs'. Carry: dismissed: the seat's own environment, no tree change
- fire-identity: contradiction: the fire body pins `git config user.name hpo-fixer`, the brief's standing terms say `tvofi`; commits carry hpo-fixer, the fire body's newer explicit line. Carry: dismissed: identity of the seat's commits only, the App authors the PR

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
