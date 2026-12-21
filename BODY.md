R11-OWNER-TWO-TANK-COUPLING-COP parts P1 and P2 in one pull request (design 62a8dc6759, sections 3 and 7; design verdict ba5e80c4 approve). P1 is one charging law at the pump outlet: a store is priced at store + charging offset, capped at the pump's maximum outlet, and every hot-water power<->heat conversion runs through one forward/inverse pair, bounded by the taper above ceiling − offset. P2 is the pipe coupling between the two tanks of `two_tank_4way`, and the wood ledger's provenance. P3 (the setup-tab editor and test (e)) is the design's named later part and is not in this pull request; it stacks on this head. The orchestrator carries P1 and P2 here under mandate 7761231887 (ruled 2026-12-18T11:53Z, a workaround that merges stacked parts). P2's handoff ba2494d8d8 descends from P1's head 5902606f52, so the update is a fast-forward of this branch. Stacked on #4301 (R11-OUTSIDE-WOOD-MASONRY-HEATER); merges after #4301.

What changed, by owner seam, P1 (the charging law):
- `valve_store.py`: `charging_outlet_c`, `dhw_heat_cap_kw`, `CHARGE_OFFSET_MIN_K` (pure).
- `thermal_model.py`: `ThermalParameters.charge_offset_space_k` / `charge_offset_dhw_k` / `pump_max_outlet_c` (from_config: the ceiling key and `flow_lift.charge_offset_priors`); `marginal_cop` applies the outlet for `"buffer"` and `"dhw"`; both scalar steps and `optimizer._reference_cop` route through `marginal_cop`; `_batch_cop` applies the helper to the tank; the hot-water law `dhw_cap_per_cop_kw` / `dhw_heat_kw` (forward) / `dhw_added_power_kw` (inverse; `dhw_power_kw` is its top-up from zero power); `dhw_charge_kw` and `extend_dhw_temps` call the forward law; `simulate_dhw_step` clips the pump's heat at the ceiling.
- `dhw_planner.py`, `dhw_charges.py`: every section-5 TT/T site through the law.
- `flow_lift.py`: priors, the `ChargeOffset` learner, `FlowCurveBias.charge_space` / `charge_dhw` (persisted in the flow-bias store), `fold_charge`; `flow_meter.observe_water` passes the return; `flow_meter.dhw_reference_temp` (the hot-water evidence temperature).
- `coordinator.py`: the charging sample folded inside `_fold_flow_lift`, past its shared gates; the offsets pushed per cycle; the setpoint ranking and the hot-water COP reference through the law.
- `heat_price.space_cops`, `hybrid_source._cops_at_tank`: priced through `marginal_cop("buffer", ...)` (section 5 siblings found at the fix head).
- `config_flow.py` + 7 translation files: the pump's maximum outlet temperature on the options flow's thermal-model page.
- Docs: `docs/how-it-works.md` (the charging outlet), `docs/configuration.md` (the option row).

What changed, by owner seam, P2 (coupling and provenance):
- `valve_store.py` (the coupling's owner, pure): `coupling_flux_kw` (Q_x = phi·(Q_pump/s)·(T_out − T_wood), clipped at 0, at the two tanks' equilibrium C_eq·lead/dt and at the wood tank's 95 °C ceiling; elementwise), `coupling_phi` (learned, else V_w/(V_w+V_buf) as the capacity share), `tanks_coupled` (the gate: joined **and** inlet on the joining pipe), `two_tank_coupling_kw` (the model's call: None for separate tanks), `wood_coupling_kw` (the runtime ledger's call, same flux), `PLUMBING_ANSWERS` / `PLUMBING_LAYOUT` (the stored vocabulary).
- `thermal_model.py`: `ThermalParameters.tank_coupling` / `pump_inlet` (read from the entry options, an unknown value dropped to None) and `coupling_phi`; `_two_tank_rates` takes `q_x` (absent, not + 0.0, for separate tanks); the scalar two-zone step and its batch twin compute it once each from the step's own pump heat (the metered heat where a flow meter reads it); `pump_heat_now_kw` (metered, else the model's at the draw); the step records the wood draw and loss it used.
- `flow_lift.py`: `coupling_phi_sample`, `coupling_sample` (the wood tank's measured rate against the model's own draw and loss at the measured state, on a copy of the model), `CouplingShare` (windowed median, clipped to [0, 1], None below `FLOW_BIAS_MIN_SAMPLES`), persisted as `FlowCurveBias.coupling` under the flow-bias store's `coupling` key (absent restores empty); `FlowCurveBias.advance_coupling` / `fold_coupling`; `charge_fields` pushes `coupling_phi`. `store.py`: the key's schema.
- `external_heat.py`: `ExternalHeatObservation.plant` / `pump_heat_kw`; `account_provenance`, `pump_origin_after`, `fire_share_of` (module-level, pure); `ExternalHeatState.pump_origin_kwh` / `fire_share`; `free_heat_kw` booked × the fire share; both published only below share 1.
- `coordinator.py`: delegations only: the two new observation fields, and `advance_coupling` / `fold_coupling` inside `_fold_flow_lift` past its existing gates.
- `services.py` + `services.yaml` + `strings.json` + 6 translation files: `apply_topology` takes `tank_coupling` and `pump_inlet`, refused (`apply_topology_plumbing_layout`) on any layout but `two_tank_4way`, stored in the entry options beside the layout; `process_plant.py`: the process view's `templates.coupling` reads the stored answer.
- Docs: `docs/how-it-works.md` (tanks joined by pipes), `docs/configuration.md` (the two answers).

**Coupling keys, stable for R11-OWNER-SETUP-PROCESS-VIEW P2 and this group's P3:** entry-option keys `tank_coupling` (`separate` | `joined`) and `pump_inlet` (`buffer_bottom` | `joining_pipe`), written only by `apply_topology` with `layout: two_tank_4way`; constants `const.CONF_TANK_COUPLING`, `const.CONF_PUMP_INLET`, `const.TANK_COUPLINGS`, `const.PUMP_INLETS`, `valve_store.PLUMBING_ANSWERS`; read back as `ThermalParameters.tank_coupling` / `.pump_inlet` (None: unanswered); the process view publishes `plant.templates.coupling` = `{"tanks": <answer or "separate">, "typical": <unanswered>}` plus `"inlet"` once answered.

## Head

`2bec071e671e9ad13b2889659e8337974112e893` (repair stale-step-1221, seat fixer-r11-owner-two-tank-coupling-cop-r4-1217) is six commits on the PR head `b48b40157b0549a7135a7af1c9e385f1536443b8`, measured on origin/main `fd64c3bec2`, stamped 2026-12-21T00:28Z; `git merge-tree --write-tree origin/main HEAD` exits 0 (two `LEDGER-MERGE` driver resolutions of `dev/audit/rounds/round4/D6/claims.*`, no conflict), so no main merge. It answers the ef8113ba84c9 block (class-open, `tests/class_ratchet.py` `N-stale-step-actuation: seams=31 above its recorded 30`). Cause: `_fold_flow_lift`'s coupling fold read `_interval_measured_heat_kw(coord)`, whose split is `coord._commanded_split()` (the step the last solve cut, reading `_current_action`), while every other read in the function takes the closing interval's `split`; on a step boundary into a hot-water step the closing space interval's measured heat reached `fold_coupling` as `None`. The read is now `measured = meter.interval_space_heat_kw(coord._flow_bias.heat_output_kw, split)` on `meter = heat_energy.meter_of(coord)`, the one meter the function's attribution also reads: the same substitution rule (`HeatMeter.interval_space_heat_kw`) on the interval's own split. The curve call reads the `st` the function already bound. The curve gate keeps `heat_energy.dhw_share(a)` in its branch test: a831507f86 read the bound `share` there, and `tests/entities.py`'s N-confounded-learner census refused it (`guard-missing: coordinator.py::_fold_flow_lift decides on no 'dhw_share'`), restored in 2bec071e67. Coupling behaviour is unchanged wherever the two splits agree, which every existing `_fold_flow_lift` call in the suite passes (each passes its coordinator's own `_commanded_split()`); it differs only on the stale-step input the class names. A body update, not a `## Re-cut`: the brief asked for the `## Red checks` and `## Friction` update, and the verdict leaves the re-cut ruling to the orchestrator.

Alternatives: a `split` parameter on `_interval_measured_heat_kw` leaves its `_commanded_split()` read in the body, so the enumerator (name-based getter closure, `tools/audit/classes/n_stale_step_actuation.py`) still counts `_fold_flow_lift`, and its other five callers want the in-force split's default; a new helper adds a function and two lines against `class_excess_loc` / `module_excess_loc`, both at zero headroom (the first cut, fc9b66f6d9, with a `meter` local and a comment, read `FAIL class_excess_loc 16442 > 16440 (+2)`; f62da70b8e inlined it and read `coord_footprint 2521 -> 2522` against b48b4015; the third commit binds the meter, so all three meter calls are plumbing, and pays its line with the curve call on one line over the bound state: `score.py --diff b48b40157b05` `dS +0.0006 IMPROVES` (`coord_footprint 2521 -> 2520`), and `tests/structure.py` read both rows 3 lower, recorded in the last commit (16440 -> 16437, 21587 -> 21584)). Re-recording the class count was refused by the brief and is not owed: the seam was a real stale-step read.

`0965c05c02965335802b5e583626ca040d144cc1` (repair kills-1220, seat fixer-4333-kills-1220) is test-only commits on the PR head `fd055376df5d5cb4ea95c8de8e7c69d6ea07f7de`, measured on origin/main `8fe4297eac`, stamped 2026-12-20T18:36Z; `git merge-tree --write-tree origin/main HEAD` exits 0, so no main merge. It answers the 34 candidate sites four measurement seats (handoff-wip/4333-meas-q1 0298616e, q2 b4989807, q3 9f9f264a, meas-4333-q4 284d5859) drove at adbeeb06: the 31 alive under every driver that ran are killed (29) or triaged equivalent (2). No production line, budget or coverage input changes: `git diff --stat fd055376 HEAD -- custom_components` is empty; the diff is `tests/features_model.py`, two `survivor_triage` rows and `killed_by` rows.

`a21b7cd78a48f99d9ba23d053c0075f40dcb8669` (repair g-1220, seat fixer-r11-owner-two-tank-coupling-cop-r4-1217) is two test-only commits on the bot head `098328ac8d9e84b84c726e9b9fd2e38f41887a03` (`ci: pin killed mutants`), measured on origin/main `b29766d502`, stamped 2026-12-20T08:46Z; `git merge-tree --write-tree origin/main HEAD` exits 0, so no main merge. It answers the 5bef5ca87e block (class mutation-survivors): the 18 added sites mutation-autofix job 156117416148 left alive. No production line, budget or coverage input changes: `git diff --stat 098328ac8d a21b7cd78a` touches `tests/features_inputs.py`, `tests/features_model.py` and five new rows under `tests/mutation_ledger/survivor_triage/`.

`5bef5ca87ee10e3178bb63e43e6ac502a9d77d7c` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`aa6dbb3e5040f0d9b0e32b1281c45bab54525434` merges origin/main `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (#4374) into the previous head `d44351cf35631a1e741084200c8be119a7a48433`, measured on that origin/main, stamped 2026-12-19T20:05Z. Seat fixer-r11-owner-two-tank-coupling-cop-r4-1217 (merge-main), with `python3 tests/env_drift.py --install-merge-driver` installed; this is a pure merge-resolution delta, no other line changed:
- `custom_components/heatpump_optimizer/services.py`, one conflict, the import block: #4374 added `from . import setup_slots` beside `from . import topology`, this PR changed that line to `from . import topology, valve_store`. Resolved as the union, `from . import setup_slots` then `from . import topology, valve_store`; every other hunk of both sides auto-merged (#4374's `setup_slots.ASSIGNABLE_KEYS` in `SERVICE_SCHEMA_ASSIGN_ENTITY` and `handle_assign_entity`; this PR's `_PLUMBING_FIELDS` and `apply_topology` plumbing arm). Against main, `git diff 346ae68de9 aa6dbb3e50 -- custom_components/heatpump_optimizer/services.py` deletes two lines, each replaced by this PR's own version (`from . import topology` -> `from . import topology, valve_store`; the options write gains `**plumbing`); against the previous head, `git diff d44351cf35 aa6dbb3e50` on the file changes exactly #4374's three lines (`from . import setup_slots` added, two `topology.ASSIGNABLE_KEYS` -> `setup_slots.ASSIGNABLE_KEYS`). `git show aa6dbb3e50 --cc -- custom_components/heatpump_optimizer/services.py` shows the one combined hunk.
- `tests/structure_budgets.json` (ledger driver: `module_excess_loc: 21494 + both deltas = 21587`) and `dev/audit/rounds/round4/D6/claims.md` / `claims.json` (`tools/merge/d6_register.py`) resolved by their drivers.
- Semantic check of the move #4374 made (`topology._SLOTS`/`ASSIGNABLE_KEYS` into `setup_slots.py`): `topology.py` keeps `from .setup_slots import SLOTS as _SLOTS`, and no file this PR changes names `topology.ASSIGNABLE_KEYS` (`grep -rn 'topology\.ASSIGNABLE_KEYS' custom_components tests tools` prints nothing).
- Closures: for every script in `tests/closures.json` whose closure holds `services.py`, the closure already holds `valve_store.py`, `setup_slots.py`, `flow_lift.py` and `flow_meter.py` (a scan of the `closures` map printed no script missing one; it prints the script and the missing module otherwise), so the merge changes no measured closure and no `derive_closures.sh --single` is owed.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`, rc 0. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, rc 0.
- Scoped gate `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`: `MODE: SCOPED -- 41 script(s) run, 2 scoped out`; at handoff (2026-12-19T20:53Z, 64 min in) 27 of the 41 had finished, every one `ok` and none failed (`grep -cE '\] ok '` and `grep -cE '\] (FAIL|fail)'` over the run log, the latter printing 0), among them `features_surface.py` (the `apply_topology` plumbing checks and #4374's picker checks), `entities.py`, `features.py`, `features_plan.py`, `features_model.py`, `features_inputs.py`, `optimality.py`, `card.mjs`, `env_drift.py --all 346ae68de9...` and `doc_claims.py`; the rest were still running on this 4-core host and are left to CI. `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <body>`: `PRE-PR: aa6dbb3e5040f0d9b0e32b1281c45bab54525434 ... rc=0`, including `CI PREDICT: no closures, fast, governance or instrument red predicted against 346ae68de9e2` and `PR-BODY: 0 error(s)`.

`aa6dbb3e5040f0d9b0e32b1281c45bab54525434` re-keys 2 `## Unpinned sites` line(s) the main merge moved from `d44351cf35631a1e741084200c8be119a7a48433`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/services.py:1159 BOOLOP -> custom_components/heatpump_optimizer/services.py:1160 BOOLOP; custom_components/heatpump_optimizer/services.py:1159 GUARD_OFF -> custom_components/heatpump_optimizer/services.py:1160 GUARD_OFF.

`d44351cf35631a1e741084200c8be119a7a48433` merges the authored code head `09a01d0fa7597c6aa327be73cb2989241df24230`.

`b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668` merges the authored code head `0b1e4a6fb471d9dbef99ecf29d1636dc0e638633` and then merges origin/main `e531741484` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668` re-keys 1 `## Unpinned sites` line(s) the main merge moved from `0b1e4a6fb471d9dbef99ecf29d1636dc0e638633`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/process_plant.py:294 GUARD_OFF -> custom_components/heatpump_optimizer/process_plant.py:296 GUARD_OFF.

`0b1e4a6fb471d9dbef99ecf29d1636dc0e638633` is this repair's head. Seat fixer-r11-owner-two-tank-coupling-cop-f (2026-12-19): two commits over the reviewed head 9b06298b68 (verdict `blocked merge-conflict`, probe/rev-4333-1cbfa70b 0cbefec0e2), measured on origin/main 160bfb8ce2, stamped 2026-12-19T08:04Z.
- db1aeeffc3 merges origin/main 160bfb8ce2 (#4353 among it). The claim driver resolved `tests/golden/claimed_drift.txt` and the ledger driver the two `round4/D6/claims` files. `tests/features_surface.py` conflicted because main's R11-ROOM-SOURCE-ROLE-SLOTS section and this PR's R11-OWNER-TWO-TANK-COUPLING-COP P2 section both append at the file's end. Both sections are kept whole: `git diff 9b06298b68 db1aeeffc3 -- tests/features_surface.py` and `git diff origin/main db1aeeffc3 -- tests/features_surface.py` each delete no line. `PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 831 FEATURE CHECKS (surface) PASSED`, which is 828 at 9b06298b68 plus main's 3. The P2 section passes all five of its checks and R11-ROOM-SOURCE-ROLE-SLOTS passes all three.
- 0b1e4a6fb4 adds a `features_model.py` check that drives `observe_temps(supply, returned=...)` -> `fold_charge`, which kills the reviewer's mutant M14 (`## Mutation proof`, this repair). It changes no production line: `git diff --quiet db1aeeffc3 0b1e4a6fb4 -- custom_components` exits 0, and `git diff --stat` shows `tests/features_model.py` with 8 insertions only. The merge's `custom_components` file set equals main's own delta since the merge base (`git diff --name-only` of the two, compared with `diff`, is identical).

`9b06298b68023cab19a7c2b9d87eb4c949029a30` merges main `f68df35` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`18673c6f86e2b9e951e559593ca9d5863165eaf1` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (HEAD has 1 parent(s), not a 2-parent merge), so prepr checked this head.

`18673c6f86e2b9e951e559593ca9d5863165eaf1` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (HEAD has 1 parent(s), not a 2-parent merge), so prepr checked this head.

`18673c6f86e2b9e951e559593ca9d5863165eaf1` is this repair's head. Seat fixer-r11-owner-two-tank-coupling-cop-e (2026-12-19): code head `b7bb8281691fd1089e5bdf14569dca1ea195972a`, two commits over the previous head 603a640fbd (no merge, no rebase), the figures below taken there; the head adds test-only commits after it (`git diff b7bb828169 HEAD -- custom_components` is empty): `features_model: the unvalved single-zone step prices the plain COP` (the killing check under `## Mutation proof`), measured on origin/main b284abb1ea, stamped 2026-12-19T03:00Z; `git merge-tree --write-tree origin/main HEAD` exits 0 there. This repair answers the two reds of run 50420209866 that this diff reaches:
- commit `D6 claims: record the 114th relative link the tank_coupling row adds`: `tests / fast (3.14, 4/4)`'s `harness_headers.py` failed `the executed harnesses leave their committed output byte-identical` (`M dev/audit/rounds/round4/D6/claims.json`, `M .../claims.md`). The cause is this diff's one new relative link, `docs/configuration.md`'s `tank_coupling` row linking `how-it-works.md`: the D6 harness's C108 reads `114 links, broken=[]` where the committed record says 113. The link resolves, so the regenerated record is the true one and is committed as `harness_headers.py` wrote it.
- commit `Skip the charge law and the coupling where the plant cannot use them`: `tests / replay`'s `synthetic-dhw-only.json: cycle_cost` (cpu_ratio 2.423, confirmation 2.417, over ref31's 2.274). The added cost on a DHW-only plant was not the coupling (no wood tank, so no coupling call) but P1's charging law paid per simulated step where it is the identity: `extend_dhw_temps` called `marginal_cop` -> `charging_outlet_c` and `dhw_heat_kw` -> `dhw_cap_per_cop_kw` every step with no pump ceiling and no charging offset, and the unthrottled single-zone buffer step went through `marginal_cop` to reach the plain `compute_cop`. The repair asks once per `extend_dhw_temps` call whether the law can move anything (no ceiling, and `charging_outlet_c(0.0, offset) == 0.0`, the law's own offset rule) and on that path prices the tank's own COP times the heat per COP, which is `dhw_heat_kw`'s float bit for bit; the unthrottled single-zone step calls `compute_cop` directly, the float `marginal_cop` returned there. The coupling: the batch twin asks `tanks_coupled` once per batch and calls `two_tank_coupling_kw` only for joined tanks; the scalar step keeps the function's own `None` arm, because a guard there took `_simulate_step_two_zone` to cc 16 (`functions_cc_over_15` 26 > 25). The structure rows this added (class and module LOC +1 each after compaction) are paid by inlining `simulate_dhw_only`'s single-use `n_steps`.
- Alternatives measured and not taken: a module-level `dhw_charge_is_tank(params)` helper (module_excess_loc +8, a one-caller name); guarding the scalar coupling call (`functions_cc_over_15` +1); dropping the `dhw_store` hoist in `extend_dhw_temps` (the property rebuilds the store, seven calls a step: `summer/1z/dhw` read 1.244x); routing the two-zone unthrottled step to `compute_cop` too (+1 line; the seven scenarios already sit at or under 1.044x without it).

`603a640fbd1774da3c34dac1229704881acca919` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (parent 1 873a052c is not the live pull-request head 5902606f), so prepr checked this head.

`603a640fbd1774da3c34dac1229704881acca919` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (parent 1 873a052c is not the live pull-request head 5902606f), so prepr checked this head.

`603a640fbd1774da3c34dac1229704881acca919` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (parent 1 873a052c is not the live pull-request head 5902606f), so prepr checked this head.

`849ec91ab922418f4cfd3209e1f8fc46836ed1f6` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (parent 1 707b584d is not the live pull-request head 5902606f), so prepr checked this head.

Seat fixer-r11-owner-two-tank-coupling-cop-4333-d-1218 (2026-12-18): code head 849ec91ab922418f4cfd3209e1f8fc46836ed1f6, measured on origin/main bd62f0945b, stamped 2026-12-18T23:2xZ. One merge over 707b584dbe: 849ec91ab9 merges origin/main bd62f0945b (#4347 and the v10.4.17 stamp), because `git merge-tree --write-tree origin/main HEAD` reported a conflict. `tests/golden/claimed_drift.txt` (the claim driver refused it, `CONFLICTING CLAIMS` across the 10.4.16/10.4.17 stamps): main's 10.4.17 file taken whole, with this branch's one claim (the thermal_model page's `heat_pump_max_outlet_temp` option, ADD-ONLY) appended to main's `config_flow` line; `tests/structure_budgets.json` resolved by the ledger driver. The orchestrator approved the raise under mandate 7761231887 (scope all) on the c-1218 seat's question. The structure budgets stay at their measured values: `python3 tests/structure.py` at 849ec91ab9 reads `ok module_excess_loc 21592 <= 21592`, `ok class_excess_loc 16446 <= 16446`, `ok max_class_loc 7449 <= 7449`, STRUCTURE RATCHET PASSED. The reasons are in commit 0b70558a09's message and the remerge's. `python3 tools/audit/archscore/score.py --diff origin/main` at 849ec91ab9 still prints `Architecture score: dS -0.0017 WORSENS (inadmissible: coord_footprint 2520->2523)`.

Seat fixer-r11-owner-two-tank-coupling-cop-4333-c-1218 (2026-12-18): merged origin/main 88f91c73 (#4301 merged) into 64588a885df7 with no conflict; code head 707b584dbe6eab56769d5f594fd0ecfe7f23ec85. At that head, `python3 tools/audit/archscore/score.py --diff origin/main` reads `dS -0.0017 WORSENS (inadmissible: coord_footprint 2520->2523)`; `python3 tests/structure.py` passes. The per-function footprint diff against main charges `_cop_reference_curve` 10 -> 12 and `_fold_flow_lift` 16 -> 17. The seat stopped with a question at handoff-wip (BLOCKED.md); mutation pinning, the vacuous_probe answers and scoped prepr are still owed.

64588a885df749f4078825fcf370ff1ce49e6b5d, measured on origin/main 3f85f410e7, stamped 2026-12-18T13:35Z. Two merges over P2's handoff ba2494d8d8 (no rebase), with `env_drift.py --install-merge-driver` installed, and one repair commit:
- 502a3c572c merges #4301's live head e0c1f89a2d (state open, unmoved since dispatch). Three conflicts, each read in the merged file:
  - `custom_components/heatpump_optimizer/hybrid_source.py`: #4301's side taken whole. #4301 removes `_cops_at_tank` and prices pump heat at `heat_price.space_heat_cops`, the solve's own `space_cop` from `heat_price.space_cops`, which already reads `marginal_cop(outdoor, "buffer", flow, humidity)`. That supersedes the stack's edit of `_cops_at_tank` (compute_cop -> marginal_cop). `git diff e0c1f89a -- custom_components/heatpump_optimizer/hybrid_source.py` is empty at this head. The stack's `features_surface.py` check of `_cops_at_tank` is retired with the function.
  - `tests/golden/claimed_drift.txt`: one `config_flow` line carrying both claims (#4301's R11-OPTIONS-FLOW-CONSOLIDATION and P1's ADD-ONLY `heat_pump_max_outlet_temp`), plus #4301's two legionella claims; `claims-for: 10.4.16` = main's VERSION.
  - `tests/golden/config_flow.json`: #4301's rows, with P1's `thermal_model/heat_pump_max_outlet_temp` option re-inserted after the same predecessor in both `find_setting` option lists (2 conflict hunks; each differed from #4301's only by that one item).
- fe07bec5b7 merges origin/main 3f85f410e7 (#4342, #4345), no conflict.
- 64588a885d (repair, tests only): the heat-price span moves from `features_surface.py` to `features_model.py`, retitled "the published heat price at the charging outlet". Retiring the hybrid check dropped the span's `hybrid_source` import, so `features_freeze.py`'s import count now homes it to the model seam. A new check drives `CouplingShare.advance_wood`'s `COUPLING_ANCHOR_MAX_H` horizon both ways: the probe the confounded-learner barrier registers (`'advance_wood'` in `features_model.py`, the stack's 07fc514155) was absent.

Figures at this head:
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` (at fe07bec5): `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`. Null control: a config_flow.json without P1's row would read as STALE FIXTURE.
- `tests/entities.py`: at fe07bec5 `5 of 3222 ENTITY CHECKS FAILED` (features freeze span home; the copy null control; three confounded-learner barrier checks, probe-missing `CouplingShare.advance_wood`). At 64588a88: `ALL 3222 ENTITY CHECKS PASSED`. Control: #4301's e0c1f89a merged with origin/main 3f85f410 (local, not pushed) reads `ALL 3222 ENTITY CHECKS PASSED`, so #4301's live head already places the six `room_source_*` roles, and the merge carries that fix. The `FakeCoordinator ... 'entry'` traceback is a logged, caught message here, not a failure.
- `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; `features_model.py` `ALL 292 FEATURE CHECKS (MODEL SEAM) PASSED`; `features_surface.py` `ALL 828 FEATURE CHECKS (surface) PASSED`.
- `tests/doc_claims.py`: `ALL 475 checks PASSED`, including the 40-word comment ratchet.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` against the head's budgets; see `## Raise justification` for module_excess_loc against main's.

### Before the remerge

The head is P2's handoff ba2494d8d898797c910a9229a35c97800921bf7a, a fast-forward over P1's head 5902606f52. A remerge with #4301's live head and origin/main follows; it is described in this section when it lands.

### P2's own delta (e15d24e1ba..ba2494d8d8)

ba2494d8d898797c910a9229a35c97800921bf7a, measured on origin/main edecd2c82e02044f1836a99e06e00ba6779c11cf, stamped 2026-12-18T05:03Z; origin/main has since moved to 7aa72eeb80, and `git merge-tree --write-tree origin/main HEAD` against it exits 0 (no conflict), so no re-merge (brief). This part's own delta is e15d24e1ba..ba2494d8d8 (twelve commits, no rebase). e15d24e1ba is two merges over P1's newest head 5902606f52:
- c86be07532 merges #4301's repair handoff 082a7f7a28 (PR #4301's head 81616905e6 does not contain it). Conflicts, each read in the merged artifact: `config_flow.py` (the const import block: #4301's reflowed list taken, P1's `CONF_HEAT_PUMP_MAX_OUTLET_TEMP` re-added); `tests/features_surface.py` (both sides appended a section at the end; both kept, P1's first); `tests/golden/config_flow.json` (the find_setting option list: #4301's scenario-savings rows taken, P1's `heat_pump_max_outlet_temp` row kept at its place, both hunks); `tests/golden/claimed_drift.txt` (the merge driver refused, `CONFLICTING CLAIMS`; resolved as the union, then corrected in c73060dbec after `GOLDEN_MODE=drift` read the six coordinator lines stale, `6 STALE CLAIM(S) vs origin/main`, the fixtures byte-identical to main: those lines are now main's text, and the file differs from main's only by the stack's `config_flow` claim and #4301's note).
- e15d24e1ba merges origin/main edecd2c82e, no conflict, `env_drift.py --install-merge-driver` installed.

### P1 (head 5902606f52 and before)

`8418b03f68791edfe96e077df030090ddc348b0c` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4333.md`. The authored code head is `9a5286a91c4d17bba3f1e859c22b7f5828edb12c`.

`ba703f11ee193aa4637e555f6e8adfbc985bdbcf` merges origin/main `1a50e099de` into the authored code head `9a5286a91c4d17bba3f1e859c22b7f5828edb12c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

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

### This repair (stale-step-1221)

Rule: `python3 tools/audit/seat/mutant_run.py --list --diff b48b40157b05...HEAD`, its non-`tests/` lines at 2bec071e67: `coordinator.py:988 LINE_REVERT`, and `STMT_DEL` at 979, 980, 988 and 1000. Instrument: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff b48b40157b05...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:988 LINE_REVERT' --mutant '...:<line> STMT_DEL' ... --cmd 'python3 tests/features_model.py'`, run at a831507f86's parent dc6f971da8, whose text at these five lines is 2bec071e67's (`git diff dc6f971da8 2bec071e67 -- custom_components` changes line 998 only):
- `PROOF custom_components/heatpump_optimizer/coordinator.py:988 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF` for `STMT_DEL` at 988, 979, 980 and 1000, each `killed by tests/features_model.py`.
- Line 998 while it read `if share > ...` (dc6f971da8): `GUARD_OFF` PROOF; `CMP_BOUND` SURVIVED, killed after a831507f86 added `_fold_flow_lift: a curve sample at exactly the reference hot-water share folds, one above it does not` (`PROOF ...:998 CMP_BOUND: killed by tests/features_model.py`); `LINE_REVERT` SURVIVED as equivalent (it restored `heat_energy.dhw_share(a)`, the value `share` held), and that revert is now the head's text, so 998 is no longer a diff line.
- Hand spec at fc9b66f6d9 (`--spec`, same command): the split argument swapped for `coord._commanded_split()` and `measured = None` both `PROOF ... killed by tests/features_model.py`.
The killing check is `_fold_flow_lift: the coupling fold reads the closing interval's measured heat on its split, not the current step's` (features_model.py), which fails at b48b4015 (`[seen=[None] commanded=(0.0, 3.0)]`, rc 1) and passes here; it asserts its own precondition that the two splits' measured heats differ (6.0 against None). `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Round 3's 18 survivors: `tests / mutation` (job 156428577487) completed `success` at b48b4015, `MUTATION TABLE PASSED (partial: 2 evaluated, 0 timed out, 8 not started for the budget, 0 exclusive tails cut)`, no `SURVIVED` line in its log; nothing left to kill or triage from that lane.

### This repair (kills-1220)

Rule: the site set is the brief's list of the 34 candidates' survivors (31 sites after process_plant.py:296 GUARD_OFF and services.py:1160 BOOLOP/GUARD_OFF, killed by tests/features_surface.py in q1); each site's mutants are those `tests/mutation_table.py`'s `_generate` draws at that file:line and kind (33 mutants: flow_lift.py:198, :286, :430, thermal_model.py:2720 carry two, valve_store.py:77 three). Instrument: `python3 tools/audit/seat/mutant_run.py --probe --diff 346ae68de9...HEAD --spec <the 29 killable mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` at 3fd1250500: 28 `PROOF` (killed by tests/features_model.py, green on the head and on an inert edit), 1 `SURVIVED` (flow_lift.py:233 CMP_BOUND: the check's wood tank sat above the outlet, so both arms read None); after the fixture moved the wood tank to 40 °C, the same probe at that commit's successor reads `PROOF flow_lift.py:233_CMP_BOUND`. Null control: `mutant_run.py --spec` with a comment-only edit of valve_store.py:38 (`CHARGE_OFFSET_MIN_K = 0.5  # null control`) reads `SURVIVED NULL` and `SURVIVED NULL_COMMENT_valve_store.py:38`, rc 0. `tests/features_model.py`: `ALL 321 FEATURE CHECKS (MODEL SEAM) PASSED` (308 before, 13 added).

Killed, by the check that names it:
- valve_store.py:38 CONST, :46 CMP_BOUND, :70 CMP_BOUND, :55 CONST: `charging offset: 0.5 K charges at store + 0.5 with that spread; under it the store and the 5 K prior` (literal 45.5/45.0, spread 0.5 and 5 K).
- valve_store.py:75 GUARD_OFF, :75 BOOLOP, :77 CLAMP_DROP x3: `coupling flux: the batch rows equal the scalar step's builtin floats ...` (scalar path returns `float`; one-row arrays equal the scalar rows over no-lead, room, equilibrium and flux bounds; an array of pump heat against a scalar wood tank stays elementwise).
- valve_store.py:120 GUARD_OFF: `wood_coupling_kw: a missing pump heat, buffer or wood reading gives None on a joined two-tank plant`.
- valve_store.py:136 CMP_BOUND, :136 GUARD_OFF, :138 CLAMP_DROP: `dhw_heat_cap_kw: an offset of 0.5 K tapers, no ceiling tapers nothing, a tank above the ceiling takes 0`.
- flow_lift.py:198 CMP_BOUND x2, :286 CMP_BOUND x2, :274 CLAMP_DROP: `restore keeps samples on the inclusive bounds; a share window above 1 reads its clip` (the [0, 1] bound `phi()` documents, on a window set through the dataclass field).
- flow_lift.py:427, :428, :430 x2 CMP_BOUND: `fold_charge: a share at the limit samples space, at 1 - limit hot water; a supply equal to the store none`.
- flow_lift.py:443 CMP_BOUND: `fold_coupling: a share at the limit is a space interval and samples`.
- flow_lift.py:233 CMP_BOUND: `coupling_sample: an offset of exactly 0.5 K is the learned spread, not the prior`.
- thermal_model.py:2616 GUARD_OFF: `pump_heat_now_kw: the meter's reading wins; neither reading is None`.
- thermal_model.py:2720 CLAMP_DROP x2: `dhw_added_power_kw: asking past the taper buys the taper; a step already past it buys nothing`.
- thermal_model.py:3400 BOOLOP: `marginal_cop: a building-mass store with a temperature, or the buffer with none, prices at the plain curve`.
- thermal_model.py:3660 CLAMP_DROP: `simulate_dhw_step: a zero-length step under the outlet ceiling does not raise and leaves the tank`.

Triaged equivalent (a `survivor_triage` row each, the argument in its `reason`):
- thermal_model.py:2694 GUARD_OFF (`dhw_cap_per_cop_kw`): with no ceiling the mutant calls `dhw_heat_cap_kw(..., None)`, whose own first guard returns the same None.
- thermal_model.py:3658 CMP_BOUND (`simulate_dhw_step`, `> 0.0` -> `>= 0.0`): at power 0.0 the branch computes `min(0.0, non-negative)` = 0.0, the head's argument.

### This repair (g-1220)

Rule: the site set is mutation-autofix job 156117416148's `AUTOFIX_SURVIVORS` line (18 sites); each site's mutants are those `tests/mutation_table.py`'s `candidates()` draws at that file:line and kind (22 mutants: four sites carry two). Instrument: a scratch driver that applies each mutant to a `git archive HEAD` copy and runs one script (`PYTHONPATH=tests/hastub`), KILLED on a non-zero exit. Baselines at a21b7cd78a (the same test files as 264622047e): `tests/features_model.py` `ALL 308 FEATURE CHECKS (MODEL SEAM) PASSED` (304 at 098328ac8d, the four added), `tests/features_inputs.py` `ALL 165 FEATURE CHECKS (inputs) PASSED`. Null control at the previous head 098328ac8d: `flow_lift.py:267 BOOLOP` and `flow_lift.py:260 CMP_BOUND` (`0.0 <= dt_h`) SURVIVED `tests/features_model.py` rc 0, the survival CI measured; `external_heat.py:43 GUARD_OFF` (`if False:`) SURVIVED `tests/features_inputs.py` at 264622047e, the null of the drive (a mutant no check can see reads SURVIVED).

Killed at 264622047e (the test commit; a21b7cd78a adds only the triage rows), 13 sites, 17 mutants, each failing the named check:
- `flow_lift.py:138 CONST` (30.0) and `:139 CONST` (50.0), `:185 CLAMP_DROP` (`float((np.median(self.samples)))`): `ChargeOffset.offset_k: a learned space offset is held at 15 K and a hot-water one at 25 K ...` (`tests/features_model.py`).
- `flow_lift.py:177 CMP_BOUND` (`supply > ceiling_c - ...`): `ChargeOffset.observe: a supply exactly CHARGE_CEILING_BAND_K under the ceiling is held there, no sample; null: 0.1 K further under is one`.
- `flow_lift.py:237 CONST` (2.0) and `:260 CMP_BOUND` (`0.0 <= dt_h`, a ZeroDivisionError): `CouplingShare.advance_wood: a second reading at the same instant is no rate ..., and a 90-minute gap anchors none; null: a 45-minute gap does`. `:260`'s other mutant (`dt_h < COUPLING_ANCHOR_MAX_H`) fails the existing `CouplingShare.advance_wood: a rate within COUPLING_ANCHOR_MAX_H, ...` check.
- `flow_lift.py:267 BOOLOP` (`or`: NaN appended, None a TypeError): `CouplingShare.observe_share: a missing or non-finite sample is none and does not raise; null: 0.4 is one`.
- `external_heat.py:176 GUARD_OFF`, `:176 CMP_BOUND` both (`0.0 <= prev_e`: ZeroDivisionError; `e <= prev_e`: an infinite unchanged energy debits by NaN), `:178 CLAMP_DROP` both: `wood provenance: pump_origin_after debits pro rata with the tank's own fall (4 of 10 kWh, the tank at 5: 2), holds the result to [0, e], ...` (`tests/features_inputs.py`).
- `external_heat.py:183 CLAMP_DROP` both: `wood provenance: fire_share_of is held to [0, 1] ...; null: 1 of 4 kWh is 0.75`.
- `external_heat.py:293 GUARD_OFF` and `:293 CMP_BOUND` both: `wood provenance: account_provenance credits the coupling over an interval within one hour, the hour itself inside; an anchor at the same instant or past the hour neither credits nor debits` (half hour and the hour each credit 1.392 kWh over the 1 kWh kept; same instant and two hours keep 1.0).

Each check calls the production function and compares it with a literal stated value, never a re-derived formula. Triaged `equivalent`, 5 sites (each row's reason is the argument; the four `CLAMP_DROP` rows re-key the triage main already carried for the same clamp, deleted by this PR when the call inside it changed): `coordinator.py:4551` (06f3a28e), `dhw_planner.py:1745` (529a17a0) and `:1758` (22eb9569), where `marginal_cop` is never below `_cop_law`'s 1.0 floor, so the 0.5 and 1e-6 floors cannot bind; `dhw_planner.py:1453` (1e27ea92), a 1e-9 kWh LP bound against 0 at a step whose heat cap is 0, inside HiGHS's 1e-7 feasibility tolerance and back-converted to 0 kW either way; `external_heat.py:43` (e1433e05), `if TYPE_CHECKING:` is `if False:` at run time.

### This repair (f-1219)

The reviewer's M14 is `flow_lift.py` `FlowCurveBias.observe_temps` with its `self.last_return_c = float(returned) if ...` line replaced by `self.last_return_c = None`, so no return bound reaches `fold_charge`'s space sample. It is a spec mutant (`{"name":"M14","file":"custom_components/heatpump_optimizer/flow_lift.py","old":"self.last_return_c = float(returned) if returned is not None and np.isfinite(returned) else None","new":"self.last_return_c = None"}`). The run is `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec m14.json --cmd 'python3 tests/features_model.py'`.
- At 9b06298b68 (a worktree of the reviewed head): `SURVIVED NULL`, `SURVIVED M14`, which is the reviewer's survival reproduced.
- At 0b1e4a6fb4: `SURVIVED NULL`, `KILLED M14`. The killing check is "observe_temps' return bounds fold_charge's space sample; a cycle with no return reading still samples". It drives four space-dominant cycles over a 40 °C buffer: (45, return 46) and (45, return 45) are dropped because the supply is not above the return, (45, return 40) samples 5.0, and (47, no return) samples 7.0. It asserts `charge_space.samples == [5.0, 7.0]`. Under M14 the first two cycles are sampled as well, giving `[5.0, 5.0, 5.0, 7.0]`.
- Null control: a cycle with no return reading behaves as it did at 9b06298b68. The same script drives `observe_temps(s)` for s in 47, 46, 39 and 52, each followed by `fold_charge(0.0, 0.25, 40.0, None, None)`. Both trees print `NULL [7.0, 6.0, 12.0]` (39 is under the buffer and is dropped).

### This repair (e-1219)

The repair's lines change no behaviour (each fast path computes the float the law computed), so its revert is a cost, not a value: the cost's killing check is `stress.py`'s production-call channel, and the hand mutants below cover the behaviour each new branch guards.
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:4484 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD`; the batch twin without `coupled`: a crash on the joined rows).
- `thermal_model.py:4578 LINE_REVERT` (the batch twin's coupling call unconditional): SURVIVED `features_model.py` (behaviour-equivalent: the function's own `None` arm). Killed by the stress meter: `stress.production_calls` around `build_case` for `summer/2z/space/wood-two-tank` reads 438506 against the base's 414444 = 1.058x, over the 1.05x allowance of `stress.py`'s check (432746 = 1.044x at the head). A local `stress.py` per mutant is left to CI's mutation check (fixer.md step 5).
- `thermal_model.py:3716` (`tank_law`, an added line against the merge base, hand-owed), forced `True` (the law skipped where a ceiling or an offset is set): KILLED, `2 of 296 FEATURE CHECKS (MODEL SEAM) FAILED` — `(c) refresh leg: the refresh from mid-horizon and the published trajectory equal the forward law's walk`, `min-cost plan: an end target past the knee ...`. Forced `False` is behaviour-equivalent (the law path), a cost: the DHW stress scenarios' call counts are its killer (1.146-1.168x at 603a640fbd, the same calls).
- `thermal_model.py:4484`'s `coupled` forced `False` (joined tanks lose the flux in the batch twin): KILLED, `2 of 296` — `D12 joined: the batch twin is the scalar step bit for bit, every row`, `D12 joined with a fire: ...`.
- `thermal_model.py:3775` (`_simulate_step_single`'s COP): `if throttled` forced `False` KILLED, `3 of 296` — `a flagged sample charges the throttled tank with its metered heat ...`, `the fit's throttled rollout charges a flagged sample's metered heat ...`; forced `True` first SURVIVED (`ALL 296`: the default COP curve ignores `flow_temp`), and the check `an unvalved single-zone step prices the plain COP, as handed it, not the tank's outlet` (`features_model.py`, a flow-Carnot map with a 5 K offset and a 55 °C tank) was added to kill it: `1 of 297 FEATURE CHECKS (MODEL SEAM) FAILED` on that check alone. It passes at the head and at 603a640fbd (`ALL 297`), the same behaviour by the slower route.

Rule-C line reverts the vacuous probe (`proto/vacuous-probe`, `--base 88f91c73`) listed as unmeasured at 707b584dbe, each run by this seat at that head (the probe re-run at 849ec91ab9 reads `VACUOUS-PROBE: PASS -- 17 changed production file(s); rule A 0, B 0, C 0`): `mutant_run.py --probe --diff 88f91c73b8...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` (the earlier PROOF lines below name the same sites at their pre-merge line numbers):
- `PROOF custom_components/heatpump_optimizer/coordinator.py:4551 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the setpoint sweep back on `compute_cop_dhw`, not the outlet).
- `PROOF custom_components/heatpump_optimizer/heat_price.py:57 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the published space COP back on `compute_cop`: "the published heat price at the charging outlet", red).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3722 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`extend_dhw_temps` without the forward law's taper).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3872 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the single-zone step priced at the flow, not the outlet).
- `PROOF custom_components/heatpump_optimizer/coordinator.py:976 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the fold without `st` and `cfg`: the script stops on `NameError: name 'cfg' is not defined` at the charging sample's call, a crash rather than an assertion, read in a git-archive copy).
- `PROOF custom_components/heatpump_optimizer/coordinator.py:977 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the fold's gate back to the pre-merge throttling test: `R11-N-CONFOUNDED-LEARNER: _fold_flow_lift reads the closed interval's split ...` FAILS, `1 of 292 FEATURE CHECKS (MODEL SEAM) FAILED`, read in a git-archive copy).

### P2

Each line is the fix's own revert, `mutant_run.py --probe --diff e15d24e1ba...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'python3 tests/<script>.py'` (`PYTHONPATH=tests/hastub`); `services.py:1191` and the three `thermal_model.py` lines 3929, 3950 and 4581 re-ran at the head ba2494d8d8 (renumbered by one since their first runs at e84bfd3d3f and 9f4e4c98f7); `external_heat.py:496` ran at e84bfd3d3f and `thermal_model.py:51` and `:2525` at c73060dbec, each line's text unchanged since:
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3950 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the scalar step without `q_x`: test (a)'s wood tank cools, red).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:4581 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the batch twin without `q_x`: the D12 parity row, red).
- `PROOF custom_components/heatpump_optimizer/external_heat.py:496 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit` (free heat booked without the fire share: test (d), red).
- `PROOF custom_components/heatpump_optimizer/services.py:1191 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (the options write without the answers: test (g), red).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:51 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the step without the coupling helper's import).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2525 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`_two_tank_rates` without `q_x`).
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3929 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the step's wood draw and loss not cleared: it first SURVIVED, and the check "the step's wood draw and loss ... clear on a step without the wood tank" was added to kill it).
- `coordinator.py:984 LINE_REVERT` (the vacuous probe's rule C line, `heat_energy.dhw_share(a), coord._COP_CURVE_SHARE,` restored): equivalent, not run: the line now passes `share`, a local bound one line above to the same `heat_energy.dhw_share(a)`, so the revert computes the identical value and no check can kill it.

### P1 (run at P1's code head 9a5286a91c)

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

## Unpinned sites

This repair (kills-1220): `python3 tests/mutation_table.py --pin-killed --scope changed --base 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34 --scripts tests/features_model.py --jobs 4 --budget-minutes 45` at e5fbb49385's parent printed `PIN KILLED: 81 pinned, 7 left unpinned (7 survived, 0 not started ...)`; then `--scripts tests/features_surface.py,tests/features_inputs.py` on those 7 printed `PIN KILLED: 7 pinned, 0 left unpinned` (external_heat.py:183 CMP_BOUND, valve_store.py:118 BOOLOP/GUARD_OFF, valve_store.py:124 CLAMP_DROP by features_inputs.py; process_plant.py:296 GUARD_OFF, services.py:1160 BOOLOP/GUARD_OFF by features_surface.py): 88 pinned, 2 triaged, 0 unpinned added sites. The 31 sites of `## Mutation proof` (kills-1220) are each pinned or triaged.

This repair (g-1220): the 18 sites below that mutation-autofix left alive now read killed (13, pinned by that lane on its next run, `ci-autofix.md`: `--pin-killed` is its) or triaged (5, a row each in this diff). `python3 tests/mutation_table.py --pin-killed --base $(git merge-base origin/main HEAD)` was started at a21b7cd78a and was still driving its sites at handoff (`## Friction`), so no pin commit is in this head.

This repair (f-1219): `PYTHONPATH=tests/hastub timeout 2400 python3 tests/mutation_table.py --pin-killed --base origin/main` at 0b1e4a6fb4 printed `735 unpinned site(s) of 10663 candidate sites, 590 at the ratchet base 160bfb8ce2...; the ledger agrees with the deterministic inventory` and `PIN KILLED -- 145 new unpinned site(s) against 160bfb8ce2... to drive`. It did not finish: it was killed at its 2400 s bound (rc 124) after the env_drift (477 s) and features_model (48 s) baselines and their null controls, and before any mutant was measured. No pin is committed and the tree is unchanged (`git status --short` is empty). The repair adds no production line. The M14 site, `custom_components/heatpump_optimizer/flow_lift.py:364` (`self.last_return_c = float(returned) if ...`), is now killed by `tests/features_model.py` (`## Mutation proof`, f-1219) and goes to mutation-autofix with this branch's other `custom_components/` sites (`ci-autofix.md`).

- custom_components/heatpump_optimizer/flow_lift.py:364 (M14: `last_return_c` forced to None): pinned by mutation-autofix (killed by tests/features_model.py at 0b1e4a6fb4; survived at 9b06298b68)

This repair (e-1219): `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` first refused (`MUTATION TABLE REFUSED -- ... simulate_trajectory_batch BOOLOP 5f858782: disposition names no site the inventory generates (old pin '        two_tank = throttled and two_tank_active(p, initial_state)')`), the mark on the batch twin's line this repair rewrote; the mark is removed and the table then reads `the ledger agrees with the deterministic inventory` (`728 unpinned site(s) of 10651 candidate sites, 583 at the ratchet base`, `145 new unpinned site(s) ... to drive`). With `--budget-minutes 35` it then printed `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 145 not started for --budget-minutes` (each driver's baseline outruns the budget on this 4-core host), so no pin is committed and this repair's sites, the BOOLOP at the batch twin's `two_tank, coupled` line among them, stay with mutation-autofix (`ci-autofix.md`; its lane mutates `custom_components/`). Their kills measured here are under `## Mutation proof`.

- custom_components/heatpump_optimizer/thermal_model.py:3716 BOOLOP tank_law = p.pump_max_outlet_c is None and charging_outlet_c(0.0,: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4484 BOOLOP two_tank, coupled = throttled and two_tank_active(p, initial_st: pinned by mutation-autofix (the dropped mark recorded `throttled or two_tank_active(...)` killed by tests/features_model.py, rc=0 failed=0 to rc=1 failed=1)

Step 6d (`ci_predict.py`) at 64588a885d against origin/main 3f85f410e7: 131 unpinned added sites, including #4301's unmerged ones. `mutation_table.py --pin-killed --base origin/main` was started at fe07bec5 and was still driving its 143 new sites when this seat stopped, so nothing it pins is committed here.

- custom_components/heatpump_optimizer/coordinator.py:977 CMP_BOUND if split[0] + split[1] < draw_range.power_floor_kw(coord._ac: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:980 CMP_BOUND if a.space + a.dhw <= 1e-6: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:980 GUARD_OFF if a.space + a.dhw <= 1e-6: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:997 CMP_BOUND if heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:997 GUARD_OFF if heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:4551 CLAMP_DROP cop = max(float(self._thermal_model.marginal_cop(outdoor, "d: triage `equivalent`, tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.06f3a28e.json
- custom_components/heatpump_optimizer/coordinator.py:5355 RETURN_DEL return self._thermal_model.compute_cop_dhw(outdoor, at), Tru: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:5349 RETURN_DEL return self._thermal_model.compute_cop_dhw(outdoor, at), Tru: pinned by mutation-autofix (the same site at the previous head 603a640f, where it sits six lines higher)
- custom_components/heatpump_optimizer/dhw_planner.py:1415 CLAMP_DROP cop_temps = np.maximum(requirement, ctx.store.store_temp_for: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_planner.py:1453 CLAMP_DROP energy_max = np.maximum(dhw_heat_kw(params, cop, cop_temps,: triage `equivalent`, tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.1e27ea92.json
- custom_components/heatpump_optimizer/dhw_planner.py:1745 CLAMP_DROP params, float(temps[j]), plan[j], float(deficit[b]) * c_dhw: triage `equivalent`, tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.529a17a0.json
- custom_components/heatpump_optimizer/dhw_planner.py:1758 CLAMP_DROP params, float(temps[j]), plan[j], float(room_c[j_local]) * c: triage `equivalent`, tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.22eb9569.json
- custom_components/heatpump_optimizer/external_heat.py:43 GUARD_OFF if TYPE_CHECKING: triage `equivalent`, tests/mutation_ledger/survivor_triage/external_heat.py/@module.GUARD_OFF.e1433e05.json
- custom_components/heatpump_optimizer/external_heat.py:176 CMP_BOUND*2 if prev_e is not None and 0.0 < prev_e and e < prev_e: killed by tests/features_inputs.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/external_heat.py:176 GUARD_OFF if prev_e is not None and 0.0 < prev_e and e < prev_e: killed by tests/features_inputs.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/external_heat.py:178 CLAMP_DROP*2 return min(max(prev_kwh + coupling_kw * dt_h, 0.0), e): killed by tests/features_inputs.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/external_heat.py:178 RETURN_DEL return min(max(prev_kwh + coupling_kw * dt_h, 0.0), e): pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:183 CLAMP_DROP*2 return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e >: killed by tests/features_inputs.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/external_heat.py:183 CMP_BOUND return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e >: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:183 RETURN_DEL return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e >: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:279 CMP_BOUND if self.fire_share < 1.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:279 GUARD_OFF if self.fire_share < 1.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:293 CMP_BOUND*2 if not 0.0 < dt_h <= 1.0: killed by tests/features_inputs.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/external_heat.py:293 GUARD_OFF if not 0.0 < dt_h <= 1.0: killed by tests/features_inputs.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/external_heat.py:297 GUARD_OFF if coupling is None or e is None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/external_heat.py:300 RETURN_DEL return origin, fire_share_of(origin, e), anchor: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:46 GUARD_OFF if TYPE_CHECKING: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:132 CONST CHARGE_OFFSET_SPACE_PRIOR_K = 5.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:138 CONST CHARGE_OFFSET_SPACE_MAX_K = 15.0: killed by tests/features_model.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/flow_lift.py:139 CONST CHARGE_OFFSET_DHW_MAX_K = 25.0: killed by tests/features_model.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/flow_lift.py:142 CONST CHARGE_CEILING_BAND_K = 2.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:144 CONST CHARGE_OFFSET_WINDOW = 96: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:154 BOOLOP if not supply and ceiling_c is None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:154 GUARD_OFF if not supply and ceiling_c is None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL return space, CHARGE_OFFSET_SPACE_PRIOR_K if combi else CHAR: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:173 GUARD_OFF if supply is None or store is None or not np.isfinite(supply: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 BOOLOP if returned is not None and not supply > returned: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 CMP_BOUND if returned is not None and not supply > returned: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:175 GUARD_OFF if returned is not None and not supply > returned: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:177 CMP_BOUND if ceiling_c is not None and supply >= ceiling_c - CHARGE_CE: killed by tests/features_model.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/flow_lift.py:177 GUARD_OFF if ceiling_c is not None and supply >= ceiling_c - CHARGE_CE: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:183 CMP_BOUND if len(self.samples) < FLOW_BIAS_MIN_SAMPLES: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:185 CLAMP_DROP return float(np.clip(np.median(self.samples), 0.0, self.max_: killed by tests/features_model.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/flow_lift.py:185 RETURN_DEL return float(np.clip(np.median(self.samples), 0.0, self.max_: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:189 RETURN_DEL return [round(x, 3) for x in self.samples]: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:198 CMP_BOUND*2 if all(0.0 <= x <= FLOW_SUPPLY_MAX_C for x in got): pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:209 GUARD_OFF if not all(np.isfinite(args)): pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:212 CMP_BOUND if not denom > 0.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:212 GUARD_OFF if not denom > 0.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:214 RETURN_DEL return float((c_w_kwh_k * d_wood_k_per_h + q_wood_loss_kw +: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:225 BOOLOP if not (tanks_coupled(p) and p.two_tank_modelled) or state.w: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:225 GUARD_OFF if not (tanks_coupled(p) and p.two_tank_modelled) or state.w: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:233 CMP_BOUND offset if offset >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:237 CONST COUPLING_ANCHOR_MAX_H = 1.0: killed by tests/features_model.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/flow_lift.py:256 BOOLOP prev, self._anchor = self._anchor, (ts, float(wood_c)) if wo: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:257 GUARD_OFF if prev is None or self._anchor is None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:260 CMP_BOUND*2 if not 0.0 < dt_h <= COUPLING_ANCHOR_MAX_H: killed by tests/features_model.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/flow_lift.py:260 GUARD_OFF if not 0.0 < dt_h <= COUPLING_ANCHOR_MAX_H: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:263 RETURN_DEL return self.rate: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:267 BOOLOP if sample is not None and np.isfinite(sample): killed by tests/features_model.py at a21b7cd78a: the CI lane pins it (`ci-autofix.md`)
- custom_components/heatpump_optimizer/flow_lift.py:267 GUARD_OFF if sample is not None and np.isfinite(sample): pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:268 CLAMP_DROP self.samples = (self.samples + [float(np.clip(sample, 0.0, 1: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:272 CMP_BOUND if len(self.samples) < FLOW_BIAS_MIN_SAMPLES: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:272 GUARD_OFF if len(self.samples) < FLOW_BIAS_MIN_SAMPLES: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:274 CLAMP_DROP return float(np.clip(np.median(self.samples), 0.0, 1.0)): pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:274 RETURN_DEL return float(np.clip(np.median(self.samples), 0.0, 1.0)): pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:278 RETURN_DEL return [round(x, 4) for x in self.samples]: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:286 CMP_BOUND*2 if all(0.0 <= x <= 1.0 for x in got): pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:286 GUARD_OFF if all(0.0 <= x <= 1.0 for x in got): pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:425 GUARD_OFF if supply is None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:427 CMP_BOUND if dhw_share <= share_limit: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:427 GUARD_OFF if dhw_share <= share_limit: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:428 BOOLOP if buffer_c is not None and supply > buffer_c: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:428 CMP_BOUND if buffer_c is not None and supply > buffer_c: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:428 GUARD_OFF if buffer_c is not None and supply > buffer_c: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:430 CMP_BOUND*2 elif dhw_share >= 1.0 - share_limit and tank_c is not None a: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:443 CMP_BOUND if rate is None or dhw_share > share_limit or power_kw is No: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:443 GUARD_OFF if rate is None or dhw_share > share_limit or power_kw is No: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:459 GUARD_OFF if self.charge_space.samples: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:461 GUARD_OFF if self.charge_dhw.samples: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:463 GUARD_OFF if self.coupling.samples: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_lift.py:465 RETURN_DEL return out: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:351 BOOLOP if observed and supply_c is not None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:351 GUARD_OFF if observed and supply_c is not None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/flow_meter.py:353 RETURN_DEL return float(charging_outlet_c(tank_c, params.charge_offset_: pinned by mutation-autofix
- custom_components/heatpump_optimizer/optimizer.py:1244 RETURN_DEL return model.marginal_cop(outdoor_temp, "buffer", state.buff: pinned by mutation-autofix
- custom_components/heatpump_optimizer/process_plant.py:296 GUARD_OFF if p.pump_inlet is not None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1160 BOOLOP if plumbing and key != valve_store.PLUMBING_LAYOUT: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1160 GUARD_OFF if plumbing and key != valve_store.PLUMBING_LAYOUT: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2271 RETURN_DEL return float(dhw_heat_kw(model.params, cop, temp, heat_per_c: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2535 GUARD_OFF if q_x is not None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2616 GUARD_OFF if measured_kw is not None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2618 GUARD_OFF if power_kw is None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2694 GUARD_OFF if params.pump_max_outlet_c is None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2705 CLAMP_DROP return cop * (heat_per_cop if cap is None else np.minimum(he: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2705 RETURN_DEL return cop * (heat_per_cop if cap is None else np.minimum(he: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2712 RETURN_DEL return dhw_added_power_kw(params, temp, 0.0, heat_per_cop): pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2719 GUARD_OFF if cap is not None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2720 CLAMP_DROP*2 heat_per_cop = np.minimum(heat_per_cop, np.maximum(cap - hea: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:2721 RETURN_DEL return added_power_for_heat_per_cop_kw(params, power_kw, hea: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3400 BOOLOP if store == "buffer" and store_temp is not None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3400 GUARD_OFF if store == "buffer" and store_temp is not None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 BOOLOP if ceiling is not None and dhw_power_thermal > 0.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 CMP_BOUND if ceiling is not None and dhw_power_thermal > 0.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3658 GUARD_OFF if ceiling is not None and dhw_power_thermal > 0.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3659 CLAMP_DROP dhw_power_thermal = min(dhw_power_thermal, max(ceiling - dhw: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3660 CLAMP_DROP * store.capacity_kwh_per_c / max(dt_hours, 1e-6)): pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4384 GUARD_OFF if flow_carnot_eligible: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:38 CONST CHARGE_OFFSET_MIN_K = 0.5: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:46 CMP_BOUND if not offset_k >= CHARGE_OFFSET_MIN_K: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:46 GUARD_OFF if not offset_k >= CHARGE_OFFSET_MIN_K: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:49 CLAMP_DROP return outlet if ceiling_c is None else np.minimum(outlet, c: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:49 RETURN_DEL return outlet if ceiling_c is None else np.minimum(outlet, c: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:55 CONST COUPLING_SPREAD_PRIOR_K = 5.0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:70 CMP_BOUND spread = offset_k if offset_k >= CHARGE_OFFSET_MIN_K else CO: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:75 BOOLOP if np.ndim(flux) == 0 and np.ndim(wood_c) == 0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:75 GUARD_OFF if np.ndim(flux) == 0 and np.ndim(wood_c) == 0: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:76 CLAMP_DROP*2 return max(min(flux, bound, room), 0.0): pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:77 CLAMP_DROP*3 return np.maximum(np.minimum(np.minimum(flux, bound), room),: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:77 RETURN_DEL return np.maximum(np.minimum(np.minimum(flux, bound), room),: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:83 RETURN_DEL return p.coupling_phi if p.coupling_phi is not None else c_w: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:96 BOOLOP return p.tank_coupling == TANK_COUPLING_JOINED and p.pump_in: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:96 RETURN_DEL return p.tank_coupling == TANK_COUPLING_JOINED and p.pump_in: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:105 GUARD_OFF if not tanks_coupled(p): pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:118 BOOLOP if p is None or not (p.two_tank_modelled and tanks_coupled(p: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:118 GUARD_OFF if p is None or not (p.two_tank_modelled and tanks_coupled(p: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:120 GUARD_OFF if pump_heat_kw is None or buf_c is None or wood_c is None: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:124 CLAMP_DROP max(0.0, pump_heat_kw), buf_c, wood_c, p.charge_offset_space: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:136 CMP_BOUND if ceiling_c is None or not offset_k >= CHARGE_OFFSET_MIN_K: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:136 GUARD_OFF if ceiling_c is None or not offset_k >= CHARGE_OFFSET_MIN_K: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:138 CLAMP_DROP return np.maximum(full_kw * (ceiling_c - temp_c) / offset_k,: pinned by mutation-autofix
- custom_components/heatpump_optimizer/valve_store.py:138 RETURN_DEL return np.maximum(full_kw * (ceiling_c - temp_c) / offset_k,: pinned by mutation-autofix

## Null control

### P2

- No answer stored (every install today): `tanks_coupled` is False, `_two_tank_rates` takes `q_x=None` and returns the expression it had, so separate tanks keep their floats; checked bit for bit (`np.array_equal`) over a 12-step trajectory for `two_tank_4way` with `separate`, and with `joined` plus the inlet at the buffer's bottom, against the unanswered plan; `single_tank_valve` and `valve_upper_direct_slab` with the joined answers against none (features_model.py, section "D12 rows of the coupling").
- The pump-off row of a joined plan equals the unanswered plan bit for bit (Q_x is 0 with no pump heat, and `x − 0.0 == x`).
- The ledger: with no plant, and with separate tanks, the detector books today's `displacement × demand` exactly and publishes no `fire_share` / `pump_origin_kwh` key (features_inputs.py).
- `apply_topology` naming no answer writes no plumbing key (test (g)); the process view's unanswered template equals P1's `{"tanks": "separate", "typical": true}`.
- Goldens: no golden install sets either key; `tests/golden/claimed_drift.txt` names no fixture for this part (the union below is the stack's).

### P1

- HW-N1 (no supply probe, no ceiling): offsets 0, no taper, the hot-water trajectory bit for bit the pre-change law's (`tests/features_model.py`, check `HW-N1`).
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` at this head 9a5286a91c: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`. Only `config_flow` is claimed by this stack (float-free, ADD-ONLY: the one options row), joining #4301's claim on the same fixture; main's #4321 `coord_*` claims are main's, kept by the merge.
- Every new check fails at the pre-change behaviour: the hand mutants above are those perturbations; (f)'s perturbation, the offset inside `compute_cop_dhw`, is the check's equality with the default-offset model.

## D12 matrix

### P2 (coupling)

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

### P1 (charging law)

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

### This repair (stale-step-1221), at 2bec071e67 on origin/main fd64c3bec2

- Failing test first: `PYTHONPATH=tests/hastub python3 tests/features_model.py` at b48b4015 plus the new check: `FAIL _fold_flow_lift: the coupling fold reads ... [seen=[None] commanded=(0.0, 3.0)]`, `1 of 322 FEATURE CHECKS (MODEL SEAM) FAILED`; at 2bec071e67 `ALL 323 FEATURE CHECKS (MODEL SEAM) PASSED`; `tests/features_inputs.py` `ALL 166 FEATURE CHECKS (inputs) PASSED`.
- Class barrier (the finder's harness, `python3 $MERGE/tests/class_ratchet.py`, sha1 008d216267c66cde9fc2807ee857feac83859e68 at origin/main, run in `$MERGE`, a worktree of the merge of origin/main 488b1e37c3 and the head, built by `git merge-tree --write-tree` + `git commit-tree`): with this diff applied, rc 0, `ok   N-stale-step-actuation: seams=30 at its recorded 30`, `RESULT classes=14 controls_run=11 void=2 failed=0`; null control, the same merge without it (b48b4015's tree): rc 1, `FAIL N-stale-step-actuation: seams=31 above its recorded 30 (#3764)`. The seam enumeration rule is `python3 $MERGE/tools/audit/classes/n_stale_step_actuation.py` (the class's enumerator, sha1 f9da2338bb68d5683f21b9546ee912df94942d39 at origin/main; neither file is on this branch, which predates them): 30 seams with the diff, the same 30 (file, function) pairs as origin/main 488b1e37c3 alone (`diff` of the sorted `SEAM N-stale-step-actuation` lines, line numbers stripped, against the reviewer's ev/class_ratchet-main.log at ef8113ba84c9 prints nothing and `&& echo IDENTICAL-SEAM-SETS` prints; with the diff reverted the same diff prints the one `_fold_flow_lift` line), so none is new and every one is already on main's recorded count; `_fold_flow_lift` is the one removed, closed in this diff. Why it counted: it called `_interval_measured_heat_kw`, a getter of the cut through `_commanded_split`, and reaches a write by name through `observe` / `_learning_frozen` / `fold_charge` / `fold_coupling`; after the diff it calls no getter and reads no cut.
- Scope: `python3 tests/closure.py select --diff b48b40157b05` prints `MODE: SCOPED -- 32 script(s) run, 11 scoped out`. Run at a831507f86 (`PYTHONPATH=tests/hastub`), 30 of 32 green; red `tests/entities.py` `3 of 3238 ENTITY CHECKS FAILED` (the N-confounded-learner census, `guard-missing: coordinator.py::_fold_flow_lift decides on no 'dhw_share'`, fixed in 2bec071e67) and `tests/features.py` `1 of 6488` (`the what-if solve takes the reading ...`, a check this diff does not reach, the tree edited under the run; it reads `ok` alone via `features_block.py` at 2bec071e67). At 2bec071e67: `tests/entities.py` rc 0 `ALL 3238 ENTITY CHECKS PASSED`; `tests/features.py` rc 0 `ALL 6488 FEATURE CHECKS PASSED`; `tests/features_model.py` `ALL 323`; `python3 tests/closure.py no-copies` rc 0. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <body>`: `PRE-PR: 2bec071e671e9ad13b2889659e8337974112e893 ... rc=0`.
- `python3 tests/structure.py`: rc 0 at 2bec071e67 after `--record` (fc9b66f6d9 read `FAIL class_excess_loc 16442 > 16440 (+2)`, `FAIL module_excess_loc 21589 > 21587 (+2)`).
- `python3 tools/audit/archscore/score.py --diff b48b40157b05` (this repair alone): `dS +0.0006 IMPROVES`, `coord_footprint 2521 -> 2520`; `score.py --diff origin/main` (fd64c3bec2): `dS -0.0011 WORSENS (inadmissible: coord_footprint 2518->2520)`.

### This repair (g-1220), at a21b7cd78a on origin/main b29766d502

- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 308 FEATURE CHECKS (MODEL SEAM) PASSED`; `tests/features_inputs.py`: `ALL 165 FEATURE CHECKS (inputs) PASSED`; `tests/doc_claims.py`: `ALL 476 checks PASSED`. These and `tests/entities.py` are the delta's scope: `python3 tests/closure.py select --diff 098328ac8d` prints `MODE: SCOPED -- 4 script(s) run, 39 scoped out`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3238 ENTITY CHECKS PASSED`, rc 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- The kill and triage counts are under `## Mutation proof`: 22 mutants over 18 sites, 17 killed, 5 survived, each survivor on a triaged site.

### This repair (f-1219), at 0b1e4a6fb4 on origin/main 160bfb8ce2

- `git merge-tree --write-tree origin/main 9b06298b68` exits 1 with a conflict in `tests/features_surface.py` only, as the reviewer found. After db1aeeffc3, `git merge-tree --write-tree origin/main HEAD` exits 0.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 831 FEATURE CHECKS (surface) PASSED`. Of these, 5 are `ok` lines under `-- R11-OWNER-TWO-TANK-COUPLING-COP P2: apply_topology stores the two-tank plumbing answers` and 3 under `-- R11-ROOM-SOURCE-ROLE-SLOTS: room-source roles as setup slots`. The reviewer read 828 at 9b06298b68.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 298 FEATURE CHECKS (MODEL SEAM) PASSED`. The reviewer read 297 at 9b06298b68, and the M14 check is the one added. `tests/features_inputs.py`: `ALL 149 FEATURE CHECKS (inputs) PASSED`.
- `python3 tests/structure.py` at 0b1e4a6fb4: `ok class_excess_loc 16439 <= 16439`, `ok max_class_loc 7442 <= 7442`, `ok module_excess_loc 21588 <= 21588`, `STRUCTURE RATCHET PASSED`.
- `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against 160bfb8ce2...` and `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`. This ran against a reused baseline (`DRIFT BASELINE CACHE HIT`). `tests/env_drift.py`: `NO STALE FIXTURE: 5 committed fixture(s)`. `tests/doc_claims.py`: `ALL 475 checks PASSED`.
- `tests/entities.py` did not finish locally. It was killed at its 1200 s bound (rc 124) while running beside the pin run on this 4-core host, so it is not judged here and the scoped CI lane covers it.
- Vacuous probe (round note), `vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)`: `VACUOUS-PROBE: PASS -- 17 changed production file(s); rule A 0, B 0, C 0 (26 line revert(s), 0 hand-owed)`.
- Scoped gate: `closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 41 script(s) run, 2 scoped out`. The repair's delta is a merge plus test lines, so only the scripts above were run here and the rest is left to CI.

### This repair (e-1219), at b7bb828169 against the previous head 603a640fbd

- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: at 603a640fbd `1 of 112 HARNESS HEADER CHECKS FAILED` (`FAIL the executed harnesses leave their committed output byte-identical [uncommitted: M dev/audit/rounds/round4/D6/claims.json; M dev/audit/rounds/round4/D6/claims.md]`, the CI failure reproduced); at b7bb828169 `ALL 112 HARNESS HEADER CHECKS PASSED`. The regenerated diff is C108 alone: `every relative link resolves (113 links)` -> `(114 links)`, result `114 links, broken=[], of which removed-by-the-export=[]`. Enumerator for the added link: `git diff $(git merge-base origin/main 603a640fbd)...603a640fbd -- README.md docs/ | grep '^[+-].*]('` prints one line, the `tank_coupling` row's `([how it works](how-it-works.md))`. Null control: at the merge base 734967f4b4, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` exits 0 and `git diff --quiet` holds (byte-identical).
- `tests / replay` (`synthetic-dhw-only.json: cycle_cost`): CI at 603a640fbd, job 155569624539, ruler ref_ms 31.23 (class ref31, budget cpu_ratio 2.2742): 2.423, its confirmation 2.4173, the memory-doubled arm 2.4118. Other heads' ref31 readings of the same fixture in the last two days (`actions/runs?created=2026-12-08..2026-12-19`, `CI code` runs, the `tests / replay` job log's `-- replay synthetic-dhw-only.json` line where `graded ... (class ref31)`): 2.2425, 2.3768, 2.1652, 2.1795, 2.2562. This container's ruler (ref_ms about 22) is no CI class, and its own spread hides the step: `tests/replay.py --one tests/replay/synthetic-dhw-only.json`, ten interleaved rounds pinned to one core, medians 2.3628 (merge base), 2.3399 (603a640fbd), 2.3907 (b7bb828169), each range about 0.25 wide. So the before/after reading here is the cycle's interpreter work, deterministic: cProfile `total_calls` over one `--one` run is 14241292 at the merge base, 14996521 at 603a640fbd (+755229, +5.3%) and 14487427 at b7bb828169 (+246135, +1.7%). Per function at 603a640fbd against the merge base: `marginal_cop` +225670 (118065 of them from `extend_dhw_temps`, 46127 from `_simulate_step_single`), `charging_outlet_c` +172173, `dhw_cap_per_cop_kw` +170241, `dhw_heat_kw` +147589. The replay check's green after is CI's to read.
- `PYTHONPATH=tests/hastub python3 tests/stress.py` alone, under `tests/gate_lock.py take --label fixer-4333-e`: at 603a640fbd `1 of 123 STRESS CHECKS FAILED`, the production-call check over 1.05x on light_new/shoulder 1.057x, summer/1z/dhw 1.146x, summer/1z/dhw/fuse-cap 1.150x, summer/2z/dhw 1.147x, summer/2z/dhw/pin-off 1.147x, summer/2z/space/wood-two-tank 1.058x, typical_slab/winter 1.168x (against origin/main b284abb1ea); whole-solve CPU `median 1.010x`. At b7bb828169 `ALL 123 STRESS CHECKS PASSED`, whole-solve CPU `median 0.999x`. The seven scenarios on the stress meter itself (`stress.production_calls` around `stress.build_case(**combo)`, one process per tree, the merge base 734967f4b4 as baseline): 1.013x, 1.023x, 1.041x, 1.033x, 1.033x, 1.044x, 1.039x in the order above; `solver_evals` and `solver_simulate_steps` identical to the base in every one (the plan unchanged). Wood-two-tank's residue: `valve_store.py` +8950, the scalar step's `two_tank_coupling_kw` -> `tanks_coupled` pair kept to hold cc.
- Bit-for-bit (the two fast paths compute the float the law computed): `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`; `features_model.py` `ALL 296 FEATURE CHECKS (MODEL SEAM) PASSED` (its D12 joined rows assert the batch twin equal to the scalar step bit for bit).
- Scoped gate: `closure.py select --diff $(git merge-base origin/main HEAD)` `MODE: SCOPED -- 41 script(s) run, 2 scoped out`. Run here at b7bb828169 (`PYTHONPATH=tests/hastub`): `structure.py` `STRUCTURE RATCHET PASSED`, `features_model.py` `ALL 296`, `features_dhw.py` `ALL 29 FEATURE CHECKS (DHW SEAM) PASSED`, `features_plan.py` `ALL 355 FEATURE CHECKS (PLAN SEAM) PASSED`, `features_cycle.py` `ALL 3`, `guard_pins.py` `ALL 602 GUARD PIN CHECKS PASSED`, `harness_headers.py` `ALL 112`, `optimality.py` `ALL 97 OPTIMALITY CHECKS PASSED`, `golden.py` as above, `stress.py` as above. The rest is left to CI.
- `python3 tests/structure.py`: the first cut of this repair read `FAIL class_excess_loc 16454 > 16444 (+10)`, `FAIL functions_cc_over_15 26 > 25 (+1)` (`_simulate_step_two_zone` cc 15 -> 16), `FAIL module_excess_loc 21608 > 21590 (+18)`; the committed head reads every row `ok` with no budget moved (`git diff 603a640fbd -- tests/structure_budgets.json` empty).
- `python3 tools/audit/archscore/score.py --diff 603a640fbd1774da3c34dac1229704881acca919` (the working tree at b7bb828169): `Architecture score: dS +0.0000 NULL`.
- D12: the repair adds no behaviour; it reaches the DHW axis (present/absent), the pump ceiling and charging offset (set/unset, which pick the fast or the law path), the mixing valve (throttled/unthrottled single-zone step) and the two-tank plumbing (joined/separate in the batch twin). Each row is driven by the checks already in the tree: golden's 57 installs and the stress sweep (no ceiling, no offset: the fast paths); `features_model.py`'s charging-law section (ceiling and offset set: the law path, killed when forced off, `## Mutation proof`); its D12 joined and joined-with-a-fire rows (batch twin = scalar step); the separate wood-two-tank stress scenario. Null control: goldens of installs not setting the keys byte-identical, above.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at 18673c6f86: `PRE-PR: 18673c6f86e2b9e951e559593ca9d5863165eaf1 00000000000000000 rc=0`; `node tools/policy/policy_lint.mjs --pr-body` `0 error(s)`; vacuous probe (`--base` the merge base 734967f4b4) `VACUOUS-PROBE: PASS -- 17 changed production file(s); rule A 0, B 0, C 0 (26 line revert(s), 0 hand-owed)`.

### P2

- `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED` after the re-records in 0b70558a09 and ba2494d8d8 (`git diff e15d24e1ba -- tests/structure_budgets.json`): class_excess_loc 16433 → 16457, max_class_loc 7451 → 7453, module_excess_loc 21562 → 21614; the merged base e15d24e1ba measures class_excess_loc 16434 (the +1 inherited from the stack's merges). See the raise justification section.
- `python3 tools/audit/archscore/score.py --diff e15d24e1ba` at the head: `Architecture score: dS +0.0000 NULL` (admissible: no metric rose). Before the payments it read `dS -8.6303 WORSENS (inadmissible: shared_inplace_writes 1->5; coord_footprint 2524->2530)`, then `dS -0.0265 WORSENS (inadmissible: literal_clone_copies 107->109)`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 285 FEATURE CHECKS (MODEL SEAM) PASSED`; `features_inputs.py`: `ALL 149 FEATURE CHECKS (inputs) PASSED`; `features_surface.py`: `ALL 831 FEATURE CHECKS (surface) PASSED`; `features_cycle.py`: `ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED`; `guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`; `typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED` (each at ba2494d8d8). At 53a5da579b: `features.py` `ALL 6489 FEATURE CHECKS PASSED`, `doc_claims.py` `ALL 475 checks PASSED` (the 40-word comment ratchet included); `features_plan.py`, `features_actuation.py`, `validate.py`, `ha_contract.py`, `wood_advisor.py`, `finite_boundary.py`, `edge.py`, `config_flow_steps.py`, `debug_collect.py` exit 0 at 0b70558a09. `entities.py` at 07fc514155 against the merged base e15d24e1ba in a second worktree: no FAIL line at the head that the base does not print (the `a3:*` rows fail at both, this container's stub). The rest of the scoped gate's 40 scripts (`closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 40 script(s) run, 2 scoped out`) is left to CI.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` at c73060dbec (production code since then differs only by the humidity argument of `pump_heat_now_kw`, which no golden install reaches: none sets the plumbing keys): `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`; every coord_* fixture `byte-identical to origin/main here`; `CLAIMED config_flow` (the stack's). Control: the run before c73060dbec printed `6 STALE CLAIM(S) vs origin/main`.
- Vacuous probe (`python3 vacuous_probe.py --repo . --head HEAD --base e15d24e1ba --body BODY.md`, the base this part's own delta starts at) at the head: `VACUOUS-PROBE: PASS -- 10 changed production file(s); rule A 0, B 0, C 0 (8 line revert(s), 0 hand-owed)`. Control: before the renumbered proofs were re-run the same command printed `FAIL -- ... C 4`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at the head: `PRE-PR: ba2494d8d898797c910a9229a35c97800921bf7a 00000000000000000 rc=0`.
- Test (a)'s energy residual (`_tc_step`, one sub-step of 0.05 h, metered 6 kW): below 1e-6 joined and separate (−1.0e-15 and −5.3e-16 at the measurement); the wood tank 30 → 30.67 °C joined, 30 → 29.56 °C separate.
- Section 5 / coupling-site enumerator at the head (`git grep -n "_two_tank_rates\|two_tank_active(\|free_heat_kw\|wood_energy_kwh\|two_tank_coupling_kw\|coupling_flux_kw\|wood_coupling_kw" -- custom_components/`): every rate call passes `q_x` (the scalar step and the batch twin, the two only callers); `free_heat_kw` is assigned in one place, × `fire_share`; the runtime ledger and the model both reach `coupling_flux_kw` (via `wood_coupling_kw` and `two_tank_coupling_kw`).

### P1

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

### coord_footprint 2520 -> 2523 at 707b584dbe and 849ec91ab9 (this pull request's own delta over origin/main)

Approval: mandate 7761231887 (scope all; CLAUDE.md rule 2), applied by the orchestrator on 2026-12-18 to the question at handoff-wip c202afb46e.
Payments tried: three, each priced with `python3 tools/audit/archscore/score.py --diff origin/main` and the per-function charged list of `metrics/footprint.coord_footprint` at the head against origin/main:
- Move `float()` into `flow_meter.dhw_reference_temp` so `at = ...` reads as delegation (-1). Not taken: it changes only what the counter sees and improves no code, which pays nothing (CLAUDE.md rule 2).
- Inline `observed` in `_cop_reference_curve` (-1). Not taken: it duplicates the BoolOp in both arms.
- Move the reference choice into a pure `flow_meter` function. Not taken: each arm's return stays in the coordinator, so it pays little or nothing, and it reworks reviewed code.
No change found pays the 3 and also improves the architecture.

Architecture score: dS -0.0017 WORSENS (inadmissible: coord_footprint 2520->2523)

At 2bec071e67 (stale-step-1221), three-dot against origin/main fd64c3bec2, `score.py --diff origin/main`: the stale-step repair pays one of the three (`coord_footprint 2521 -> 2520` against b48b4015); main's own moves since the measures above leave the PR's rise at 2.

Architecture score: dS -0.0011 WORSENS (inadmissible: coord_footprint 2518->2520)

### P2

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

### P1

Mandate 7761231887 (scope all).
Payments tried: the four law functions into `valve_store.py` (refused, an import cycle); a new module for the law (refused, a move that improves nothing, fixer.md step 17). Payments taken: the charging fold merged into `_fold_flow_lift` (one gate set and one attribution instead of a parallel `_fold_charge`; module −8, class −1); the hot-water evidence temperature moved out of the coordinator class into `flow_meter.dhw_reference_temp` beside `space_reference_cop` (module −2, class −1); `dhw_power_kw` collapsed onto `dhw_added_power_kw` at zero power (one inverse clip, measured bit for bit: `heat_per_cop_kw(params, 0.0)` is 0.0). The import cycle: `heat_per_cop_kw` lives in `thermal_model.py`, which imports `valve_store`. The remainder is the feature's own law, parameters and options row.

### The remerge (64588a885d)

The remerge's own figures at 64588a885d are superseded. The f-1219 repair re-measured them at 0b1e4a6fb4 against origin/main 160bfb8ce2, whose `tests/structure_budgets.json` reads class_excess_loc 16408, max_class_loc 7438 and module_excess_loc 21493. The head's budget file reads 16439, 7442 and 21588 (+31, +4, +95), all three raised. `python3 tests/structure.py` at 0b1e4a6fb4 prints `ok class_excess_loc 16439 <= 16439`, `ok max_class_loc 7442 <= 7442`, `ok module_excess_loc 21588 <= 21588` and `STRUCTURE RATCHET PASSED`. These are the same values as 9b06298b68 (`git diff 9b06298b68 0b1e4a6fb4 -- tests/structure_budgets.json` is empty). Control: #4301's e0c1f89a merged with origin/main alone measures 21508, so the stack carries +95 module lines over #4301 and #4301 pays 81 under main. This seat tried no further payment: its brief limits it to conflict resolution and the named repairs, and the P1 and P2 payments above stand.

`score.py --diff origin/main` at this head: `dS +0.8867 WORSENS (inadmissible: coord_footprint 2492->2523; params_over_10 6->8)`. Control, #4301's e0c1f89a merged with origin/main (local): `dS +0.8884 WORSENS (inadmissible: coord_footprint 2492->2520; params_over_10 6->8)`. Both inadmissible rises are therefore #4301's. This pull request's own lines move coord_footprint 2520 -> 2523 and dS by -0.0017, which is P1's figure. The raise stands under mandate 7761231887 (see the first subsection).

## Architecture score

### At 707b584dbe against origin/main 88f91c73

- coord_footprint 2520 -> 2523: `HeatPumpOptimizerCoordinator._cop_reference_curve` 10 -> 12, because `observed = ...` is a new BoolOp statement and `at = dhw_reference_temp(..., float(...), ...)` replaces `tank = float(...)` (counted as plumbing), so the nested call now counts; `coordinator._fold_flow_lift` 16 -> 17, the `fold_charge` and `fold_coupling` calls less the guards it merged. Every other entry of the charged list is identical at both ends.

### P2

- `coord_footprint` 2493 -> 2524: the stack's, P1's (#4333) charging-law folds and #4301's room-source wiring; this part's own delta holds it at 2524 (its two feeds are delegations).
- `params_over_10` 6 -> 8: the stack's (#4333, #4301); this part adds no function over ten parameters (`FlowCurveBias.fold_coupling` takes eight).

### P1

- `coord_footprint` 2521 -> 2524 (2514 -> 2517 before the merges): the charging sample's one fold call and its two probe reads inside `_fold_flow_lift`, and the hot-water reference's observed flag; the separate `_fold_charge(coord, ...)` the previous WIP carried (2514 → 2520) is gone.

## Group carries

The six carries on this group in `dev/programme/rosters/wave-r11-groups.json` (`handoff/audit-r11-roster` bd7d4e55b2), by 0-based index:
- Carry 0 (the hot-water charge taper at the outlet limit): built in P1 (#4333), this part's base; nothing here.
- Carry 1 (the plumbing answers on the setup tab, saved through `apply_topology`): the stored half is built here. `apply_topology` validates `tank_coupling` / `pump_inlet` server side and stores them in the entry options beside the layout; the coupling reads those stored answers through `ThermalParameters`, never a second copy; an install that never saves one keeps its options (test (g)'s null control). The setup tab's editor that writes them, and test (e), are P3, the design's named split part.
- Carry 2 (from r11-owner-setup-process-view-p1, item 53bfc958): built here: `plant.templates.coupling` reads the stored answer (`"typical"` false once answered, `"inlet"` published once answered); unanswered it is still P1's `{"tanks": "separate", "typical": true}` (`features_surface.py`, "process view: the coupling template ...").
- Carry 3 (from r11-owner-setup-process-view-p1, item c1896141, the stored hot-water exchanger answer jacket | coil): not built in this part. It is setup-tab plumbing vocabulary the design's section 3 does not plan as a P2 key (it reuses the combi and wood-coil toggles for the hot-water kind), so it stays with P3, the part that edits every plumbing answer; `plant` reads the missing default until it lands.
- Carry 4 (from P1, item c43bbab5: P2 reads `charge_offset_space_k`): done: the coupling's outlet (`charging_outlet_c(T_buf, offset, ceiling)`) and its spread read it, the 5 K prior standing in below 0.5 K.
- Carry 5 (from P1, item 7667dca2: P3 after P2): P3 stacks on this handoff.

## Red checks

- `tests / fast (3.14, 4/4)` (`tests / fast (3.14)` in `merge_train.py owed-reds`): red at b48b4015 on class_ratchet.py (main's `tests/`), `N-stale-step-actuation: seams=31 above its recorded 30`. Cause: `_fold_flow_lift`'s coupling fold read the measured heat on `_commanded_split()`, the cut, not the closing interval's split; fixed at 2bec071e67 (`## Head`, `## Figures`). Cheaper detector: none was owed to this branch: `class_ratchet.py` landed on main after the branch's last main merge (40fe2ac21c, 83d37d3efe), and it runs locally in seconds once on the tree; a fixer re-reading the merge with main runs it (this repair did). Carry: dismissed: closed in this PR
- `tests / mutation`: green at b48b4015 (job 156428577487); the 5bef5ca87e red below is resolved.

Read at 603a640fbd (run 50420209866 and its checks), the owed set from `python3 tools/audit/seat/merge_train.py owed-reds`: `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`. No CI run of this head exists yet. Resolved by this repair and dropped: `tests / fast (3.14, 4/4)` (`harness_headers.py`), `tests / replay` (`synthetic-dhw-only.json: cycle_cost`) and the `stress.py` production-call line (`## Figures`, this repair).

- `gate`: red at 603a640fbd as the roll-up of the lanes here. `git merge-tree --write-tree origin/main HEAD` exits 0 against b284abb1ea. No cheaper detector: that command already names a conflict locally before the push.
- `budget-raise-gate / budget-raise-gate`: red by design until the approval is recorded at the head: module_excess_loc 21493 -> 21588, class_excess_loc 16408 -> 16439 and max_class_loc 7438 -> 7442 over origin/main 160bfb8ce2's `tests/structure_budgets.json`, measured at 0b1e4a6fb4 and approved under mandate 7761231887 (scope all), `## Raise justification`. The f-1219 repair moves no budget (`git diff 9b06298b68 0b1e4a6fb4 -- tests/structure_budgets.json` is empty). No cheaper detector is owed: `tests/structure.py`, run before the push, is the gate's own input.
- `arch-score / arch-score`: `python3 tools/audit/archscore/score.py --diff origin/main` at 707b584dbe and at 849ec91ab9 prints `dS -0.0017 WORSENS (inadmissible: coord_footprint 2520->2523)`. At 0b1e4a6fb4 against origin/main 160bfb8ce2 it prints `dS -0.0017 WORSENS (inadmissible: coord_footprint 2517->2520)`, the same +3, and `score.py --diff 9b06298b68` prints `dS +0.0000 NULL` for the f-1219 repair. The e-1219 repair's own delta reads `dS +0.0000 NULL` (`score.py --diff 603a640fbd`). The one rise is explained per function under `## Architecture score`, gate.py's explained-rise path. No cheaper detector: the score already runs locally before the push.
- `tests / fast (3.14)` via `entities.py`: `ALL 3222 ENTITY CHECKS PASSED` at 64588a885d; shards 1/4 to 3/4 green at 603a640fbd.
- `tests / mutation`: red at 5bef5ca87e (job 155946849384, `MUTATION TABLE REFUSED -- 764 unpinned site(s) ... 145 of them added by this diff`); mutation-autofix (job 156117416148) pinned every kill as 098328ac8d and left 18 added sites alive. This repair kills 13 of them (17 mutants, `## Mutation proof`) for that lane to pin, and triages the other 5 as equivalent in this diff: 0 of the 18 left without a killing check or a triage row. Cheaper detector: prepr.sh's step 6d (`ci_predict.py`) already lists the unpinned added sites locally; the survivors were known before CI, and the seat that could not finish `--pin-killed` locally left them to the lane by design. Carry: dismissed: answered by this repair
- `tests / coverage-ratchet`: red at 603a640fbd (job 155596930651: `FAIL every module >= 95.0 %  (1 below)`, `flow_lift.py: 93.68 %`). The coverage lane is CI-only here; this repair adds no `flow_lift.py` line, and its brief names only the two reds above, so the coverage line is the orchestrator's to route. Carry: dismissed: outside this repair's brief, owed at the head for the orchestrator
- `tests / nightly-ha (floor)`, `tests / nightly-ha (stable)` and `tests / nightly-status`: outside the owed set (`merge_train.py owed-reds`).

## Forward-carry

Destination file: `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, for the item below:

- P3 (setup-tab editor) after P2. Carry: R11-OWNER-TWO-TANK-COUPLING-COP

## Friction

- dev/governance/roles/fixer.md: cost: (stale-step-1221) the step ref still held the previous seat's 6e57277c9f; step pushes are commits with it as first parent and the code tip's tree, keeping the ref fast-forward. Carry: dismissed: closed in this PR
- dev/governance/rules/gate-scoping.md: cost: (stale-step-1221) prepr.sh ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` as the brief directs; the one-line production change moves no closure. Carry: dismissed: closed in this PR

- dev/governance/roles/fixer.md: cost: (g-1220) `mutation_table.py --pin-killed` at a21b7cd78a spent its first 40 minutes on driver baselines (`env_drift.py` alone 398 s) on this 4-core host and had pinned nothing at handoff; the kills are measured per mutant instead (`## Mutation proof`) and left to mutation-autofix. Carry: dismissed: the seat's own environment, no tree change
- dev/governance/roles/fixer.md: cost: (g-1220) the step ref still held the previous seat's 8a83c729c1; this seat's step pushes are commits with it as first parent and the code tip's tree, keeping the ref fast-forward. Carry: dismissed: a leftover ref, no tree change
- dev/governance/rules/gate-scoping.md: cost: (merge-main 1219) prepr.sh ran with `PREPR_SKIP_CLOSURES=1` (`fixer.md` step 5, prepr runs scoped); the merge changes no measured closure (`## Head`). Carry: dismissed: the standing ruling, no finding
- dev/governance/roles/fixer.md: cost: (merge-main 1219) `refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217` still held the Dec 17 seat's BLOCKED.md commit 7893413f56, not deleted after that seat's later body push, so this seat's step push was non-fast-forward; it was pushed as 8a83c729c1, a commit with that stale commit and the merge head as parents and the merge head's tree, keeping the ref fast-forward. Carry: dismissed: a leftover ref, no tree change
- dev/governance/roles/fixer.md: cost: (d-1218) `mutation_table.py --pin-killed --base origin/main` did not complete here in three attempts: stopped at the harness's 30-minute background default, then at its 2-hour cap, then lost to a container restart after 5 h 55 min detached, still past its driver baselines with no pin written. No pin commit is in this head; `tests / mutation`'s killed mutants are left to mutation-autofix (`ci-autofix.md`, fixer.md step 2: `--pin-killed` is that lane's). Carry: dismissed: the seat's own environment, no tree change
- dev/governance/roles/fixer.md: cost: (P2) the seat's routing guard refused inline reads past five per prompt for the whole session (a read of a file just edited counted), so discovery and three implementation slices went to subagents whose code then needed the structural payments under `## Raise justification`. Carry: dismissed: a session-environment guard, not a repository rule.
- dev/governance/rules/gate-scoping.md: cost: (P1) prepr.sh ran with `PREPR_SKIP_CLOSURES=1` (owner ruling, round note); closures-autofix covers the pull request. Carry: dismissed: the standing ruling, no finding
- dev/governance/roles/fixer.md: cost: (P1) `features.py`, `entities.py` and `mutation_table.py --pin-killed` were stopped at the harness's 30-minute background default on a 4-core host and re-run with a 2-hour bound; the figures above are the re-runs'. Carry: dismissed: the seat's own environment, no tree change
- dev/governance/roles/fixer.md: cost: (P1) the first `mutant_run.py --spec` with one command chaining four seam scripts printed `UNMEASURED NULL` (the unedited tree passed 600 s under the concurrent check suite); re-run per seam with `--timeout`, the results above. Carry: dismissed: the seat's own environment, no tree change
- CLAUDE.md: contradiction: (P1) the fire body pinned `git config user.name hpo-fixer`, the brief's standing terms said `tvofi`; commits carry hpo-fixer, the fire body's newer explicit line. Carry: dismissed: identity of the seat's commits only, the App authors the pull request

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.





