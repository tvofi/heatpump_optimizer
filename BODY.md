R11-OWNER-TWO-TANK-COUPLING-COP part P1 (design 62a8dc6759, section 7; design verdict ba5e80c4 approve): one charging law at the pump outlet. A store is priced at store + charging offset, capped at the pump's maximum outlet; every hot-water power<->heat conversion runs through one forward/inverse pair bounded by the taper above ceiling − offset. Parts P2 (coupling, provenance) and P3 (setup-tab editor) are the design's named split parts and are not in this pull request. Stacked on #4301 (R11-OUTSIDE-WOOD-MASONRY-HEATER) at its repaired head f9d80df3c7 (merge c1bf18dbcb); opened only after #4301 merges.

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

9a5286a91c4d17bba3f1e859c22b7f5828edb12c, measured on origin/main d42a3b30101a6147b61f17f05038748840878869; stamped 2026-12-17T13:20Z; checks finished and prepr.sh (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) clean, `PRE-PR: 9a5286a91c4d 00000000000000000 rc=0`, at 2026-12-17T14:31Z against origin/main d42a3b3010; origin/main has since moved to 1a50e099de, and `git merge-tree --write-tree origin/main HEAD` against it exits 0 (no conflict), so no re-merge (brief). Two merges over the previous code tip ad84a19b0f (merges, no rebase):
- c1bf18dbcb merges #4301's repaired head f9d80df3c7 (which carries origin/main 2d8a4d093d). One conflict, `tests/features_model.py`: both sides appended a section at the file's end (this part's charging-law section, #4301's "room heat in the walks and the valve laws"); both kept, in that order.
- 9a5286a91c merges origin/main d42a3b3010 (#4325, the v10.4.15 stamp, #4321), with `env_drift.py --install-merge-driver` installed. Conflicts: `config_flow.py`, two hunks: main's #4321 slot-domain selectors (duty, supply, return, space pump from `topology.ASSIGNABLE_KEYS`) taken whole, with #4301's `_flag_entity()` kept on the three flag rows and #4301's `*_room_source_fields()` row kept before the space-pump row; `tests/golden/claimed_drift.txt` (the merge driver refused it across the 10.4.14/10.4.15 stamps): main's `claims-for: 10.4.15` and #4321's six `coord_*` claims kept, this stack's one `config_flow` claim and #4301's prose block added. `tests/structure_budgets.json` resolved by the ledger driver.
- Stack base for this part's own figures: c85c64dcc1, a local merge of f9d80df3c7 into origin/main d42a3b3010 with the same two resolutions (not pushed). `git diff --stat 7920f64265 ad84a19b0f -- custom_components` and `git diff --stat c85c64dcc1 9a5286a91c -- custom_components` both print `21 files changed, 311 insertions(+), 98 deletions(-)`: the part's production diff came through both merges unchanged.

Repairs the previous seat made over the checkpoint d3742dbf4f (test and ledger files only; no production line moved):
- `tests/entities.py`: the `dhw_enabled` P2 owners entry dispositions `coordinator.py::_fold_flow_lift` (probe presence: the charging sample needs a tank reading); the confounded-learner registry lists `ChargeOffset.observe` and `FlowCurveBias.fold_charge` as guarded and `ChargeOffset.restore` as the census's `no_fold` restore kind.
- `tests/features.py`: this part's five added lines compacted to net 0 against 7920f64265 (the runtime-only offsets share `flow_curve_bias`'s row; `dataclasses.replace` for the replayed slab; `charge_fields` on the `_P5_READS` row); no budget moved.
- `tests/mutation_ledger/`: 14 marks whose sites this diff rewrote, named by `mutation_table.py --pin-killed`'s refusal (`disposition names no site the inventory generates`), removed.
- Killing checks for the four rule-C survivors: `features_model.py` (min-cost plan either side of the knee), `features_plan.py` (store program's step rise at the ceiling), `features_inputs.py` (`observe_water` hands the return on).
- Seam homes: the heat-price and hybrid checks moved to `features_surface.py`.

`git merge-tree --write-tree origin/main HEAD` at d42a3b3010: rc 0, and `git merge-base --is-ancestor origin/main HEAD` holds (the conflict the previous seat stopped on was #4301's and is resolved by its repaired head, merged here).

## Mutation proof

Fix-line reverts, taken by the previous seat at ad84a19b0f (`mutant_run.py --probe --diff 7920f64265...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`):

- `thermal_model.py` `extend_dhw_temps` forward call (`dhw_power_thermal=dhw_heat_kw(...)` → `cop * heat_per_cop[i]`): PROOF custom_components/heatpump_optimizer/thermal_model.py:3690 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` `_clamp_dhw_to_capacity` forward call: PROOF custom_components/heatpump_optimizer/dhw_planner.py:1892 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` LP power through the inverse: PROOF custom_components/heatpump_optimizer/dhw_planner.py:1516 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` legionella run-up through the forward law: PROOF custom_components/heatpump_optimizer/dhw_planner.py:730 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `thermal_model.py` `_simulate_step_two_zone` through `marginal_cop`: PROOF custom_components/heatpump_optimizer/thermal_model.py:3840 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `coordinator.py` `_dhw_setpoint_sweep` at the outlet: PROOF custom_components/heatpump_optimizer/coordinator.py:4552 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `hybrid_source.py` `_cops_at_tank` through `marginal_cop`: PROOF custom_components/heatpump_optimizer/hybrid_source.py:415 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` `_plan_dhw_min_cost` LP energy bound through the forward law: PROOF custom_components/heatpump_optimizer/dhw_planner.py:1453 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `dhw_planner.py` `_plan_dhw_min_cost` refined cap temperatures (`cop, cop_temps = refined, temps[:-1]` -> `cop = refined`): PROOF custom_components/heatpump_optimizer/dhw_planner.py:1525 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- `flow_meter.py` `observe_water` passing the return probe: PROOF custom_components/heatpump_optimizer/flow_meter.py:375 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
- `dhw_charges.py` `_StoreProgram._rise` through the forward law: PROOF custom_components/heatpump_optimizer/dhw_charges.py:177 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit

The vacuous probe's rule-C sites at this head, re-run after the two merges. Probe: `vacuous_probe.py --repo . --head <S> --base c85c64dcc1 --spec-out <spec>`, where S is a synthetic commit holding this head's tree on the stack base (`git commit-tree 9a5286a91c^{tree} -p c85c64dcc1`). It draws 20 LINE_REVERT sites, the same 20 as at ad84a19b0f, plus one HAND-OWED: `hybrid_source.py:415`, whose base text calls `compute_cop`, gone at the head. That hand mutant restores the base line verbatim. Each site was run with `mutant_run.py --spec <spec> --timeout <s> --cmd 'env PYTHONPATH=tests/hastub python3 tests/<seam>.py'`, one run per seam; every run's NULL mutant SURVIVED (the null control):

- custom_components/heatpump_optimizer/coordinator.py:983 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/coordinator.py:984 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/coordinator.py:4552 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:464 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:730 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1453 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1516 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1525 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1744 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1745 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1757 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1758 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:1892 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/dhw_planner.py:2169 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/thermal_model.py:51 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/thermal_model.py:3691 LINE_REVERT: killed by tests/features_model.py
- custom_components/heatpump_optimizer/thermal_model.py:3841 LINE_REVERT: killed by tests/features_model.py
- SURVIVED under tests/features_model.py, each killed by its own seam below: dhw_charges.py:177, flow_meter.py:375, heat_price.py:51, hybrid_source.py:415.
- custom_components/heatpump_optimizer/flow_meter.py:375 LINE_REVERT: killed by tests/features_inputs.py
- custom_components/heatpump_optimizer/heat_price.py:51 LINE_REVERT: killed by tests/features_surface.py
- custom_components/heatpump_optimizer/hybrid_source.py:415 HAND_REVERT (base text `thermal_model.compute_cop(float(temp), humidity=..., flow_temp=flow)`): killed by tests/features_surface.py
- custom_components/heatpump_optimizer/dhw_charges.py:177 LINE_REVERT: killed by tests/features_plan.py

Added lines, mutated by hand in a detached copy of the head (`/root/hand.py` pattern: one exact-string replacement, `tests/features_model.py`, restore), each red:
- `marginal_cop` dhw helper call removed (tank instead of outlet): KILLED, 2 reds — `HW-N3 ...`, `(h) r2-n2 ...`.
- `marginal_cop` buffer helper call removed: KILLED, 2 reds — `(b) a throttled buffer's COP falls ...`, `(b) the batch twin prices each tank ...`.
- `_batch_cop` helper line → `pass`: KILLED, 1 red — `(b) the batch twin prices each tank ...`.
- forward law's cap min dropped (`cop * heat_per_cop`): KILLED, 1 red — `r3-n2: a ceiling under the disinfection top demands no pump run-up ...`.
- inverse min dropped (`dhw_added_power_kw`'s clip → `pass`): KILLED, 1 red — `(c) inverse leg ...`.
- `simulate_dhw_step` ceiling clip → `if False:`: KILLED, 1 red — `r3-n2: the pump adds no heat to a tank at or above its ceiling ...`.

## Null control

- HW-N1 (no supply probe, no ceiling): offsets 0, no taper, the hot-water trajectory bit for bit the pre-change law's (`tests/features_model.py`, check `HW-N1`).
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` at this head 9a5286a91c: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`. Only `config_flow` is claimed by this stack (float-free, ADD-ONLY: the one options row), joining #4301's claim on the same fixture; main's #4321 `coord_*` claims are main's, kept by the merge.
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
- `python3 tests/structure.py` at the head against the stack base c85c64dcc1 (each the metric its `ok` line prints): class_excess_loc 16469 → 16476, max_class_loc 7468 → 7470, module_excess_loc 21556 → 21599 (raised; see `## Raise justification`). Against origin/main d42a3b3010 all three fall (16598 → 16476, 7487 → 7470, 21641 → 21599: `git diff origin/main -- tests/structure_budgets.json`), because the ledger driver re-recorded the merged file. `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff c85c64dcc1` at the head: `Architecture score: dS -0.0017 WORSENS (inadmissible: coord_footprint 2521->2524)`; the same +3 as at ad84a19b0f against 7920f64265 (2514 -> 2517).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py` at the head: `ALL 271 FEATURE CHECKS (MODEL SEAM) PASSED` (this part's section plus #4301's merged room-heat section).
- Scoped gate (`python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`, merge base d42a3b3010, so #4301's files count): `MODE: SCOPED -- 39 script(s) run, 3 scoped out`. Run at this head (`PYTHONPATH=tests/hastub`): `features.py` (`ALL 6489 FEATURE CHECKS PASSED`), `features_model.py` (`ALL 271`), `features_plan.py` (`ALL 355 FEATURE CHECKS (PLAN SEAM) PASSED`), `features_surface.py` (`ALL 787 FEATURE CHECKS (surface) PASSED`), `features_inputs.py` (`ALL 144 FEATURE CHECKS (inputs) PASSED`), `optimality.py` (`ALL 97 OPTIMALITY CHECKS PASSED`), `doc_claims.py` (`ALL 474 checks PASSED`, the 40-word comment ratchet included), `structure.py` (`STRUCTURE RATCHET PASSED`), `entities.py` (`1 of 3128 ENTITY CHECKS FAILED`, the stack's, see `## Red checks`). The rest of the 39 is left to CI.
- Vacuous probe at this head (`python3 vacuous_probe.py --repo . --head <S> --base c85c64dcc1 --body BODY.md`, S and the stack base as under `## Head`): before this body's re-run `VACUOUS-PROBE: FAIL -- 14 changed production file(s); rule A 0, B 0, C 2 (20 line revert(s), 1 hand-owed)`, the two being coordinator.py:4552 (renumbered from 4528 by the merges) and the hand-owed hybrid_source.py:415 (325 before the merges). Each of the 21 sites was re-run here (`## Mutation proof`). With this body: `VACUOUS-PROBE: PASS -- 14 changed production file(s); rule A 0, B 0, C 0 (20 line revert(s), 1 hand-owed)`. Control: with `--base` the main merge base instead of the stack base, the probe draws #4301's lines too (`rule A 0, B 0, C 42 (57 line revert(s), 1 hand-owed)`, 19 files).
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

Mandate 7761231887 (scope all).
Payments tried: the four law functions into `valve_store.py` (refused, an import cycle); a new module for the law (refused, a move that improves nothing, fixer.md step 17). Payments taken: the charging fold merged into `_fold_flow_lift` (one gate set and one attribution instead of a parallel `_fold_charge`; module −8, class −1); the hot-water evidence temperature moved out of the coordinator class into `flow_meter.dhw_reference_temp` beside `space_reference_cop` (module −2, class −1); `dhw_power_kw` collapsed onto `dhw_added_power_kw` at zero power (one inverse clip, measured bit for bit: `heat_per_cop_kw(params, 0.0)` is 0.0). The import cycle: `heat_per_cop_kw` lives in `thermal_model.py`, which imports `valve_store`. The remainder is the feature's own law, parameters and options row.
Architecture score: dS -0.0017 WORSENS (coord_footprint 2521 -> 2524, head 9a5286a91c against the stack base c85c64dcc1)

## Architecture score

- `coord_footprint` 2521 -> 2524 (2514 -> 2517 before the merges): the charging sample's one fold call and its two probe reads inside `_fold_flow_lift`, and the hot-water reference's observed flag; the separate `_fold_charge(coord, ...)` the previous WIP carried (2514 → 2520) is gone.

## Unpinned sites

`mutation_table.py --pin-killed --base origin/main` was not re-run by this seat: the previous seat's run (after the 14 stale marks were removed) passed the ledger check and was stopped at the harness's 2-hour ceiling during its baselines, before pinning. Each site below is the set prepr.sh's step 6d prints at this head (`ci_predict.py`, `PREDICT tests / mutation ADDED UNPINNED`, against origin/main d42a3b3010, so #4301's unmerged sites count), and each is dispositioned "pinned by mutation-autofix" (`ci-autofix.md`; its lane mutates `custom_components/`, which every site is in). The fix-line reverts and the probe's rule-C sites are killed above (`## Mutation proof`).

- custom_components/heatpump_optimizer/coordinator.py:984 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:984 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:987 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:987 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:999 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:999 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:4552 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:5354 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_charges.py:188 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1415 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1453 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1745 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1758 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:124 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:128 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:130 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:131 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:134 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:136 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:146 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:146 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:148 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:165 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:167 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:167 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:167 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:169 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:169 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:169 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:177 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:177 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:181 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:190 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:190 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:266 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:325 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:327 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:327 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:328 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:328 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:328 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:330 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:330 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:345 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:347 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:349 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:351 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:351 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:353 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/hybrid_source.py:415 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/optimizer.py:1244 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2263 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2666 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2677 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2677 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2684 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2691 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2692 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2693 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3369 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3369 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3627 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3627 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3627 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3628 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3629 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4351 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:34 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:42 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:42 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:45 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:45 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:56 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:56 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:58 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:58 RETURN_DEL: pinned by mutation-autofix

## Red checks

- `tests / coverage-ratchet`: red on #4301's commit 01d0862e04 (run 49982575584), an ancestor of this head through both merges: `Unable to download artifact(s): Artifact not found for name: coverage-json`, because that run's `tests / fast (3.14, 1/4)` failed before uploading it. No run of this head exists yet. Not this part's: the red is #4301's earlier head, read through the stack's ancestry. Cheaper detector: none; the ratchet only consumes the artifact of the job that failed, and that job's red is the earlier signal. Carry: dismissed: #4301's earlier head, superseded by f9d80df3c7
- `tests / mutation`: predicted red by prepr.sh's step 6d (`ci_predict.py`) for the 78 unpinned added sites listed under `## Unpinned sites`; no CI run exists yet for this head. Answer: mutation-autofix pins killed mutants of `custom_components/` on the pull request (`ci-autofix.md`). Cheaper detector: prepr.sh's step 6d, which already predicted it locally at no standing cost beyond the run itself; nothing further to build. Carry: dismissed: mutation-autofix's lane covers it
- `tests / fast (3.14)` (predicted, through `tests/entities.py`): at this head `1 of 3128 ENTITY CHECKS FAILED`, the check `every optional entity role is a setup slot or deliberately unpublished  [unplaced: ['room_source_a_flag_entity', 'room_source_a_power_entity', 'room_source_a_surface_entity', 'room_source_b_flag_entity', 'room_source_b_power_entity', 'room_source_b_surface_entity']; stale: []]`. The six keys are #4301's room-source options; the check is main's #4321 (merged at d42a3b3010). At the stack base c85c64dcc1 (main d42a3b3010 + #4301's f9d80df3c7, no line of this part) the same check fails with the same six keys: `1 of 3128 ENTITY CHECKS FAILED` (`PYTHONPATH=tests/hastub python3 tests/entities.py` in a worktree at c85c64dcc1). Not this part's: it lands on #4301 at its next merge of main. The two failures the previous seat named (the features-freeze span home, `_PaCoord`) no longer print. Carry: dismissed: #4301's head against main's #4321, under #4301's own repair seat

## Forward-carry

- P2 (coupling keys, provenance; the group's brief in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`) reads `charge_offset_space_k`; it starts from this part's merge. Carry: R11-OWNER-TWO-TANK-COUPLING-COP
- P3 (setup-tab editor) after P2. Carry: R11-OWNER-TWO-TANK-COUPLING-COP

## Friction

- prepr-closures: cost: prepr.sh ran with `PREPR_SKIP_CLOSURES=1` (owner ruling, round note); closures-autofix covers the pull request. Carry: dismissed: the standing ruling, no finding
- seat-timeouts: cost: `features.py`, `entities.py` and `mutation_table.py --pin-killed` were stopped at the harness's 30-minute background default on this 4-core host and re-run with a 2-hour bound; the figures above are the re-runs'. Carry: dismissed: the seat's own environment, no tree change
- mutant-timeout: cost: this seat's first `mutant_run.py --spec` with one command chaining four seam scripts printed `UNMEASURED NULL` (the unedited tree passed 600 s under the concurrent check suite); re-run per seam with `--timeout`, the results above. Carry: dismissed: the seat's own environment, no tree change
- fire-identity: contradiction: the fire body pins `git config user.name hpo-fixer`, the brief's standing terms say `tvofi`; commits carry hpo-fixer, the fire body's newer explicit line. Carry: dismissed: identity of the seat's commits only, the App authors the PR

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
