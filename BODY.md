R11-OUTSIDE-HYBRID-SOURCE part 1, the kernel: a priced second heat source (pellet, district heat, gas, oil) in series on the valve's flow, per the approved design at 4f7c96badd (design/r11-outside-hybrid-source, decision 0014). Outside request #4001 by Markus8510.

Off by default and inert in this part: no option, no caller in `optimizer.py` or the coordinator passes a source yet, so every plan and fixture is today's. What lands is D2's law in `valve_store.series_lift`, reached at the three valve sites (`single_valve_rates`, `valve_two_zone_delivery`, the batch branch) through `simulate_step`'s `source` argument, the `WeatherSeries.source` field that `from_horizon` copies, and one trailing source track on `simulate_trajectory`, `simulate_trajectory_with_dhw` and `simulate_trajectory_batch` (None when off). The valve-store law moves out of `thermal_model.py` into `valve_store.py` beside the lift, which pays the module's growth (`module_excess_loc` re-recorded down at the earlier merge, no raise). Parts 2 to 4 (objective and reference, options and coordinator, the saving) follow as their own builds; part 4 waits on R11-OWNER-WOOD-COST-SAVING (orchestrator decision 2026-12-03T10:24Z).

The COP sibling R11-OUTSIDE-COP-SOURCE (design at 37fdcb7a13, merged as #4013 at 37086c73d8): `ThermalModel.marginal_cop`, `compute_cop` and `compute_cop_dhw` have the same argument lists and return annotations at 17c0fdfc79, at 37086c73d8 and at this head (ast-unparsed, below). Part 1 reads none of them.

The law, D2: emitter heat q = ua × (flow − zone); return R = flow − q ÷ W with W = ua × design flow-to-zone ÷ design spread; lift-to L = max(curve, hold); store share f = (min(tank, L) − R) ÷ (L − R); source = q − f q, clipped to the capacity. A tank at or above L gives f = 1 and no source heat (today's law); a tank below the return gives f < 0 and the source warms the pump's section.

## Head

d8e1ed30f6cee1e623a66ed2ec1a95c4a3f99e23, a merge of origin/main 37086c73d85be71e3f64b801695be40ed9befa92 (origin/main's tip at 2026-12-05, UTC) into the part-1 checkpoint. The harness, mutation-proof, score and scoped-gate figures were taken at 56ac96979a; the commits after it touch no production code: `tests/structure_budgets.json` recorded down, two ledger marks re-anchored to `_valve_two_zone_batch`, three closures re-recorded with `derive_closures.sh --single` for `valve_store.py`, `tools/ci/selftest_closures.json`'s regret-oracle step re-recorded with `selftest_scope.py record` (it now reads `cop_law.py` and `valve_store.py`), and `tools/audit/regret_oracle.py` unpacking the eighth track (its `--self-test` raised `too many values to unpack (expected 7, got 8)` and now passes its 64 arms). `tests/structure.py` and `tests/entities.py` were re-run after them, green.

## Mutation proof

Drawn revert: `python3 tools/audit/seat/mutant_run.py --probe --diff 37086c73d85be71e3f64b801695be40ed9befa92...HEAD --mutant 'custom_components/heatpump_optimizer/thermal_model.py:3724 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` printed
`PROOF custom_components/heatpump_optimizer/thermal_model.py:3724 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`.

Hand-owed (`valve_store.py` is a new file, so its lines are added, not drawn), each run with `PYTHONPATH=tests/hastub python3 tests/features_model.py` and the file restored after:
- the return temperature, `* spread_ratio` dropped in `series_lift`: 3 checks FAIL, among them `hybrid source: curve 35, spread 5 K, slab 24, tank 30 at a design flow-to-zone of 11 K returns at 30 ...` (the 11 K row's share reads 1.09, not 0).
- the share's numerator, `np.minimum(tank_c, lift_c)` → `tank_c`: 3 checks FAIL, among them `... a tank at or above the lift-to temperature books no source heat ...` (`at the lift` books −13.6 kW) and the kernel's `tank at lift` and `sub-step parity` arms.
- the capacity clip, `src * clip` → `src`: 3 checks FAIL, among them the kernel's `cap clips` arm, single- and two-zone.

## Null control

At the merge base 37086c73d8 the harness does not run: `ImportError: cannot import name 'valve_store' from 'heatpump_optimizer'` (no law exists to measure). At the head, the source off is today's arithmetic: `null single` and `null two-zone` print `max|zero - none| scalar 0.0e+00 batch 0.0e+00`, the track None when the source is None, and a tank at the lift books `hot 0.000000 kW`. The share arm's own control is its perturbation: a law that read neither the spread nor the hold would print one share across each row; it prints −0.706, −0.024, +0.488 over a 3, 5 and 10 K spread and 1.000, 0.736, 0.482 for no hold, 45 and 55 °C. Golden fixtures: `GOLDEN_MODE=drift` against the merge base, byte-identical; neither claim file is touched (`git diff 37086c73d8...HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` is empty).

## Figures

- harness `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_outside_hybrid_source.py` (sha1 11241877d3833972735a4387c3645a2ead91f5b8): share kernel against the water-side balance written from mass flow over tank 22 to 42 °C, `|diff|` at most 1.11e-15; cap rows single-zone, capacity inf/2/1/0.5/0.2 kW: source 17.693/17.208/15.734/11.748/4.700 kWh, last room 20.637/20.610/20.525/20.273/19.937 °C against 19.759 °C with no source; two-zone source 31.751/31.694/22.500/11.250/4.500 kWh, room 20.929 down to 19.225 °C against 19.044 °C.
- gate `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=37086c73d85be71e3f64b801695be40ed9befa92 ./tests/run.sh`: `MODE: SCOPED -- 34 script(s) run, 5 scoped out.`, every script green but tests/entities.py (a stale survivor mark, re-anchored in this diff, then `ALL 2896 ENTITY CHECKS PASSED`) and tests/structure.py (two gains not yet recorded, recorded in this diff, then green).
- model-seam features `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 49 FEATURE CHECKS (MODEL SEAM) PASSED` (the 8 hybrid-source checks are this group's; they moved here from `tests/features.py`, whose freeze takes no new line).
- COP signatures, `ast.unparse` of each `FunctionDef`'s args and returns in `thermal_model.py` at 17c0fdfc79, 37086c73d8 and HEAD: identical across the three for `compute_cop`, `marginal_cop` and `compute_cop_dhw`.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 37086c73d85be71e3f64b801695be40ed9befa92 HEAD`: `Architecture score: dS +0.0000 NULL`.
- valve law sites, `git grep -n -e "_valve_flow_set(" -e "_tank_bounded_draw(" -e "emitter_delivery(" -- custom_components/heatpump_optimizer/thermal_model.py custom_components/heatpump_optimizer/valve_store.py`: in this diff, `single_valve_rates`, `valve_two_zone_delivery` and the batch branch; out by D3, `_valve_draw_circuits` and `valve_charge_demand` (the reference) and the flow-set reader.

## Red checks

- `mutation` at d8e1ed30f6ce: red by construction on the 37 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. The cheaper detector is this body's own driver run, already taken: no site waits on CI to learn whether it is killed.

## Unpinned sites

Each site below was driven at e88ca1b5d7's tree (production code identical at the head), one mutant per site, through `mutation_table.inventory()`'s own mutant (a scratch driver writing it in place and running tests/features_model.py, then tests/features_actuation.py, then tests/validate.py, stopping at the first red). Killed sites are pinned by `mutation-autofix` after the push.

- `custom_components/heatpump_optimizer/thermal_model.py:2470 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:3793 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:3849 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4445 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4447 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4497 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4530 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4535 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4571 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4641 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:125 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:129 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:145 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:319 CMP_BOUND`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:319 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:321 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:331 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:336 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:341 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:341 CMP_BOUND`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:341 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:348 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:358 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:383 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:391 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:403 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:407 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:436 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:438 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:439 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:446 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:454 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:454 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:467 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:467 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:476 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:145 CLAMP_DROP`: killed by tests/features.py (`1 of 6461 FEATURE CHECKS FAILED`: `single-zone valve: charging stops at buffer_max_temp and books the refusal`, tank 70.87 C); pinned by `mutation-autofix`.

The diff mutants `prepr.sh` drew whose `MUTANT_CMD` (`tests/features_model.py`, then `tests/validate.py`) left them alive, each killed by a driver that reaches it, one hand mutant per site applied in its own worktree:
- `tools/audit/regret_oracle.py:161 LINE_REVERT` and `tools/audit/regret_oracle.py:168 LINE_REVERT`: `mutant_run.py --probe ... --cmd 'python3 -I tools/audit/regret_oracle.py --self-test'` prints `PROOF ...: killed by tools/audit/regret_oracle.py, which the diff changed; green on the head and on an inert edit` for each.
- `custom_components/heatpump_optimizer/dhw_planner.py:823 LINE_REVERT`: killed by tests/features.py (`_r7d203_coil_mismatches`: `TypeError: cannot unpack non-iterable NoneType object`, the wood coil read takes the source track).
- `custom_components/heatpump_optimizer/dhw_planner.py:823 STMT_DEL`: killed by tests/features.py (`NameError: name 'wood' is not defined`).
- `custom_components/heatpump_optimizer/thermal_model.py:2144 LINE_REVERT`: killed by tests/features.py (`NameError: name '_buffer_capacity' is not defined` in `dhw_store_of`).
- `custom_components/heatpump_optimizer/thermal_model.py:3375 LINE_REVERT`: killed by tests/features.py (`NameError: name '_valve_flow_set' is not defined` in `flow_target_for_indoor`).
- `custom_components/heatpump_optimizer/thermal_model.py:3375 RETURN_DEL`: killed by tests/features.py (`2 of 6461 FEATURE CHECKS FAILED`).
- `custom_components/heatpump_optimizer/thermal_model.py:4179 STMT_DEL`: killed by tests/features.py (`3 of 6461 FEATURE CHECKS FAILED`).

## Forward-carry

- Carry 0 (item 2ac4c7cc), to part 2 (`optimizer.py`): R11-OUTSIDE-COP-SOURCE's map now changes what `marginal_cop` and `compute_cop` return and `lift_factor` dispatches a lift normalisation; price the pump's heat through those, as the carry from r11-outside-cop-source (item 2ac4c7cc) states. Carry: R11-OUTSIDE-HYBRID-SOURCE
- Carry 1 (item 1dbaf4b7), to part 2: the fuel term enters `objective` itself, never after `_lowest_arm`, or the descent arms rank on one value and publish another; the control is the features check `the branched solve scores the operand and the unpriced arm exactly as each runs alone` (carry item 1dbaf4b7). Carry: R11-OUTSIDE-HYBRID-SOURCE
- Carry 2, to part 3: the reporter's comment on #4001 (2026-12-02 20:29Z) asks for a setting that switches the boiler on or off and a switch that hands the boiler to manual control; part 1 provides only the kernel's source argument (capacity zero is off, bit for bit), so both are part 3's options, re-measured at its base. Carry: R11-OUTSIDE-HYBRID-SOURCE
- Carry 3, to part 4: it waits on R11-OWNER-WOOD-COST-SAVING, which builds the per-source saving interface with wood as its first supplier (orchestrator decision 2026-12-03T10:24Z); parts 1 to 3 do not wait on it, and this part touches no saving surface. Carry: R11-OUTSIDE-HYBRID-SOURCE
- Parts 2 to 4: the design's fixer notes n1 to n6 and r1 to r7 bind the parts they name; none is part 1's. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
