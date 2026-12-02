R11-OUTSIDE-COP-SOURCE part 1 of 2: a user performance map prices COP. Outside request #4002 by Markus8510. Part of #4002; part 2, the observed-COP sensor, is the approved design's second pull request.

The design is `design/r11-outside-cop-source` at 37fdcb7a13, and `design-verdict/r11-outside-cop-source` f6691adce3 approved it with `Design review: approve`. Under a map, the COP law (`ThermalModel._cop_law`) and its batch twin (`_batch_cop`) dispatch to `cop_law.priced`. That prices the map's bilinear COP times the learned `cop_scale`; the learned defrost derate multiplies it only when the map declares no defrost; and the 1.0 floor holds. A store's water (a throttled tank, the hot-water tank) is floored at the 35 °C reference first; a direct plant's curve reads the map's own lower rows. Above the top row, the top row is multiplied by `cop_law.carnot_ratio` of the supply to that row. The learned scale restarts (`cop_law.scale_key`) when the stored `cop_law_anchor` differs from the law in force; the anchor is the map's fingerprint, written only under a map. The map is entered as text on the thermal_model options page and refused at save with one error key per rule. Off by default; with it off, every value-bearing golden fixture is byte-identical.

Departures from the design note, each measured or forced:
- `MeasuredCop.drop_held` is not added. `held` is not in `MeasuredCop.as_dict` (`custom_components/heatpump_optimizer/accuracy.py`), so it is empty at every load and a drop there would be dead code; n7's order pin is moot.
- `cop_basis` is published only under a map (`"map"`, through `cop_law.basis_view`), absent on the nameplate, and not `"nameplate"|"map"`. `tests/env_drift.py --all` refuses a structural change to a value-bearing fixture, claimed or not, and a key added to every nameplate payload moved five `coord_*` fixtures.
- n9: the Carnot ratio above the top row is taken at the rating outdoor (`cop_reference_temp`, 7 °C) for every outdoor. Any ratio that varies with outdoor falls as the weather warms and inverts a flat top row; the check "a flat top row stays non-decreasing in outdoor for a 65-75 °C tank" pins it.
- n1's Carnot extraction was taken, then reverted on the nameplate law. One `cop_law.carnot_ratio` for `flow_lift_factor`, the batch twin and the map adds a call per solve step, and `tests/stress.py` refused the growth on unchanged plans: 1.087x, then 1.056x, against its 1.05x allowance. The nameplate law spells the ratio inline, verbatim from the base, and the defrost lookup (`_derate_factor`) is called only when a derate is learned.
- Files outside the roster list: `sensor.py` (the COP attribute the design names); `payload.py` (`LearningView` declares `cop_basis`); `docs/architecture.md` (the module map, claims.py C33); `translations/de.json` and `sv.json` (claims.py C112); `dev/audit/harnesses/features_freeze.py` (`cop_law` joins the model seam's module list; no placed span imports it, so none moves); `dev/audit/rounds/round4/D6/claims.py` and its register; the new `tests/features_model.py`, the model seam's script of the features.py freeze, registered in `tests/run.sh` and `tests/case_select.py`; `tests/config_flow_steps.py`; and `tests/entities.py` (the payload census lists `cop_law.basis_view`). `tests/features.py` gets one in-place edit with no growth: its reachability probe lists `cop_map` beside the validated fields a numeric sentinel cannot reach.

## Head

16c2aa5f4194349379f00b3c700bb6a5c972dc6c, measured on origin/main 6aee1e5b92 (the merge base), 2026-12-02T12:35Z. The branch merged origin/main 6aee1e5b92 by hand: `tests/ci_budgets.json` conflicted on its reason only, both sides having recorded script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 for one new script each (tests/features_model.py here, tests/boost_duration.py on main). The merged rows read 64 and 76: script_runs_per_push is tests/entities.py's `_cir_once_count` measured on the merged tree (closures 39 + coverage fast 25 = 64; 62 = 38 + 24 at 6aee1e5b92, the control); script_runs_full_case_pr has no offline instrument (`ci_ratchet.derive` reads it from full-case pull-request run artifacts only) and moves by the same measured +2. Every figure below was re-taken on the merged tree. The step ref carried a BLOCKED.md commit (f82633f20e), deleted in 4e0a2d4727 before the merge; the tree before the merge equals 3dea752d72's. After the merge, `tools/pr/ci_predict.py` predicted one UNDER-SCOPED red: main's tests/boost_duration.py reaches cop_law.py through thermal_model.py, so 16c2aa5f41 records its closure with `tests/derive_closures.sh --single tests/boost_duration.py` (Linux; one entry added).

## Mutation proof

Each mutant was applied alone to a worktree at the head and the script named was run (`tests/features_model.py` unless stated). The driver is out of tree; each line names its edit. All 24 KILLED; the first failing check is shown.

- `cop_law.map_cop` outdoor index `- 1` -> `- 2`: FAIL bilinear in the second outdoor interval: (4.5 °C, 35 °C) = (3.0 + 4.0) / 2
- outdoor weight halved: FAIL bilinear between nodes: (0 °C, 45 °C) = 43.4/18
- supply weight zeroed: FAIL bilinear between nodes: (0 °C, 45 °C) = 43.4/18
- outdoor clamp dropped: FAIL outdoor outside the axis holds the edge column
- supply clamp dropped: FAIL a tank above the top row pays the Carnot lift from it
- above-range branch off: FAIL the lift ratio above the top row is floored at 0.25
- above-range ratio at the live outdoor instead of the rating outdoor (n9): FAIL a tank above the top row pays the Carnot lift from it; FAIL a flat top row stays non-decreasing in outdoor for a 65-75 °C tank
- `cop_law.priced` tank floor dropped: FAIL a throttled tank at 25 °C prices the 35 °C reference row
- defrost property ignored in `cop_law.priced`: FAIL a map declared with defrost takes no learned derate on top
- resistive floor dropped under a map: FAIL the resistive floor holds under a map: 1.5 x a scale of 0.6 prices 1.0
- `cop_law.carnot_ratio` floor 0.25 dropped: FAIL the lift ratio above the top row is floored at 0.25
- `cop_law.law_moved` returns False: FAIL the COP scale restarts only where the stored law differs
- `cop_law.anchor_entry` always writes (n11): FAIL the anchor is written only while a map is in force
- fingerprint without the defrost property: FAIL the defrost property is part of the fingerprint
- ragged refusal off: FAIL the options flow refuses each malformed map with its own key
- axis-order refusal off: FAIL the options flow refuses each malformed map with its own key
- `_cop_law` map branch off: FAIL a map node prices map x the learned scale: (-7, 35) = 2.0 x 1.1
- `_batch_cop` map branch off: FAIL the batch twin equals the scalar law bitwise on every tank
- `_cop_law` nameplate derate guard off: FAIL with no map the nameplate law still takes the learned derate, in the band only
- `compute_cop_dhw` without `tank=True`: FAIL a hot-water tank at 25 °C prices the 35 °C reference row
- `compute_cop` throttled flow without `tank=True`: FAIL a throttled tank at 25 °C prices the 35 °C reference row
- `lift_factor` under a map returns `flow_lift_factor`: FAIL the health watch's lift factor under a map is the map's own ratio
- `_try_thermal_model_save` without `_cop_map_errors` (`tests/config_flow_steps.py`): FAIL a malformed performance map is refused on its field and not stored; the corrected one saves
- `_cop_map_errors` returns `{}` (`tests/config_flow_steps.py`): FAIL a malformed performance map is refused on its field and not stored; the corrected one saves

Earlier passes left five survivors: the index pick, the resistive floor, the ratio floor, the options-page wiring, and the nameplate derate guard. Each gained the check named above.

## Null control

- Map off is byte-identical. `tests/env_drift.py --all` against 6aee1e5b92 in one environment: `config_flow` is the one fixture that moved (five leaves added; float-free, so claimed and re-recorded). The other 55 are byte-identical, `cop_scale_learned` and `direct_flow_carnot` among them, and still match their committed files.
- `dev/audit/harnesses/r11_cop_map.py` prints the same `off_digest` at the base and at the head. Perturbing the nameplate lift (`flow_lift_factor`'s ratio x 0.999) moves the digest, so an equal digest is not vacuous. With the batch twin's map branch off, `parity` reads 63 instead of 0.
- Null control (2): a map sampled from the nameplate law at its own nodes equals that law to 1e-12 at every node and differs between them.
- Null control (4): rows 25 and 35 °C, the 25 row 20 % higher. The throttled tank at 25 °C prices 2.0 (the 35 row); the curve at 25 °C prices 2.4 (the 25 row).
- Null control (6): with the derate at 0.8 in -5..5 °C, `cop(0)` reads 3.2667 with defrost declared and 2.6133 (x 0.8) without; `cop(12)` reads 4.6 both ways.
- `tests/features_model.py` at the base fails on its import: the base has no `cop_law`.

## Figures

- The model-seam checks, at the head: `PYTHONPATH=tests/hastub python3 tests/features_model.py` (ALL 24 PASSED); at the base, the same script fails with an ImportError on `cop_law`.
- The options-flow page, at the head: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` (ALL 764 checks PASSED).
- The harness at the base and at the head: `python3 -I dev/audit/harnesses/r11_cop_map.py <root>`, sha1 de5a397e5d5c3620b0b2ebd31ad72b82511ca871. Base: `RESULT off_digest=f3c188561412 parity=na map_cells=0`. Head: `RESULT off_digest=f3c188561412 parity=0 map_cells=135`, `lower_floor tank25=2.0 curve25=2.4`, and `derate_map` 3.2666666666666666 (with defrost) against 2.6133333333333333 (without).
- Golden drift, one environment, against the merge base: `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 6aee1e5b9277ca4291223fa50a1e3fd9221d8072`. rc 0: NO UNCLAIMED DRIFT over 56 scenarios, NO STALE FIXTURE over 56, CLAIMED config_flow.
- The structure ratchet at the head: `python3 tests/structure.py` (STRUCTURE RATCHET PASSED after the two re-records).
- The architecture score: `python3 tools/audit/archscore/score.py --diff 6aee1e5b9277ca4291223fa50a1e3fd9221d8072`.
- The production-call allowance and the suite: `PYTHONPATH=tests/hastub python3 tests/stress.py`. ALL 122 STRESS CHECKS PASSED, run alone under the gate lease.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`. ALL 2851 ENTITY CHECKS PASSED.
- The seam of the new span: `python3 -I dev/audit/harnesses/features_freeze.py --seam tests/features_model.py` (model); `python3 -I dev/audit/harnesses/features_freeze.py --check` (HOLDS, 0 refusals).
- The claims register: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` (claims_false=0, arch_map_missing=0, config_defaults_compared=97).
- The live mandate: `gh api repos/tvofi/heatpump_optimizer/issues/comments/6893738184` (tvofi, scope all, until 2026-12-15T12:00Z), with no revoking comment by tvofi on #201 or #3394 naming it.

## Architecture score

Architecture score: dS -2.0104 WORSENS. Two metrics rise.
- duplication_copies 11 -> 13: the map's `cop_law.carnot_ratio` repeats the nameplate law's inline Carnot expression. Sharing it puts a call on every solve step of the nameplate law, and `tests/stress.py` refused that at 1.087x and 1.056x production calls against its 1.05x allowance. The nameplate law therefore keeps the base's text verbatim.
- literal_clone_copies 114 -> 116: the performance map is a second multiline text field on the options flow, the same `selector.TextSelector(... multiline=True)` declaration the grid-fee rules field spells. The metric reads a hoisted constant or a zero-argument helper as the same spec, so no respelling removes the copy; the ci_budgets cap for the row is not reached.
The untyped `cop_basis` key that an earlier pass raised is typed by `LearningView` and `cop_law.CopBasis`. The coordinator footprint rise was paid by moving the stored scale's admission into `cop_law.scale_key`.

## Raise justification

Payments tried: (1) the map law (`cop_law.priced`, `map_lift`), the scale's anchor (`law_anchor`, `anchor_entry`, `law_moved`), the stored scale's admission (`scale_key`) and the payload view (`basis_view`) moved out of `ThermalModel` and the coordinator class into `cop_law`, the module owning the map: taken. (2) `parse_map`'s grid rules moved into `_grid_refusal`, taking `functions_cc_over_15` back to its cap: taken. (3) One `cop_law.carnot_ratio` for `flow_lift_factor`, the batch twin and the map: taken, then reverted, because `tests/stress.py` refused a call per solve step (1.087x, then 1.056x, against 1.05x). (4) The defrost lookup deduplicated into `_derate_factor` for both laws: kept, called only when a derate is learned, for the same reason. Measured by `python3 tests/structure.py` at the head against the merge base: class_excess_loc 17074 -> 17113, max_class_loc 7637 -> 7642, module_excess_loc 21809 -> 21865, duplication_copies 3 -> 5. What remains is the map's dispatch in `ThermalModel` (the `cop_map` branch in `_cop_law` and `_batch_cop`, `lift_factor`), the map's copy of the Carnot ratio, two options fields and their save-time refusal in `config_flow`, and the anchor's call sites in the coordinator. `tests/ci_budgets.json` `script_runs_per_push` 60 -> 62 and `script_runs_full_case_pr` 72 -> 74: the features.py freeze puts the span in `tests/features_model.py`, and its two measured runs have no payment. Raised under owner mandate 6893738184 (scope all); each budget commit's message carries its reason.
Architecture score: dS -2.0104 WORSENS

## Red checks

- budget-raise-gate: red because this diff raises `tests/structure_budgets.json` and `tests/ci_budgets.json`, and no approving review sits at the head yet. It turns green on an approving review at this head that cites mandate 6893738184, under this body's Raise justification. No cheaper detector exists: the gate is the approval itself, and its offline half, `python3 tools/policy/budget_raise_gate.py --check-body`, passes this body.
- mutation: predicted from the 64 sites this diff adds with no mutation-ledger pin (`tools/pr/ci_predict.py`'s ADDED UNPINNED arm). `mutation-autofix` pins them after the push; the lane mutates `custom_components/` only, and each site is listed under `## Unpinned sites`. The cheaper detector exists and ran: `ci_predict.py` at prepr step 6d, before the push, at no standing cost beyond that step. The 24 mutants under Mutation proof are killed by the checks this diff adds.

## Forward-carry

- Part 2, the observed-COP sensor (`CONF_COP_ENTITY`, `flow_meter.read_cop`, the span accumulator on `flow_lift.FlowCurveBias`, notes n6 and n10 to n14), is the approved design's second pull request in this group, by its "Owning seams, and the cut: two pull requests". It lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-COP-SOURCE
- The scale anchor's store key and rule now live in `cop_law` (`ANCHOR_KEY`, `law_moved`, `scale_key`). Part 2 keys any new per-law state to them, not to a second anchor. The nameplate law's hot path admits no new call per solve step (`tests/stress.py`'s 1.05x production-call allowance), which binds part 2's per-cycle reads too. It lands in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-COP-SOURCE
- R11-OUTSIDE-HYBRID-SOURCE prices heat-pump heat through `ThermalModel.marginal_cop`, `compute_cop` and `compute_cop_dhw`, whose signatures are unchanged here. A map now changes what they return, and `lift_factor` is the dispatcher a lift normalisation reads. It lands in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-HYBRID-SOURCE
- n5, editing `heat_pump_cop_nominal` re-anchors nothing, is pre-existing behaviour that the design routed away from this group, and it is not measured here. Carry: dismissed: pre-existing nominal edit behaviour outside this group's measured scope, as the approved design note routes it

## Brief carries

The group's brief holds the first two Forward-carry items, folded onto handoff/audit-r11-roster at 5f9eea06:
- Carry 0 (item 322e8486, part 2's observed-COP sensor): answered by the cut. Part 2 is the approved design's second pull request in this group; this part-1 diff adds no `CONF_COP_ENTITY`, `flow_meter.read_cop` or span accumulator.
- Carry 1 (item 4a5fd905, the anchor key and the hot-path allowance): answered. This diff lands `cop_law.ANCHOR_KEY`, `law_moved` and `scale_key`, and keeps the nameplate law's Carnot ratio inline because `tests/stress.py` refused a shared call at its 1.05x production-call allowance (Departures, n1). Part 2 carries the binding.

## Friction

none

## Unpinned sites

Each site is a line this diff adds under `custom_components/`, which `mutation-autofix` mutates and pins. The ones the Mutation proof names are killed there by `tests/features_model.py` or `tests/config_flow_steps.py`.

- custom_components/heatpump_optimizer/config_flow.py:1006 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:458 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:34 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:35 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:40 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:95 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:104 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:106 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:117 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:118 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:122 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:125 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:127 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:132 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:132 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:134 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:134 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:139 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:139 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:141 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:150 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:168 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:169 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:170 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:170 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:172 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:172 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:184 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:186 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:187 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:188 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:194 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:195 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:197 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:202 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:214 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:216 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:221 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:230 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:244 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:246 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:247 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:249 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:249 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:251 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:251 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:258 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:265 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/cop_law.py:268 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3336 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3337 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3368 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3374 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3403 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3403 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3405 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3407 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3414 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3416 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:3517 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4505 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4506 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4507 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:4515 GUARD_OFF: pinned by mutation-autofix
