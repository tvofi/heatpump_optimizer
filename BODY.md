R11-OWNER-TWO-TANK-COUPLING-COP part P3 (design 62a8dc6759, sections 3, 6 and 7, "Split": P3 is the setup-tab editor, `tests/card.mjs`, test (g); design verdict ba5e80c4 approve): the card's setup tab edits every plumbing answer on the Process view drawing and saves it through `apply_topology`, and the separate hot-water tank's exchanger answer (roster carry 3, item c1896141) becomes a stored, validated key. Stacked on P2's handoff ba2494d8d8 (#4301 and R11-OWNER-SETUP-PROCESS-VIEW P2 8d7ac4a001 merged in, per the dispatch brief); this part's own delta is `git diff d53c2abbf1...HEAD`.

What changed, by owner seam:
- The card (`www/heatpump-optimizer-card.js`): on the setup tab's Process view an admin sees one button group per plumbing answer the coordinator's plant publishes (`plumbingAnswers`: the coupling's two answers only where `plant.templates.coupling` exists, i.e. `two_tank_4way`; the exchanger only on a `dhw_tank` part with an exchanger, i.e. a separate tank), each unanswered answer shown at its typical value and marked typical. A click is an unsaved edit that redraws the plant at once (`plumbingDrawn`); **Save plumbing** sends only the changed answers with the stored layout through `apply_topology`, the same call the tank toggles use (`SetupPage.applyTopology`, now the tab's one write for both). Never a second store, never the options flow (owner ruling 2026-12-15).
- `process_plant.py` (the plant that reads the answer): `CONF_DHW_EXCHANGER` / `DHW_EXCHANGERS` / `DHW_ANSWERS`, and `dhw_answers_refused` (pure: a jacket or a coil exists only on a separate tank, as the write leaves hot water on or off). `_add_dhw` draws the stored exchanger, `typical` false once answered; unanswered it is today's `coil, typical`.
- `services.py` (the HA glue): the schema accepts `dhw_exchanger` (`coil` | `jacket`); `_refuse_plumbing` holds both refusals (the two-tank answers off `two_tank_4way`, unchanged; the exchanger off a separate tank, new key `apply_topology_exchanger_tank`) and `handle_apply_topology` stores the answer in the entry options beside the layout. `services.yaml`, `strings.json` and six translations carry the field and the refusal; `docs/configuration.md` documents the answer and **Save plumbing**.

## Head

cc2ccc3f4f91155a66dd29c26ccfac89ce919b06, measured on origin/main 88f91c73b84722dd7296e08ee3b7695c35e15279, stamped 2026-12-18T15:49Z.
- 4f662ffeea merges PR #4301's head e0c1f89a2d into P2's handoff + the process-view P2 merge (8d7ac4a001, no conflict). Conflicts, each read in the merged artifact: `tests/golden/claimed_drift.txt` (both sides' `config_flow` claim lines joined into one line, #4301's text plus P1's `heat_pump_max_outlet_temp (ADD-ONLY)`); `tests/golden/config_flow.json` (#4301's side taken, then `golden.py --record --only config_flow`: the only difference from #4301's head is P1's `heat_pump_max_outlet_temp` field, ADD-ONLY, as P1 claimed).
- d53c2abbf1 merges origin/main (no conflict), `env_drift.py --install-merge-driver` installed.
- 312f352efc, 19fd4b647a, 65b3dc3933, c217a081e1, 464938100c, 44fbb4109e, cc2ccc3f4f: this part.

## Mutation proof

Each `mutant_run.py --probe --diff d53c2abbf1...HEAD --mutant '<site>' --cmd 'python3 tests/features_surface.py'` (PYTHONPATH=tests/hastub):
- `PROOF custom_components/heatpump_optimizer/services.py:33 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:184 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:185 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:187 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:200 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:193 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1144 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1153 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1179 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:254 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:185 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:176 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:177 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:178 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:186 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/process_plant.py:196 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:253 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1146 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1154 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:1176 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

Card (no Python line, mutated by hand, the design's test-(e) perturbation): deleting the `hass.callService("heatpump_optimizer", "apply_topology", data)` line in `SetupPage.applyTopology` turns `node tests/card.mjs` red: `FAIL  (e) plumbing editor: Save calls apply_topology with the stored layout and only the changed answer, then clears the edit`, rc=1 (the next (e) check then throws on the empty call list). Restored: `ALL CARD CHECKS PASSED`.

## Unpinned sites

- Python: none. `mutant_run.py --list --diff d53c2abbf1...HEAD` draws 20 mutants on the added lines of `services.py` and `process_plant.py`; each is probed above and each prints `PROOF` (20 of 20; a survivor would print `SURVIVED <site>` and exit 1).
- The card's added lines (`plumbingAnswers`, `plumbingDrawn`, `plumbingBarHtml`, `SetupPage.plumbingHtml` / `persistPlumbing` / `applyTopology` / `storedLayout`, the two `attach` listeners) are not drawn by `mutant_run.py` (Python only); each is pinned by a named test (e) check in `tests/card.mjs`: the answer offer by the census, the drawing by the two "redraws … as the stored answer will" checks, the payload and the cleared edit by "Save calls apply_topology …", the admin gate by "absent … for a non-admin", the listeners by the card's own "the census drove a listener from every addEventListener site" (the `setup+process_view` fixture). The write itself is the hand mutant above.

The stack's sites. `mutation_table.py --pin-killed --base origin/main` was started at the head and stopped after about 70 minutes still driving the stack's coordinator mutants (`PIN KILLED -- 148 new unpinned site(s) against 3f85f410e7 to drive`; P1's seat met the harness's 2-hour ceiling on the same stack), so it pinned nothing. Each site below is the set prepr.sh's step 6d prints at this head (`ci_predict.py` against origin/main 3f85f410e7, so P1's, P2's, #4301's and the process view's unmerged sites count beside this part's). Seven are this part's lines (`process_plant.py:184`, `:187`, `:193`, `:201`; `services.py:1144` twice, `:1153`; `process_plant.py:311` is P2's): each is killed by `tests/features_surface.py` (the `PROOF` probes above, and a `BOOLOP` on the same predicate as a `GUARD_OFF` probed there), but no ledger row pins it yet. `mutation_table.py --pin-killed --base d53c2abbf1` (this part only) reported `PIN KILLED -- 7 new unpinned site(s) against d53c2abbf1 to drive` and then timed out at 3500 s while re-running the scoped scripts' baselines (`features.py` alone took 924 s), so it pinned nothing either. Each is dispositioned "pinned by mutation-autofix" (`ci-autofix.md`; its lane mutates `custom_components/`, which every site is in).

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
- custom_components/heatpump_optimizer/optimizer.py:1244 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/process_plant.py:184 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/process_plant.py:187 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/process_plant.py:193 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/process_plant.py:201 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/process_plant.py:311 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1144 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1144 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1153 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2271 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2535 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2616 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2618 GUARD_OFF: pinned by mutation-autofix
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
- custom_components/heatpump_optimizer/thermal_model.py:3659 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3660 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4384 GUARD_OFF: pinned by mutation-autofix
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
- custom_components/heatpump_optimizer/valve_store.py:120 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:124 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:136 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:136 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:138 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:138 RETURN_DEL: pinned by mutation-autofix

## Null control

- An install that never opens the editor: nothing writes (a click is a local edit; `apply_topology` runs only on Save: test (e) counts exactly one call after a click and a Save), and its drawing is the published plant: `plumbingDrawn(plant, {}) === plant` over every cell of `tests/plant_cells.py` (test (e) census, count in `## Figures`).
- `apply_topology` naming no exchanger writes no `dhw_exchanger` key, and the plant then reads `coil, typical` exactly as before this part (`features_surface.py`, "(g) null control: a save naming no exchanger ...").
- A non-admin sees no editor and the same drawing as the admin (test (e)).
- Goldens: no golden install sets `dhw_exchanger`; `GOLDEN_MODE=drift GOLDEN_REF=d53c2abbf1 PYTHONPATH=tests/hastub python3 tests/golden.py` prints `NO UNCLAIMED DRIFT: 57 scenario(s) checked against d53c2abbf1` and `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` (an unanswered plant moving would print an unclaimed `coord_*` drift: every coord fixture carries `setup_topology.plant`).
- Claim files: `git diff d53c2abbf1 HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing (this part claims nothing; the stack's claims are P1's and #4301's, joined in the merge above).

## D12 matrix

Axes this part reaches: the layout, the two-tank plumbing answers, the hot-water kind, the wood tank's presence, and the control surface's admin gate. Each row's behaviour is checked by name:

| row | behaviour | check |
|---|---|---|
| `two_tank_4way` × tanks separate / joined × inlet buffer_bottom / joining_pipe (8 `two tank + tanks …` cells, with and without wood coil) | coupling and inlet offered; joining the tanks draws what the stored `joined` answer draws; moving the inlet to the joining pipe draws the inlet tee the stored answer draws; Save sends only the changed key | `card.mjs` "(e) plumbing editor: joining the tanks …", "(e) … moving the inlet …", "(e) … Save calls apply_topology …", census |
| `no_valve`, `single_tank_valve`, `valve_upper_direct_slab` (every product cell) | no coupling or inlet answer offered; the service refuses them there | census; `features_surface.py` "(g) the plumbing answers are refused outside two_tank_4way" (P2) |
| hot water none | no exchanger offered; an exchanger answer is refused | census; "(g) the exchanger answer is refused on every tank but a separate one" (no hot-water tank arm) |
| hot water separate tank with diverter × jacket / coil | exchanger offered, typical coil; jacket drawn and saved; stored on any layout | "(e) … answered jacket …", "(g) apply_topology stores the separate tank's exchanger answer …", "(g) … stored on single_tank_valve" |
| hot water combi store (every `combi <kind>` cell) | no exchanger offered or drawn; refused | census; "(g) … refused …" (combi arm); "an unrecognised stored exchanger reads as the typical coil; a combi store draws none" |
| hot water wood coil (`separate + wood coil`, `two tank + wood coil`) | the tank stays separate: exchanger offered | census (offered iff the tank's variant is separate) |
| a write that switches hot water off / on with the answer | refused off; accepted on, in the same write | "(g) … the same call switches the tank off" arm; "(g) a call that switches the separate tank on …" |
| no wood tank (`single_tank_valve` + separate hot water) | exchanger only, no coupling answer | census; "(g) … stored on single_tank_valve" |
| control surface: admin / non-admin | editor only for an admin; drawing identical | "(e) plumbing editor: absent on a layout with no answer to give, and for a non-admin …" |
| unanswered install | separate, buffer bottom, coil, each typical | "(e) plumbing editor: an unanswered install shows …" |

Not reached, each because the editor and the stored answer read nothing of it: buffer size or absence (the coupling's physics is P2's, unchanged), secondary heat other than the wood tank, mixing-valve mode (only through which layouts are valid, unchanged), every optional sensor, emitters, zones beyond what `two_tank_4way` requires, cooling, price, units, era, language (the six languages' new strings are checked by the card's existing string checks).

## Figures

Gate scope: `python3 tests/closure.py select --diff d53c2abbf1 --workdir $D` (this part's own delta): `MODE: SCOPED -- 35 script(s) run, 8 scoped out`. Against `$(git merge-base origin/main HEAD)` the same command prints `MODE: FULL` (the stack's `tests/closure.py` change), so the scoped figures below are this part's. Each script run with `PYTHONPATH=tests/hastub` at 65b3dc3933 (production code unchanged since; later commits touch only `tests/features.py` and the D6 harness output), `tests/stress.py` left to CI:
- 31 of the 35 exit 0, among them `features_surface.py` `ALL 836 FEATURE CHECKS (surface) PASSED`, `card.mjs` `ALL CARD CHECKS PASSED` (950 plant cells in the test-(e) census, from `tests/plant_cells.py`), `config_flow_steps.py` `ALL 1021 checks PASSED`, `features_plan.py` 355, `features_model.py` 289, `features_inputs.py` 149, `guard_pins.py` 602, `structure.py` `STRUCTURE RATCHET PASSED`, `golden.py` (drift, `GOLDEN_REF=d53c2abbf1`) `NO UNCLAIMED DRIFT: 57 scenario(s)`.
- `features.py`: `1 of 6489 FEATURE CHECKS FAILED` ("every raised exception key exists in strings.json and every translation": the new refusal key was missing from the test's `_ET_KEYS` registry); registered in 464938100c, rerun `ALL 6489 FEATURE CHECKS PASSED`.
- `harness_headers.py`: `1 of 112 HARNESS HEADER CHECKS FAILED` ("the executed harnesses leave their committed output byte-identical": `dev/audit/rounds/round4/D6/claims.{json,md}`, relative links 113 → 114); the same regeneration at the merged base moves the same two files (the stack's docs), so c217a081e1 commits the generator's output; rerun `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `entities.py` and `card_drift.mjs`: inherited, `## Red checks`.
- Browser lane (no scope selects it; the card changed): `NODE_PATH=/opt/node22/lib/node_modules PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers node tests/card_browser.mjs`: `ALL BROWSER CHECKS PASSED` (122 `ok` lines), rc=0.
- Structure: `python3 tests/structure.py` at the merged base d53c2abbf1 `STRUCTURE RATCHET PASSED`; at the head `STRUCTURE RATCHET PASSED`. The first cut breached three caps (`const_modules_over_50 5 > 4`, `functions_cc_over_15 26 > 25`, `module_excess_loc 21608 > 21603`); paid, not raised: the exchanger vocabulary and its tank rule moved out of `const.py` (past `MODULE_LOC_LIMIT`, so +5 lines priced) and `services.py` (const fan-out 52 > 50) into `process_plant.py`, the module that draws it; the two refusals into `services._refuse_plumbing`, which brought `handle_apply_topology` back from cc 16 to 15 (`structure.cyclomatic_complexity` over every function, base against head: the only row that moved).
- Architecture: `python3 tools/audit/archscore/score.py --diff d53c2abbf1`: `dS +0.0000 NULL` at the head (`## Architecture score`).
- Mutation: `mutant_run.py --list --diff d53c2abbf1...HEAD` draws 20 mutants; 20 `PROOF` (`## Mutation proof`).
- Vacuous probe (`python3 vp.py --repo . --head HEAD --base d53c2abbf1 --body BODY.md`, `proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`. Its control does not separate here: the same body with every `PROOF` line removed also prints `PASS ... (0 line revert(s))`, because the probe draws no line revert on this diff (the one `LINE_REVERT` site is an import line); the mutation evidence is the 20 probes above, each of which exits 1 on a survivor.
- Census enumerator (fixer.md step 8): the rule is `plumbingAnswers` run over every cell `tests/plant_cells.py` emits (`d12-installs` plus layout × zones × wood × hot-water kind × buffer × valve, plus the `minimal` and `two tank` toggles), asserting the offered key set equals {coupling, inlet} iff the layout is `two_tank_4way` and {exchanger} iff the plant's `dhw_tank` is `separate`; its own precondition `pvCells.length > 0` is asserted. Null control, run: with the `two_tank_4way` term dropped from the expectation (`const want = [...([]), …`), `card.mjs` prints `FAIL  (e) plumbing editor census: over 954 cells …` (measured while `plant_cells.py` still carried two exchanger toggles, since dropped) with `d12-installs F: dhw_exchanger,pump_inlet,tank_coupling != dhw_exchanger | d12-installs F - dhw: pump_inlet,tank_coupling !=  | …`, rc=1.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at the head: `PRE-PR: cc2ccc3f4f91155a66dd29c26ccfac89ce919b06 00000000010000000 rc=1`: one refusal, `CI PREDICT: 1 predicted red(s) on tests / closures` (`UNDER-SCOPED tests/plant_cells.py: read by 1 script(s) whose closure omits it (tests/entities.py)`), the stack's arm (`## Red checks`), for which this seat stopped with a question on `handoff-wip/r11-owner-two-tank-coupling-cop-p3` (BLOCKED.md); every other step `ok` or `skip`. Control: the run before the doc_claims re-derive printed the same arm for two scripts (`tests/doc_claims.py, tests/entities.py`).

## Raise justification

This part raises no cap: `git diff d53c2abbf1 HEAD -- tests/structure_budgets.json` prints nothing. Three-dot against origin/main the diff carries the stack's raise (P2, commits 0b70558a09 and ba2494d8d8; prepr.sh reads `module_excess_loc: 21589 -> 21603`), whose payments P2's body lists. Budgets raised: none by this part; the stack's `module_excess_loc` raise is P2's.
Payments tried: this part's own, each measured with `tests/structure.py` before and after, all taken, so it stays under every cap: the exchanger vocabulary and tank rule moved from `const.py` (past `MODULE_LOC_LIMIT`) and `services.py` (const fan-out 52 > 50) into `process_plant.py` (`module_excess_loc` 21608 → 21603, `const_modules_over_50` 5 → 4, both the base's); the two refusals into `services._refuse_plumbing` (`functions_cc_over_15` 26 → 25, the base's); the card's save path folded into `SetupPage.applyTopology` (`card_clone_copies` 102 → 100, the base's). `score.py --diff d53c2abbf1` (this part alone) prints dS +0.0000 NULL; three-dot against origin/main the stack's rises remain, answered under `## Architecture score` and in P2's body.
Architecture score: dS +0.8867 WORSENS

## Group carries

The carries on this group in `dev/programme/rosters/wave-r11-groups.json` (`handoff/audit-r11-roster` 8d28d48e18), by 0-based index:
- Carry 1 (owner ruling 2026-12-15, the plumbing answers on the setup tab, saved through `apply_topology`): built. P2 stored `tank_coupling` / `pump_inlet`; this part adds the editor that writes them and the exchanger answer, all on the Process view drawing, saved through the one `apply_topology` call; test (e) and its census; the null control above.
- Carry 3 (from r11-owner-setup-process-view-p1, item c1896141, the stored hot-water exchanger answer): built. `dhw_exchanger` (`coil` | `jacket`; separate tank only; missing = coil) is validated and stored by `apply_topology`, refused on any other tank, read by `plant` (`process_plant._add_dhw`), and edited on the setup tab.
- Carry 5 (from r11-owner-two-tank-coupling-cop-r4-1217, item 7667dca2, P3 after P2): this part, stacked on P2's handoff ba2494d8d8.

## Red checks

Owed set: `python3 tools/audit/seat/merge_train.py owed-reds` at the head. Predicted from local runs of the scoped gate (`## Figures`); no pull request exists yet, so no CI red is read.
- `tests / fast (3.14)`: `tests/entities.py` prints `3 of 3222 ENTITY CHECKS FAILED`, the three `R11 N-confounded-learner barrier` checks (census and two controls); the merged base d53c2abbf1 prints the same three, the same text (`entities.py` run there): inherited from the stack's learner changes (P1/P2), and this part touches no learner, meter consumer or store write. `tests/card_drift.mjs` exits 1 with 49 unclaimed drifting states against origin/main; the same run at the merged base prints a report byte-identical to the head's once the temp paths and timestamps are masked (`diff -q` → identical), so the drift is the stack's card CSS (the process-view P2), and this part moves no `card_drift` state. Both are the predecessors' to repair; no cheaper detector is owed by this part.
- `tests / closures`: prepr.sh's CI predict named one arm at 464938100c, `UNDER-SCOPED tests/plant_cells.py: read by 2 script(s) whose closure omits it (tests/doc_claims.py, tests/entities.py)`. `./tests/derive_closures.sh --single tests/doc_claims.py` repaired the first (44fbb4109e); `tests/entities.py` cannot be re-derived while its three inherited checks fail (`derive_closures.sh` refuses the failed run and `closure.py autofix --partial` prints `AUTOFIX: skip-failed-recording`), so the arm was removed at its cause: `tests/plant_cells.py` is no longer changed (the jacket cell test (e) compares against is built in `card.mjs` from `plant_cells.TWO_TANK` plus the key). Cheaper detector: prepr.sh's CI predict, which caught it before the push.
- `tests / coverage-ratchet`: red at P1's (#4333) head (`FAIL every module >= 95.0 %  (1 below)`), before this stack's later parts; not re-measured locally (the coverage lane runs in CI only here). This part's new Python functions (`process_plant.dhw_answers_refused`, `services._refuse_plumbing`) are each driven by every arm of the `(g)` exchanger checks, and the card is outside the Python coverage lane. Cheaper detector: none; the coverage lane is the gate that measures it.
- `budget-raise-gate`: red until the owner approves at the head, for the stack's raise (prepr.sh reads `tests/structure_budgets.json: module_excess_loc: 21589 -> 21603` three-dot against origin/main; P2's commits 0b70558a09 and ba2494d8d8), under mandate 7761231887 (scope all); this part raises nothing (`git diff d53c2abbf1 HEAD -- tests/structure_budgets.json` prints nothing). No cheaper detector: `tests/structure.py` measured it before the push.
- `tests / mutation`: predicted red on the stack's added sites listed under `## Unpinned sites` until `mutation-autofix` pins them (`ci-autofix.md`); this part's 20 drawn mutants are killed (`## Mutation proof`). No cheaper detector: prepr.sh's step 6d already predicts this red locally before the push.
- `arch-score / arch-score`: predicted red three-dot against origin/main, the stack's (P1 #4333's `coord_footprint` and `params_over_10` rises, as P2's body answers them); `score.py --diff d53c2abbf1` (this part alone) prints `dS +0.0000 NULL` (`## Architecture score`). No cheaper detector: the gate's own instrument runs locally at its existing cost and was run before the push.

## Architecture score

`python3 tools/audit/archscore/score.py --diff d53c2abbf1` at the head (this part alone): `Architecture score: dS +0.0000 NULL`. Before the payment it read `dS -0.0283 WORSENS (inadmissible: card_clone_copies 100->102)`: the new save path copied `persistTanks`' try/catch tail and its layout read; folding both writes into `SetupPage.applyTopology` and the read into `storedLayout` removed both copies. Three-dot against origin/main the stack's rises (P1, P2, #4301) remain as their own bodies answer them.

## Forward-carry

none

## Friction

- ci-autofix.md: cost: the scoped `tests / closures` arm `UNDER-SCOPED tests/plant_cells.py` for `tests/entities.py` is the stack's (`plant_cells.py` changes three-dot in the process-view P2), and neither this seat nor closures-autofix can repair it while `entities.py` fails its three inherited checks (`derive_closures.sh --single` refuses the failed run; `closure.py autofix --partial` prints `AUTOFIX: skip-failed-recording`); prepr.sh ran with `PREPR_SKIP_CLOSURES=1` (brief). Carry: dismissed: repaired when the predecessor whose learner change fails `entities.py` lands its fix, and the arm then re-derives in CI.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
