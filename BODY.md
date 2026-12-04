R11-OUTSIDE-COP-SOURCE part 1 of 2: a user performance map prices COP. Outside request #4002 by Markus8510. Part of #4002; part 2, the observed-COP sensor, is the approved design's second pull request.

The design is `design/r11-outside-cop-source` at 37fdcb7a13, and `design-verdict/r11-outside-cop-source` f6691adce3 approved it with `Design review: approve`. Under a map, the COP law (`ThermalModel._cop_law`) and its batch twin (`_batch_cop`) dispatch to `cop_law.priced`. That prices the map's bilinear COP times the learned `cop_scale`; the learned defrost derate multiplies it only when the map declares no defrost; and the 1.0 floor holds. A store's water (a throttled tank, the hot-water tank) is floored at the 35 °C reference first; a direct plant's curve reads the map's own lower rows. Above the top row, the top row is multiplied by `cop_law.carnot_ratio` of the supply to that row. The learned scale restarts (`cop_law.scale_key`) when the stored `cop_law_anchor` differs from the law in force; the anchor is the map's fingerprint, written only under a map. The map is entered as text on the thermal_model options page and refused at save with one error key per rule. Off by default; with it off, every value-bearing golden fixture is byte-identical.

Departures from the design note, each measured or forced:
- `MeasuredCop.drop_held` is not added. `held` is not in `MeasuredCop.as_dict` (`custom_components/heatpump_optimizer/accuracy.py`), so it is empty at every load and a drop there would be dead code; n7's order pin is moot.
- `cop_basis` is published only under a map (`"map"`, through `cop_law.basis_view`), absent on the nameplate, and not `"nameplate"|"map"`. `tests/env_drift.py --all` refuses a structural change to a value-bearing fixture, claimed or not, and a key added to every nameplate payload moved five `coord_*` fixtures.
- n9: the Carnot ratio above the top row is taken at the rating outdoor (`cop_reference_temp`, 7 °C) for every outdoor. Any ratio that varies with outdoor falls as the weather warms and inverts a flat top row; the check "a flat top row stays non-decreasing in outdoor for a 65-75 °C tank" pins it.
- n1's Carnot extraction is taken: `cop_law.carnot_ratio` is the one lift ratio of `ThermalModel.flow_lift_factor` (`maximum=max`), the batch twin and the map's above-range rule, with the #776 cap and the #928 floor of its outdoor inside it. An earlier pass reverted it because `tests/stress.py` refused a call per solve step (1.087x, then 1.056x, against 1.05x). Here the cap is a comparison chain in place of `min(max())`, so the kernel's call and entry replace two builtin calls and the nameplate path executes the same count (## Figures, the production-call line). The defrost lookup (`_derate_factor`) is still called only when a derate is learned.
- Files outside the roster list: `sensor.py` (the COP attribute the design names); `payload.py` (`LearningView` declares `cop_basis`); `docs/architecture.md` (the module map, claims.py C33); `translations/de.json` and `sv.json` (claims.py C112); `dev/audit/harnesses/features_freeze.py` (`cop_law` joins the model seam's module list; no placed span imports it, so none moves); `dev/audit/rounds/round4/D6/claims.py` and its register; the new `tests/features_model.py`, the model seam's script of the features.py freeze, registered in `tests/run.sh` and `tests/case_select.py`; `tests/config_flow_steps.py`; and `tests/entities.py` (the payload census lists `cop_law.basis_view`). `tests/features.py` gets one in-place edit with no growth: its reachability probe lists `cop_map` beside the validated fields a numeric sentinel cannot reach.

## Head

`359f82d96bb51ef3faa80c2a5c01dc9ded73de5f` is this PR's head, measured on the merge base ea62d58ade (origin/main was 72ffe93da1 at 2026-12-04T16:28Z; `git merge-tree --write-tree origin/main HEAD` is clean). Over `40ba1497c8` it adds one commit, no production line: `tests/structure_budgets.json` records `module_excess_loc` 21795 -> 21793, this branch's own LOC reduction (`python3 tests/structure.py --record`; no other key moves, `recorded_at` follows the merge base). `python3 tests/structure.py` exits 0 at the head; at `40ba1497c8` it exits 2 with `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`, and the merged tree (`git merge-tree --write-tree origin/main HEAD` before the commit, archived and measured) read the same single row, so the record holds on main. The body adds the contribution-licence section. The reviewed code and every other figure are those of `57207e9994`, whose production code `40ba1497c8` carries unchanged.

`57207e9994208f7a1ef279e0cf7142af1296a8c9` is this PR's code head, measured on the merge base 23aeef5350 (origin/main was 2747609a02 when prepr ran; `git merge-tree --write-tree origin/main HEAD` is clean), 2026-12-04T01:39Z. It answers the orchestrator's refusal of the six budget raises at `e8a768e2b0` (dS -2.0104, payments open) and re-proves the fix review's seven mutants. Over `e8a768e2b0`: c665004410 takes the payments; 5d19b3ae2b adds seven checks; 97e548752b deletes eight stale mutation pins; 535db38138 splits six comment sentences; 8397b20bb0 removes the kernel's unreachable guard, pins twelve sites and adds three checks; 8100289cd7 pins eight more and triages five; then the merge of `80b3244bfb`, the merge-main bot's move of the pull request's head (main 23aeef5350), 9dbc9fa06e, the structure budgets re-recorded on the merged tree; and `57207e9994`, one more check in `tests/features_model.py`, no production line. The 33-script run is of 97e548752b, before that merge, and says so; the other figures were re-taken at 9dbc9fa06e, whose production code is `57207e9994`'s, and the model-seam checks, the pin predictor and prepr at `57207e9994`.

## Mutation proof


Each mutant was applied alone to a worktree at the head and the script named was run (`tests/features_model.py` unless stated). The driver is out of tree; each line names its edit. All 24 were KILLED at `0e43d481fd`; the first failing check is shown. The lines `9dbc9fa06e` rewrote are re-proven in the two lists below.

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
- the options page's save without `cop_law.map_errors` (`tests/config_flow_steps.py`): FAIL a malformed performance map is refused on its field and not stored; the corrected one saves
- `cop_law.map_errors` returns `{}`: FAIL the options flow refuses each malformed map with its own key

Earlier passes left five survivors: the index pick, the resistive floor, the ratio floor, the options-page wiring, and the nameplate derate guard. Each gained the check named above.

The fix review (`verdict/4013` b0462621e4, mutation-vacuous) named seven survivors at `98d90ba99b`. Each is applied alone at `9dbc9fa06e`, where the codec move put three of them in `cop_law` (driver `mutants.py`, out of tree: one textual edit, `tests/features_model.py` run, the file restored; it ends `production restored: True`). 7 KILLED:

- `coordinator._watch_lift` `lift_factor(` -> `flow_lift_factor(`: FAIL a map install's COP watch divides by the map's ratio, into the maplift baseline (reads `(0.7213862122028966, 'maplift')`)
- `cop_law.lift_curve` returns `"lift"` (the watch's tag): FAIL the same check (reads `(0.75, 'lift')`)
- `"maplift": "maplift"` dropped from `cop_law._BASELINE_CURVES` (the store load's tags): FAIL a map's COP baseline survives a store round-trip under its own tag (reads `{(4, 'lift'): [2.9, 7]}`)
- store load `or cop_law.law_moved(...)` dropped from `save`: FAIL a moved COP law writes the store once at load, under the map's anchor (writes 0, anchor None)
- learning view `**cop_law.basis_view(...)` dropped: FAIL the learning view publishes cop_basis map under a map, nothing on the nameplate
- `sensor.ModelStatusSensor` `basis` entry dropped: FAIL the model-status sensor's cop attribute carries basis map only under a map
- `cop_law.parse_map` `#` comment-line skip dropped: FAIL the guide's example map, its # comment line included, parses as a 4 x 3 map (reads `cop_map_invalid`)

The lines the payments added, each mutated alone by the same driver at `9dbc9fa06e`. 13 KILLED, by `tests/features_model.py` unless stated:

- kernel band floor off (`low if t_out_c < low else` removed): FAIL the nameplate lift is the Carnot ratio, capped at the rating outdoor and floored at the pinned band's edge
- kernel rating cap off: FAIL the same check (20 °C reads 0.4563871954753019, not 0.6211936827302721)
- kernel 0.25 floor off: FAIL the lift ratio above the top row is floored at 0.25
- kernel 1 K minimum lift off: FAIL the kernel keeps a 1 K minimum lift on the flow and on the reference
- batch twin's `np.where(T_buf > ref, ..., 1.0)` removed: FAIL on the nameplate law the batch twin equals the scalar law bitwise on every tank
- batch twin's kernel at the rating outdoor instead of the live one: FAIL the same parity check
- `flow_lift_factor`'s below-reference guard off: FAIL the same parity check
- `cop_law.baseline_key` without its `dhw` arm: FAIL a baseline key reads as its bucket and curve, writes back as itself, and an unknown one is refused
- `_BASELINE_CURVES` `"dhw": False`: FAIL the same check
- the store save keyed `str(k[0])` instead of `cop_law.baseline_key(k)`: FAIL a map's COP baseline survives a store round-trip under its own tag
- `cop_law.map_errors` returns `{}`: FAIL the options flow refuses each malformed map with its own key
- options page save without `cop_law.map_errors` (`tests/config_flow_steps.py`): FAIL a malformed performance map is refused on its field and not stored; the corrected one saves
- `_multiline_text` with `multiline=False` (`tests/config_flow_steps.py`): FAIL the performance map and the grid-fee rules are multiline text fields

Five of the thirteen first SURVIVED both scripts (the batch skip, the batch outdoor, the scalar guard, the minimum lift, the multiline flag); 5d19b3ae2b added the checks that kill them. Null controls: the same watch on a nameplate install reads `(flow_lift_factor(-7, 55), "lift")`; a reload of the same map's store writes nothing; the nameplate learning view and sensor carry no basis key.

prepr's own diff mutants (`MUTANT_CMD` on `tests/features_model.py` alone, at 9dbc9fa06e) left 12 SURVIVED. Each is answered: `cop_law.py` `includes_defrost: bool = False` and the fingerprint cut at 13 hex are KILLED at `57207e9994` by the new check "a map carries defrost unless told otherwise, a 12-hex fingerprint, and a refusal that reads as its key"; the five `config_flow.py` ones (the save line reverted and deleted, `_multiline_text` returning nothing and `multiline=False`, `_OPTION_FIELDS` deleted) are KILLED by `tests/config_flow_steps.py`, which that command did not run, each applied by hand at `57207e9994` (rc 1); the other five are equivalent and listed under ## Unpinned sites.

## Null control


- Map off is byte-identical. `tests/env_drift.py --all` against 6aee1e5b92 in one environment: `config_flow` is the one fixture that moved (five leaves added; float-free, so claimed and re-recorded). The other 55 are byte-identical, `cop_scale_learned` and `direct_flow_carnot` among them, and still match their committed files.
- `dev/audit/harnesses/r11_cop_map.py` prints the same `off_digest` at the base and at the head. Perturbing the nameplate lift (`flow_lift_factor`'s ratio x 0.999) moves the digest, so an equal digest is not vacuous. With the batch twin's map branch off, `parity` reads 63 instead of 0.
- Null control (2): a map sampled from the nameplate law at its own nodes equals that law to 1e-12 at every node and differs between them.
- Null control (4): rows 25 and 35 °C, the 25 row 20 % higher. The throttled tank at 25 °C prices 2.0 (the 35 row); the curve at 25 °C prices 2.4 (the 25 row).
- Null control (6): with the derate at 0.8 in -5..5 °C, `cop(0)` reads 3.2667 with defrost declared and 2.6133 (x 0.8) without; `cop(12)` reads 4.6 both ways.
- `tests/features_model.py` at the base fails on its import: the base has no `cop_law`.
- The payments leave the nameplate law's floats where they were: the harness's `off_digest` is `f3c188561412` at the merge base and at `9dbc9fa06e`, and the golden drift run reads no unclaimed drift (## Figures).

## Figures

- The model-seam checks, at the head: `PYTHONPATH=tests/hastub python3 tests/features_model.py` (ALL 41 PASSED); at the merge base the same script fails with an ImportError on `cop_law`.
- The options-flow page, at the head: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` (ALL 765 checks PASSED).
- The harness at the merge base and at the head: `python3 -I dev/audit/harnesses/r11_cop_map.py <root>`, sha1 de5a397e5d5c3620b0b2ebd31ad72b82511ca871. Base: `RESULT off_digest=f3c188561412 parity=na map_cells=0`. Head: `RESULT off_digest=f3c188561412 parity=0 map_cells=135`, `lower_floor tank25=2.0 curve25=2.4`, `derate_map` 3.2666666666666666 (with defrost) against 2.6133333333333333 (without).
- Golden drift against the merge base: `GOLDEN_MODE=drift GOLDEN_REF=23aeef53504b01d034a32ba603f1fbe04c7c5f6b PYTHONPATH=tests/hastub python3 tests/golden.py`, rc 0: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 23aeef53504b01d034a32ba603f1fbe04c7c5f6b`.
- The production-call channel, under the gate lease: `GOLDEN_REF=23aeef53504b01d034a32ba603f1fbe04c7c5f6b PYTHONPATH=tests/hastub python3 tests/stress.py`, ALL 122 STRESS CHECKS PASSED; `production calls: 20 of 20 family members judged against 23aeef53504b01d034a32ba603f1fbe04c7c5f6b`, `re-planned: []`, and `ok no scenario's production calls grew past what its work counts vouch for`. The control is the earlier pass's shared kernel with `min(max())` kept, which the same channel refused at 1.056x.
- The scoped gate over this session's delta: `python3 tests/closure.py select --diff e8a768e2b0` prints `MODE: SCOPED -- 33 script(s) run, 6 scoped out`. All 33 ran at 97e548752b, on the earlier merge base 17c0fdfc79, with `GOLDEN_MODE=drift`: 32 rc 0, and `tests/doc_claims.py` 1 of 449 FAILED on the comment ratchet (`long units 2280 -> 2284`), repaired in 535db38138 (ALL 449 checks PASSED there and at the head). Among them: features ALL 6461, entities ALL 2856, optimality ALL 85, finite_boundary ALL 127, backtest ALL 25, card.mjs ALL CARD CHECKS. At `9dbc9fa06e`, whose delta over 97e548752b is the removed unreachable guard, comment text and main's own 23aeef5350, seven were re-run against the new merge base: golden, doc_claims, features_model, config_flow_steps, guard_pins, stress and structure, all rc 0. Against the merge base the gate prints `MODE: FULL` (`tests/case_select.py` is in the PR's diff), left to CI by the fixer contract step 5.
- The structure ratchet: `python3 tests/structure.py` (STRUCTURE RATCHET PASSED). Against the merge base, `git diff 23aeef5350...9dbc9fa06e -- tests/structure_budgets.json` lowers three rows and raises none: class_excess_loc 17045 -> 17028, max_class_loc 7630 -> 7627, module_excess_loc 21797 -> 21795; duplication_copies stays 3.
- The architecture score: `python3 tools/audit/archscore/score.py --diff 23aeef53504b01d034a32ba603f1fbe04c7c5f6b` at the head, against the same command at `e8a768e2b0` (dS -2.0104 WORSENS, duplication_copies 11 -> 13, literal_clone_copies 114 -> 116).
- The comment ratchet: `python3 tests/comment_ratchet.py --base 23aeef5350`: long units 2280 -> 2278, OK.
- The CI predictor: `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted`, and no unpinned-site line. At 535db38138 it listed 25 unpinned sites, and before 97e548752b 8 STALE PIN reds: the controls.
- The pin drive: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py,tests/config_flow_steps.py`, twice: `12 pinned, 16 left unpinned`, then after the three new checks and the guard's removal `8 pinned, 6 left unpinned`. The six are five anchors, each under `tests/mutation_ledger/survivor_triage/` with verdict `equivalent`.
- The hand mutants: `python3 mutants.py <worktree> tests/features_model.py,tests/config_flow_steps.py` (out of tree): 20 KILLED, 0 SURVIVED, `production restored: True`.
- The claims register and the freeze were not re-run in this pass: no file they read moved since `e8a768e2b0` except through `tests/entities.py` and `tests/harness_headers.py`, both in the 33.
- The live mandate: `gh api repos/tvofi/heatpump_optimizer/issues/comments/6893738184` (tvofi, scope all, 2026-11-15T11:38Z until 2026-12-15T12:00Z).

## Architecture score

Architecture score: dS +0.0023 IMPROVES. One metric moves: coord_footprint 2475 -> 2471, from the baseline-key codec leaving the coordinator. duplication_copies reads 11 -> 11 and literal_clone_copies 114 -> 114, the two rows that rose at `e8a768e2b0`. The mechanisms, each removable as the null control: `cop_law.carnot_ratio` called from `flow_lift_factor` and `_batch_cop` (inline it again and structure.py's clone class `carnot_ratio == _batch_cop == flow_lift_factor` returns); `config_flow._multiline_text` (spell the selector at both fields and the literal clone returns).

## Raise justification

Two caps are raised against the merge base, both in `tests/ci_budgets.json`: `script_runs_per_push` 64 -> 66 and `script_runs_full_case_pr` 76 -> 78. No row of `tests/structure_budgets.json` is raised any more.
Payments tried: (1) one Carnot kernel for `flow_lift_factor`, the batch twin and the map (`cop_law.carnot_ratio`): taken; it withdrew the duplication_copies raise 3 -> 5 and took ThermalModel 24 lines under its `e8a768e2b0` span. (2) the COP-health baseline's key codec moved out of the coordinator class into `cop_law` (`baseline_bucket`, `baseline_key`, `lift_curve`): taken; max_class_loc 7635 -> 7627, under main's 7630. (3) `config_flow._multiline_text` for the two multiline text fields: taken. (4) `cop_law.map_errors` in place of `config_flow._cop_map_errors` around `map_problem`: taken. (5) `_batch_cop`'s spent extraction note deleted: taken. Together they withdrew the class_excess_loc, max_class_loc and module_excess_loc raises. (6) Moving the whole nameplate law out of `ThermalModel` into `cop_law`: not taken; no raise is left for it to pay, it re-keys the mutation ledger's `ThermalModel._cop_law`, `_batch_cop` and `flow_lift_factor` pins, and R11-SEAM-learners follows this group on the same class. (7) For the two `script_runs` rows: no payment exists. `tests/features_model.py` is the model seam's script of the `tests/features.py` freeze (`dev/audit/harnesses/features_freeze.py --seam tests/features_model.py` reads `model`), the freeze refuses the span in `features.py`, no model-seam script existed to take it, and each measured script is counted once by the closures instrument and once by the coverage fast stage. The plan, surface and actuation seam scripts each recorded the same +2. Raised under owner mandate 6893738184 (scope all); the budget commit's message carries its reason.
Architecture score: dS +0.0023 IMPROVES

## Red checks

Read at `40ba1497c8` (run 47334506147, attempt 3; review run 47351817401), the previous head; no check has run at this head yet. `merge_train.py owed-reds` names `tests / fast (3.14)`, `pr-contract / pr-contract`, `budget-raise-gate / budget-raise-gate` and `gate`; the nightly reds are not in it.

- `tests / fast (3.14, 4/4)` (job 145110809230; owed): `tests/structure.py` exited 2 with `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`, `module_excess_loc 21795 -> 21793 (-2, BETTER)`. Introduced by this branch: its diff lowers module LOC, and its own budget edit recorded `class_excess_loc` and `max_class_loc` but not this row. Repaired at this head by the record (## Head). Cheaper detector: `python3 tests/structure.py`, under a second, which `fixer.md` step 5 runs before every push; it was not run after the last merge of main.
- `pr-contract / pr-contract` (job 145110812035; owed): the only error is [pr-body] no `## Contribution licence` section, a rule #4071 added to `tools/policy/policy_lint.mjs` (merged 2026-12-04T10:22Z), after this body was written. Repaired: the body carries the section. Cheaper detector: `policy_lint.mjs --pr-body`, which `body_push.sh` runs; the rule postdated the last body push, so none earlier existed.
- `budget-raise-gate / budget-raise-gate` (job 145110806785; owed): `REFUSED: tvofi's approval is on 60b3ea44a93c, not this head`. The raise is unchanged and `## Raise justification` still reads `Architecture score: dS +0.0023 IMPROVES`; it clears on an approving review at this head under mandate 6893738184. Cheaper detector: none; the gate's offline half (`budget_raise_gate.py --check-body`) passes, and the review is per head.
- `gate` (jobs 145110809562, 145109437977; owed): a mirror of `tests / fast (3.14, 4/4)` and `pr-contract / pr-contract`, with no cause of its own.
- `governance / instrument-self-tests` (job 145110805908; not owed): prepr.sh's self-test `576 passed, 4 failed` (the handoff-body/zz-lint fixture). Not introduced by this branch: the diff reaches no instrument, and the job is green on main at 9425e7af and fa702d95.
- `tests / nightly-ha (stable)` (job 145110809541; not owed): Home Assistant's stable release against the contracts; the cause is outside this repository and this diff touches no contract.
- `tests / nightly-status` (job 145110805522; not owed): it grades main's last nightly, not this head.

At earlier heads of this branch, each repaired before `40ba1497c8`:

- `tests / mutation` (job 144439596382; owed): `MUTATION TABLE REFUSED -- 1070 unpinned site(s) against 1050 at the ratchet base 17c0fdfc7927, 20 of them added by this diff`. Repaired in this branch: the diff's sites are pinned or triaged and the predictor lists none at the head (## Unpinned sites). Cheaper detector: `tools/pr/ci_predict.py`'s ledger arm, which prepr step 6d runs, about 40 s.
- `tests / mutation-autofix` (jobs 144613226715 at `e8a768e2b0`, 144265263383 at `ff96d1b6d9`): `mutation-autofix: skip-measure-failed -- THE REPAIR DID NOT HAPPEN`, with survivors among the new sites, which no bot pins. Answered by the pin drive and the triage above. Cheaper detector: the same `mutation_table.py --pin-killed` run locally with the diff's own drivers, about 3 minutes here.
- `governance / env-matrix` (job 144268325228), `governance / policy-docs` (job 144268325127), `governance / wave-script` (job 144268325265) and `tests / briefs` (job 144268325089), all at `051d0440bf`, the bot's `ci: pin killed mutants` commit: env-matrix printed `FIXTURE VACUOUS: inherited reds`, policy-docs `[budgets] (role policy): opens tools/audit/briefs/fixer.md (moved to dev/governance/roles/fixer.md), absent from the tree`, wave-script exited 1 after its probe lines, briefs exited 1 with `0 error(s), 0 warning(s)` on every listed file. The four names are `success` at `e8a768e2b0` (jobs 144439596967, 144439596325, 144439596343, 144439596311), the descendant that merged origin/main over that commit, so the reds were of the pre-merge tree against a main that had moved its policy files, not of a line this group wrote. Cheaper detector: none in this branch; the merge of main is what cleared them.

## Forward-carry


- Part 2, the observed-COP sensor (`CONF_COP_ENTITY`, `flow_meter.read_cop`, the span accumulator on `flow_lift.FlowCurveBias`, notes n6 and n10 to n14), is the approved design's second pull request in this group, by its "Owning seams, and the cut: two pull requests". It lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-COP-SOURCE
- The scale anchor's store key and rule now live in `cop_law` (`ANCHOR_KEY`, `law_moved`, `scale_key`). Part 2 keys any new per-law state to them, not to a second anchor. The nameplate law's hot path admits no net new call per solve step (`tests/stress.py`'s 1.05x production-call allowance: the shared `cop_law.carnot_ratio` holds the count level only because its outdoor cap is a comparison chain, not `min(max())`), which binds part 2's per-cycle reads too. It lands in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-COP-SOURCE
- R11-OUTSIDE-HYBRID-SOURCE prices heat-pump heat through `ThermalModel.marginal_cop`, `compute_cop` and `compute_cop_dhw`, whose signatures are unchanged here. A map now changes what they return, and `lift_factor` is the dispatcher a lift normalisation reads. It lands in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-HYBRID-SOURCE
- n5, editing `heat_pump_cop_nominal` re-anchors nothing, is pre-existing behaviour that the design routed away from this group, and it is not measured here. Carry: dismissed: pre-existing nominal edit behaviour outside this group's measured scope, as the approved design note routes it
- The COP-health baseline's store key has one codec in `cop_law` (`baseline_bucket`, `baseline_key`, `lift_curve`). Part 2's observed-COP baseline adds a curve to `cop_law._BASELINE_CURVES`, never a second tag table in the coordinator; `tests/features_model.py`'s check "a baseline key reads as its bucket and curve, writes back as itself, and an unknown one is refused" is the control. It lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-COP-SOURCE

## Brief carries

- Carry 0 (item 322e8486, part 2's observed-COP sensor): answered by the cut. Part 2 is the approved design's second pull request in this group; this part-1 diff adds no `CONF_COP_ENTITY`, `flow_meter.read_cop` or span accumulator.
- Carry 1 (item 4a5fd905, the anchor key and the hot-path allowance): answered. This diff lands `cop_law.ANCHOR_KEY`, `law_moved` and `scale_key`. The Carnot ratio is now shared at a level call count (## Figures, the production-call line); part 2 carries the binding.
- Carry 2 (issue 4002, the reporter's comment of 2026-12-02 19:35Z, a switch that turns off learning from the pump's own COP and heat sensors): part 2's. Re-measured at this head: part 1 prices the map's COP times the one learned `cop_scale` and has no such switch: `cop_law.priced` multiplies `params.cop_scale` unconditionally.

## Friction

none

## Unpinned sites

none: the diff adds no unpinned site at the head (## Figures, the CI predictor and the pin drive). `mutation-autofix` reported `skip-measure-failed` at `e8a768e2b0`, so the sites were pinned in this branch: twenty under `tests/mutation_ledger/killed_by/`, and five equivalent anchors triaged (`cop_law._grid_refusal` and `scale_key` RETURN_DEL of a trailing `return None`; `carnot_ratio`, `map_cop` and `ThermalModel._batch_cop` CMP_BOUND, each differing only at equality).

prepr's diff-mutant survivors with no killing check, each equivalent:
- custom_components/heatpump_optimizer/config_flow.py:1927 LINE_REVERT: equivalent; the reverted line spells the selector `_multiline_text()` returns, the same widget
- custom_components/heatpump_optimizer/coordinator.py:456 LINE_REVERT: equivalent; a type annotation (`key: str` for `str | None`), no runtime effect
- custom_components/heatpump_optimizer/coordinator.py:459 LINE_REVERT: equivalent; without `key is None or`, `stored.get(None)` is `None` and the same `return None` follows
- custom_components/heatpump_optimizer/coordinator.py:4668 LINE_REVERT: equivalent; the reverted line is the format string `cop_law.baseline_key` holds, the same key
- custom_components/heatpump_optimizer/cop_law.py:62 CALL_DEL: equivalent; without `super().__init__(key)`, `BaseException.__new__` has already stored the argument, so `str(err)` and `err.args` read the same (run by hand: `tests/features_model.py` rc 0 with the check on `str(CopMapError(...))` in place)

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
