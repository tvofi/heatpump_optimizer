R11-OWNER-TWO-TANK-COUPLING-COP part P2 (design 62a8dc6759, sections 3 and 7; design verdict ba5e80c4 approve): the pipe coupling between the two tanks of `two_tank_4way`, and the wood ledger's provenance. P1 (the charging law, #4333) is this part's base; P3 (the setup-tab editor and test (e)) is the design's named later part and is not in this pull request. Stacked on P1's newest head 5902606f52 (handoff 9a5286a91c plus its relay's merge of origin/main), with #4301's repair handoff 082a7f7a28 and origin/main edecd2c82e merged; opened only after #4333 merges.

What changed, by owner seam:
- `valve_store.py` (the coupling's owner, pure): `coupling_flux_kw` (Q_x = phi·(Q_pump/s)·(T_out − T_wood), clipped at 0, at the two tanks' equilibrium C_eq·lead/dt and at the wood tank's 95 °C ceiling; elementwise), `coupling_phi` (learned, else V_w/(V_w+V_buf) as the capacity share), `tanks_coupled` (the gate: joined **and** inlet on the joining pipe), `two_tank_coupling_kw` (the model's call: None for separate tanks), `wood_coupling_kw` (the runtime ledger's call, same flux), `PLUMBING_ANSWERS` / `PLUMBING_LAYOUT` (the stored vocabulary).
- `thermal_model.py`: `ThermalParameters.tank_coupling` / `pump_inlet` (read from the entry options, an unknown value dropped to None) and `coupling_phi`; `_two_tank_rates` takes `q_x` (absent, not + 0.0, for separate tanks); the scalar two-zone step and its batch twin compute it once each from the step's own pump heat (the metered heat where a flow meter reads it); `pump_heat_now_kw` (metered, else the model's at the draw); the step records the wood draw and loss it used.
- `flow_lift.py`: `coupling_phi_sample`, `coupling_sample` (the wood tank's measured rate against the model's own draw and loss at the measured state, on a copy of the model), `CouplingShare` (windowed median, clipped to [0, 1], None below `FLOW_BIAS_MIN_SAMPLES`), persisted as `FlowCurveBias.coupling` under the flow-bias store's `coupling` key (absent restores empty); `FlowCurveBias.advance_coupling` / `fold_coupling`; `charge_fields` pushes `coupling_phi`. `store.py`: the key's schema.
- `external_heat.py`: `ExternalHeatObservation.plant` / `pump_heat_kw`; `account_provenance`, `pump_origin_after`, `fire_share_of` (module-level, pure); `ExternalHeatState.pump_origin_kwh` / `fire_share`; `free_heat_kw` booked × the fire share; both published only below share 1.
- `coordinator.py`: delegations only: the two new observation fields, and `advance_coupling` / `fold_coupling` inside `_fold_flow_lift` past its existing gates.
- `services.py` + `services.yaml` + `strings.json` + 6 translation files: `apply_topology` takes `tank_coupling` and `pump_inlet`, refused (`apply_topology_plumbing_layout`) on any layout but `two_tank_4way`, stored in the entry options beside the layout; `process_plant.py`: the process view's `templates.coupling` reads the stored answer.
- Docs: `docs/how-it-works.md` (tanks joined by pipes), `docs/configuration.md` (the two answers).

**Coupling keys, stable for R11-OWNER-SETUP-PROCESS-VIEW P2 and this group's P3:** entry-option keys `tank_coupling` (`separate` | `joined`) and `pump_inlet` (`buffer_bottom` | `joining_pipe`), written only by `apply_topology` with `layout: two_tank_4way`; constants `const.CONF_TANK_COUPLING`, `const.CONF_PUMP_INLET`, `const.TANK_COUPLINGS`, `const.PUMP_INLETS`, `valve_store.PLUMBING_ANSWERS`; read back as `ThermalParameters.tank_coupling` / `.pump_inlet` (None: unanswered); the process view publishes `plant.templates.coupling` = `{"tanks": <answer or "separate">, "typical": <unanswered>}` plus `"inlet"` once answered.

## Head

ba2494d8d898797c910a9229a35c97800921bf7a, measured on origin/main edecd2c82e02044f1836a99e06e00ba6779c11cf, stamped 2026-12-18T05:03Z; origin/main has since moved to 7aa72eeb80, and `git merge-tree --write-tree origin/main HEAD` against it exits 0 (no conflict), so no re-merge (brief). This part's own delta is e15d24e1ba..ba2494d8d8 (twelve commits, no rebase). e15d24e1ba is two merges over P1's newest head 5902606f52:
- c86be07532 merges #4301's repair handoff 082a7f7a28 (PR #4301's head 81616905e6 does not contain it). Conflicts, each read in the merged artifact: `config_flow.py` (the const import block: #4301's reflowed list taken, P1's `CONF_HEAT_PUMP_MAX_OUTLET_TEMP` re-added); `tests/features_surface.py` (both sides appended a section at the end; both kept, P1's first); `tests/golden/config_flow.json` (the find_setting option list: #4301's scenario-savings rows taken, P1's `heat_pump_max_outlet_temp` row kept at its place, both hunks); `tests/golden/claimed_drift.txt` (the merge driver refused, `CONFLICTING CLAIMS`; resolved as the union, then corrected in c73060dbec after `GOLDEN_MODE=drift` read the six coordinator lines stale, `6 STALE CLAIM(S) vs origin/main`, the fixtures byte-identical to main: those lines are now main's text, and the file differs from main's only by the stack's `config_flow` claim and #4301's note).
- e15d24e1ba merges origin/main edecd2c82e, no conflict, `env_drift.py --install-merge-driver` installed.

## Mutation proof

Each line is the fix's own revert, `mutant_run.py --probe --diff e15d24e1ba...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'python3 tests/<script>.py'` (`PYTHONPATH=tests/hastub`); `services.py:1191` and the three `thermal_model.py` lines 3929, 3950 and 4581 re-ran at the head ba2494d8d8 (renumbered by one since their first runs at e84bfd3d3f and 9f4e4c98f7); `external_heat.py:496` ran at e84bfd3d3f and `thermal_model.py:51` and `:2525` at c73060dbec, each line's text unchanged since:
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3950 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the scalar step without `q_x`: test (a)'s wood tank cools, red).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:4581 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the batch twin without `q_x`: the D12 parity row, red).
- `PROOF custom_components/heatpump_optimizer/external_heat.py:496 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit` (free heat booked without the fire share: test (d), red).
- `PROOF custom_components/heatpump_optimizer/services.py:1191 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (the options write without the answers: test (g), red).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:51 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the step without the coupling helper's import).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2525 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`_two_tank_rates` without `q_x`).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3929 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the step's wood draw and loss not cleared: it first SURVIVED, and the check "the step's wood draw and loss ... clear on a step without the wood tank" was added to kill it).
- `coordinator.py:984 LINE_REVERT` (the vacuous probe's rule C line, `heat_energy.dhw_share(a), coord._COP_CURVE_SHARE,` restored): equivalent, not run: the line now passes `share`, a local bound one line above to the same `heat_energy.dhw_share(a)`, so the revert computes the identical value and no check can kill it.

## Unpinned sites

`mutation_table.py --pin-killed --base origin/main` was not run by this seat (P1's seat met the harness's 2-hour ceiling on it over the same stack); each site below is the set prepr.sh's step 6d prints at this head (`ci_predict.py`, against origin/main edecd2c82e, so P1's (#4333) and #4301's unmerged sites count beside this part's). Each is dispositioned "pinned by mutation-autofix" (`ci-autofix.md`; its lane mutates `custom_components/`, which every site is in). This part's fix-line reverts are killed above (`## Mutation proof`); its learner (`flow_lift.coupling_sample`, `CouplingShare`, `coupling_phi_sample`) is driven by test (i), unbiased to 1e-9 at phi 0.3 and off by more than 0.01 with the draw dropped; its coordinator delegations call only functions pinned above.

- custom_components/heatpump_optimizer/coordinator.py:977 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:980 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:980 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:997 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:997 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:4551 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:5355 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1415 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1453 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1745 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1758 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:43 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:176 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:176 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:178 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:178 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:183 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:183 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:183 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:279 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:279 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:293 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:293 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:297 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:300 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:46 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:132 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:138 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:139 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:142 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:144 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:154 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:154 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:173 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:177 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:177 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:183 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:185 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:185 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:189 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:198 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:209 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:212 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:212 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:214 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:225 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:225 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:233 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:237 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:256 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:257 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:260 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:260 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:263 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:267 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:267 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:268 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:272 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:272 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:274 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:274 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:278 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:286 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:286 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:425 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:427 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:427 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:428 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:428 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:428 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:430 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:443 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:443 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:459 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:461 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:463 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:465 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:351 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:351 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:353 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/hybrid_source.py:415 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/optimizer.py:1244 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/process_plant.py:294 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1158 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1158 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2271 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2535 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2616 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2618 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2620 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2693 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2704 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2704 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2711 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2718 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2719 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2720 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3399 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3399 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3657 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3657 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3657 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3659 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4383 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:38 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:46 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:46 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:49 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:49 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:55 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:70 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:75 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:75 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:76 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:77 CLAMP_DROP*3: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:77 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:83 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:96 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:96 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:105 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:118 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:118 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:121 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:121 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:132 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:132 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:134 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:134 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1159 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1159 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2694 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2705 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2705 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2712 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2719 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2720 CLAMP_DROP*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2721 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3400 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3400 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3660 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4384 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:120 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:124 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:136 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:136 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:138 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:138 RETURN_DEL: pinned by mutation-autofix

## Null control

- No answer stored (every install today): `tanks_coupled` is False, `_two_tank_rates` takes `q_x=None` and returns the expression it had, so separate tanks keep their floats; checked bit for bit (`np.array_equal`) over a 12-step trajectory for `two_tank_4way` with `separate`, and with `joined` plus the inlet at the buffer's bottom, against the unanswered plan; `single_tank_valve` and `valve_upper_direct_slab` with the joined answers against none (features_model.py, section "D12 rows of the coupling").
- The pump-off row of a joined plan equals the unanswered plan bit for bit (Q_x is 0 with no pump heat, and `x − 0.0 == x`).
- The ledger: with no plant, and with separate tanks, the detector books today's `displacement × demand` exactly and publishes no `fire_share` / `pump_origin_kwh` key (features_inputs.py).
- `apply_topology` naming no answer writes no plumbing key (test (g)); the process view's unanswered template equals P1's `{"tanks": "separate", "typical": true}`.
- Goldens: no golden install sets either key; `tests/golden/claimed_drift.txt` names no fixture for this part (the union below is the stack's).

## D12 matrix

Axes reached (`python3 -I tools/audit/enumerate.py d12-cells`'s axes, design section 6), each row's expected behaviour and its test:

| axis, level | behaviour | test |
|---|---|---|
| layout `no_valve` | no valve, no tank of its own; the answers refused by `apply_topology` | (g) refusal (`single_tank_valve` row; same check, layout != `two_tank_4way`) |
| layout `single_tank_valve`, `valve_upper_direct_slab` | no wood tank; joined answers move nothing, bit for bit | features_model "D12 layout ..." (two rows) |
| `two_tank_4way` × separate / joined × inlet buffer-bottom / joining pipe | Q_x only for joined + joining pipe; the other three cells bit for bit the unanswered plan | (a); "D12 two_tank_4way, separate tanks or the inlet at the buffer's bottom" |
| buffer small / absent (the 35 L floor) | Q_x ≤ C_eq·lead/dt, the two tanks never cross their common temperature in a step | "coupling flux: ... capped at the tanks' equilibrium" |
| secondary heat: wood with its tank | fire share < 1 only while the coupling credits pump heat | (d), (d) perturbation |
| secondary heat: none, wood coil, generic external heat, PV | no wood tank modelled: `two_tank_modelled` False, no coupling, booking unchanged | (d) null control (no plant); the layout rows |
| fire on or fading while joined | the fire's heat and Q_x add in the wood tank; the batch twin equals the scalar step | "D12 joined with a fire" |
| mixing valve throttling / absent | absent: no two-tank step at all | layout `no_valve` row |
| supply entity absent / present | absent: offset 0, spread the 5 K prior, outlet = buffer; present: spread = learned offset | "coupling flux" (offset 0 rows); (i) at a 20 K offset |
| flow meter present / absent | present: the metered heat is Q_pump in Q_x and in the ledger; absent: the model's heat at the draw | (a) (metered 6 kW); (d) (heat given) |
| pump off; cooling | no pump heat: Q_x = 0 (clip), the pump-off row bit for bit; cooling's heat ≤ 0 gives none | "D12 joined: the pump-on rows warm ... the pump-off row"; "coupling flux: ... none ... with no pump heat" |
| zones one / two | `two_tank_4way` needs two zones; one zone: no two-tank step | layout rows |
| restart | the detector is not persisted: share 1, today's booking | (j) |

Not reached: DHW (none, separate tank, combi store, wood coil: the coupling acts on the space store only; P1 owns the hot-water law), emitters (the coupling sits between the tanks, upstream of the valve), control surface (no write added), `price_shape`, `grid_fee_mode`, the unit axes, `era`, `language`, the room-source slots: none reads an input this part touches.

## Figures

- `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED` after the re-records in 0b70558a09 and ba2494d8d8 (`git diff e15d24e1ba -- tests/structure_budgets.json`): class_excess_loc 16433 → 16457, max_class_loc 7451 → 7453, module_excess_loc 21562 → 21614; the merged base e15d24e1ba measures class_excess_loc 16434 (the +1 inherited from the stack's merges). See the raise justification section.
- `python3 tools/audit/archscore/score.py --diff e15d24e1ba` at the head: `Architecture score: dS +0.0000 NULL` (admissible: no metric rose). Before the payments it read `dS -8.6303 WORSENS (inadmissible: shared_inplace_writes 1->5; coord_footprint 2524->2530)`, then `dS -0.0265 WORSENS (inadmissible: literal_clone_copies 107->109)`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 285 FEATURE CHECKS (MODEL SEAM) PASSED`; `features_inputs.py`: `ALL 149 FEATURE CHECKS (inputs) PASSED`; `features_surface.py`: `ALL 831 FEATURE CHECKS (surface) PASSED`; `features_cycle.py`: `ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED`; `guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`; `typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED` (each at ba2494d8d8). At 53a5da579b: `features.py` `ALL 6489 FEATURE CHECKS PASSED`, `doc_claims.py` `ALL 475 checks PASSED` (the 40-word comment ratchet included); `features_plan.py`, `features_actuation.py`, `validate.py`, `ha_contract.py`, `wood_advisor.py`, `finite_boundary.py`, `edge.py`, `config_flow_steps.py`, `debug_collect.py` exit 0 at 0b70558a09. `entities.py` at 07fc514155 against the merged base e15d24e1ba in a second worktree: no FAIL line at the head that the base does not print (the `a3:*` rows fail at both, this container's stub). The rest of the scoped gate's 40 scripts (`closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 40 script(s) run, 2 scoped out`) is left to CI.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` at c73060dbec (production code since then differs only by the humidity argument of `pump_heat_now_kw`, which no golden install reaches: none sets the plumbing keys): `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`; every coord_* fixture `byte-identical to origin/main here`; `CLAIMED config_flow` (the stack's). Control: the run before c73060dbec printed `6 STALE CLAIM(S) vs origin/main`.
- Vacuous probe (`python3 vacuous_probe.py --repo . --head HEAD --base e15d24e1ba --body BODY.md`, the base this part's own delta starts at) at the head: `VACUOUS-PROBE: PASS -- 10 changed production file(s); rule A 0, B 0, C 0 (8 line revert(s), 0 hand-owed)`. Control: before the renumbered proofs were re-run the same command printed `FAIL -- ... C 4`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at the head: `PRE-PR: ba2494d8d898797c910a9229a35c97800921bf7a 00000000000000000 rc=0`.
- Test (a)'s energy residual (`_tc_step`, one sub-step of 0.05 h, metered 6 kW): below 1e-6 joined and separate (−1.0e-15 and −5.3e-16 at the measurement); the wood tank 30 → 30.67 °C joined, 30 → 29.56 °C separate.
- Section 5 / coupling-site enumerator at the head (`git grep -n "_two_tank_rates\|two_tank_active(\|free_heat_kw\|wood_energy_kwh\|two_tank_coupling_kw\|coupling_flux_kw\|wood_coupling_kw" -- custom_components/`): every rate call passes `q_x` (the scalar step and the batch twin, the two only callers); `free_heat_kw` is assigned in one place, × `fire_share`; the runtime ledger and the model both reach `coupling_flux_kw` (via `wood_coupling_kw` and `two_tank_coupling_kw`).

## Raise justification

Budgets raised: class_excess_loc +24, max_class_loc +2, module_excess_loc +52 (`git show 0b70558a09`, and `git show ba2494d8d8` for the last +1: the typed plumbing-field map `mypy --strict` needs in `services.py`).
Payments tried: six, each measured with `tests/structure.py` and `archscore/score.py --diff e15d24e1ba` before and after:
- The coupling gate and flux out of `ThermalModel` into `valve_store.two_tank_coupling_kw` (one call per rate site; `functions_cc_over_15` back to 25 from 26, `simulate_trajectory_batch` cc 40 → 39).
- `tanks_coupled` as a `valve_store` function, not a `ThermalParameters` property (−5 class lines).
- The ledger arithmetic out of `ExternalHeatDetector` into `account_provenance` (class +18 → +2), returning values rather than writing the detector's state (`shared_inplace_writes` 5 → 1, the base).
- The coordinator's two feeds as delegations into `flow_lift` / `thermal_model` (coordinator class +15 → +2; `coord_footprint` 2530 → 2524, the base).
- The plumbing vocabulary in `valve_store` rather than `services.py` or `topology.py` (`const_modules_over_50` 5 → 4, the base).
- The learner's methods named uniquely (`name_kept_members` 39 → 37, the base); one `field()` spec, not two (`literal_clone_copies` 109 → 107, the base).
Not taken: moving the rate change out of `thermal_model.py` (the rate expression is the step's own, shared by its batch twin by construction); splitting `ExternalHeatDetector` (a mechanical split, refused by fixer.md step 17).
This part alone (`score.py --diff e15d24e1ba` at the head): dS +0.0000 NULL, every score metric the work moved back at the base; three-dot against origin/main the stack's rises remain, answered under `## Architecture score`.
Architecture score: dS +0.8867 WORSENS

## Group carries

The six carries on this group in `dev/programme/rosters/wave-r11-groups.json` (`handoff/audit-r11-roster` bd7d4e55b2), by 0-based index:
- Carry 0 (the hot-water charge taper at the outlet limit): built in P1 (#4333), this part's base; nothing here.
- Carry 1 (the plumbing answers on the setup tab, saved through `apply_topology`): the stored half is built here. `apply_topology` validates `tank_coupling` / `pump_inlet` server side and stores them in the entry options beside the layout; the coupling reads those stored answers through `ThermalParameters`, never a second copy; an install that never saves one keeps its options (test (g)'s null control). The setup tab's editor that writes them, and test (e), are P3, the design's named split part.
- Carry 2 (from r11-owner-setup-process-view-p1, item 53bfc958): built here: `plant.templates.coupling` reads the stored answer (`"typical"` false once answered, `"inlet"` published once answered); unanswered it is still P1's `{"tanks": "separate", "typical": true}` (`features_surface.py`, "process view: the coupling template ...").
- Carry 3 (from r11-owner-setup-process-view-p1, item c1896141, the stored hot-water exchanger answer jacket | coil): not built in this part. It is setup-tab plumbing vocabulary the design's section 3 does not plan as a P2 key (it reuses the combi and wood-coil toggles for the hot-water kind), so it stays with P3, the part that edits every plumbing answer; `plant` reads the missing default until it lands.
- Carry 4 (from P1, item c43bbab5: P2 reads `charge_offset_space_k`): done: the coupling's outlet (`charging_outlet_c(T_buf, offset, ceiling)`) and its spread read it, the 5 K prior standing in below 0.5 K.
- Carry 5 (from P1, item 7667dca2: P3 after P2): P3 stacks on this handoff.

## Red checks

- `budget-raise-gate`: red by design until the owner's approving review at the head, because this pull request raises three structure caps (`tests/structure_budgets.json`, commit 0b70558a09; the raise justification section), under mandate 7761231887 (scope all). Not a defect: no cheaper detector is owed; the raise was measured before the push by `tests/structure.py`, whose run is the gate's own input, at no standing cost added.
- `tests / mutation`: predicted red on the added sites listed under `## Unpinned sites` until `mutation-autofix` pins them (`ci-autofix.md`); the fix lines' own reverts are killed (`## Mutation proof`). No cheaper detector: prepr.sh's step 6d already predicts this red locally before the push, at its existing cost.
- `arch-score / arch-score`: inherited from P1 (#4333), red at its head 5902606f52 with `dS +0.8867 WORSENS (inadmissible: coord_footprint 2493->2524; params_over_10 6->8)`; `score.py --diff origin/main` at this head prints the same two rises, the same figures, and `--diff e15d24e1ba` (this part alone) prints `dS +0.0000 NULL`. Each rise is answered under `## Architecture score`. No cheaper detector: the score is already run locally (`score.py --diff`) before the push.
- `tests / coverage-ratchet`: red at #4333's head 5902606f52 (`FAIL every module >= 95.0 %  (1 below)`), before this part; not re-measured locally (the coverage lane is CI-only here). Whether this part moves the module below is read from CI at this head; this part's new functions are each driven by a check listed under `## D12 matrix`.
- `tests / fast (3.14)`: red at #4333's head on `stress.py` (`heavy_old/winter: 1333570 production calls against the baseline's 1258743 = 1.059x`, P1's charging law; this part adds no call on a separate-tanks plan, `## Null control`) and on `entities.py` (`AttributeError: 'FakeCoordinator' object has no attribute 'entry'`, the stack's). Both are #4333's to repair; this head inherits them.

## Architecture score

- `coord_footprint` 2493 -> 2524: the stack's, P1's (#4333) charging-law folds and #4301's room-source wiring; this part's own delta holds it at 2524 (its two feeds are delegations).
- `params_over_10` 6 -> 8: the stack's (#4333, #4301); this part adds no function over ten parameters (`FlowCurveBias.fold_coupling` takes eight).

## Forward-carry

none

## Friction

- frugal-routing: cost: the routing guard refused inline reads past five per prompt for the whole session (a read of a file just edited counted), so discovery and three implementation slices went to subagents whose code then needed the structural payments above. Carry: dismissed: a session-environment guard, not a repository rule.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
