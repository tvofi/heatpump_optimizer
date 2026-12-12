One pull request that lands four reviewed pull requests together: #4175 (head 1e28fad3), #4179 (head 8e57e053), #4173 (head 038a7b86) and #4155 (head 500b1db6). Each re-records rows of `tests/structure_budgets.json` against its own base, so the train would take them one serial entry at a time and each later one would need its budget rows re-measured after the one before it landed. This branch merges the four heads unchanged and re-records the budget rows once, measured at the combined tree. Merging it lands all four heads' commits, and GitHub marks the four pull requests merged.

Closes #4002

Refs #3769

The outside request behind #4175 is #4002, by Markus8510; #4175's body carries the thanks.

## Re-cut

This body replaces the previous one after three blocked review rounds (`dev/governance/roles/fixer.md`, "Past three rounds, re-cut rather than repair"). It is a body-only re-cut: the head is unchanged, and no code, test, budget, closure or claim file moved. Every figure below was re-taken at the head named under `## Head` on 2026-12-12; round history is deleted. The one disclosed self-correction is kept under `## Red checks` (`tests / fast (3.14)`).

What this branch adds on top of the four heads (`git diff dc0facbae7...HEAD`):

- Merge resolutions, each side kept as written:
  - `tests/features_inputs.py`: #4175's COP-source section and #4173's charge-heat section, appended at the same point, both kept, #4175's first, #4173's duplicate `import asyncio` dropped.
  - `custom_components/heatpump_optimizer/coordinator.py`: one import line, the union of `learns_cop` (#4175) and `has_lever` (#4155).
  - `docs/configuration.md`: the main-fuse row takes #4179's wording and the live-peak-guard row #4155's; each pull request changed only its own row.
  - `tests/golden/claimed_drift.txt`: #4175's and #4155's rewrites of the `config_flow` claim, joined into one line.
- 686660aec1: deletes the survivor-triage row `optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json`, whose site #4179 replaced with `np.pad`.
- f7907a3259: the budget re-record at the combined tree; its reason is in the commit message.
- c306a4f16b: moves the COP-reading choice from the coordinator's `_fold_cop_evidence` to `flow_meter.cop_sample_for` (`## Raise justification`, payment (9)).
- 82c25cecb6: the fi, nb and da card dictionaries in `www/heatpump-optimizer-card.js` gain the five COP-source keys the branch's en, sv and de carry for #4175 (`## Red checks`).

D12 (owner order 2026-12-04): the axes this branch reaches are #4175's COP sensor and heat meter, each present or absent, marked estimate or not, COP learning on or off; #4175's spans and the payment's check in `tests/features_model.py` drive each row (a sensor with a COP and no heat is a measured sample; a sensor with heat and no COP refuses; a heat meter with heat is a measured sample; a heat meter with a COP and no heat refuses; neither slot is the inference, as before). The other three heads carry their own matrices in #4179, #4173 and #4155.

## Head

`5a2ef0c7425e58ae05d87b8e591127ca22b391b1` (`git rev-parse HEAD`), merge base `dc0facbae733e874449a7733d8f349964c8c68a0` (`git merge-base origin/main HEAD`), which is origin/main's tip read 2026-12-12 (`git rev-parse origin/main`): main is an ancestor of the head, so `git merge-tree --write-tree origin/main HEAD` has nothing to merge.

## Mutation proof

The four heads carry their own proofs in #4175, #4179, #4173 and #4155. This branch's own changed production lines are the 37 line reverts the round's probe draws: `python3 vacuous_probe.py --repo . --head HEAD --base dc0facbae7 --spec-out spec.json` (proto/vacuous-probe) at `5a2ef0c742`. Each was run at `5a2ef0c742` as a `python3 tools/audit/seat/mutant_run.py --spec <rows> --cmd <command>` entry, three commands by file; each run printed `SURVIVED NULL` first (the unmutated tree green under its command, the control) and then the lines below.

`--cmd "env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py"` (config_flow.py): `SURVIVED NULL`, then `KILLED` for each of 3:
- config_flow.py:1937 LINE_REVERT: killed by `tests/config_flow_steps.py`
- config_flow.py:1938 LINE_REVERT: killed by `tests/config_flow_steps.py`
- config_flow.py:3530 LINE_REVERT: killed by `tests/config_flow_steps.py`

`--cmd "env PYTHONPATH=tests/hastub python3 tests/features_plan.py"` (optimizer.py) (two runs: `optimizer.py:2607` alone, then the three lines main's merge moved): `SURVIVED NULL`, then `KILLED` for each of 4:
- optimizer.py:2607 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:4174 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:4183 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:5346 LINE_REVERT: killed by `tests/features_plan.py`

`--cmd "sh -c 'PYTHONPATH=tests/hastub python3 tests/features_inputs.py && PYTHONPATH=tests/hastub python3 tests/features_actuation.py && PYTHONPATH=tests/hastub python3 tests/features_model.py'"` (the other production files): `SURVIVED NULL`, then `KILLED` for each of 30:
- coordinator.py:1142 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:1230 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:3347 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:3939 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5310 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5345 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5347 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5364 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5365 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5372 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5398 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5400 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:6439 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:6678 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:7760 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:7761 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:7762 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:7794 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:9196 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:498 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:499 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:520 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:697 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:737 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- flow_meter.py:338 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- flow_meter.py:352 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- flow_meter.py:359 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- heat_energy.py:479 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- thermal_model.py:1393 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- thermal_model.py:1394 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`


## Null control

The unmodified tree is origin/main `dc0facbae7`, which the head contains. Each mutant run above prints `SURVIVED NULL`: the unmutated head is green under each killing command, so each `KILLED` is the mutated line, not a red tree. `python3 tests/structure.py` at `dc0facbae7` against the head's rows: see `## Raise justification`, where each moved row is measured on both trees.

## Figures

At `5a2ef0c7425e58ae05d87b8e591127ca22b391b1`:
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `class_excess_loc 16847 <= 16847`, `max_class_loc 7570 <= 7570`, `module_excess_loc 21612 <= 21612`.
- `python3 -I tools/audit/archscore/score.py --diff dc0facbae733e874449a7733d8f349964c8c68a0 HEAD`: `Architecture score: dS +0.0000 NULL`.
- `python3 vacuous_probe.py --repo . --head HEAD --base dc0facbae7 --body BODY.md`: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (37 line revert(s), 0 hand-owed)`
- `node tools/policy/policy_lint.mjs --pr-body BODY.md --head 5a2ef0c7425e58ae05d87b8e591127ca22b391b1 --base dc0facbae733e874449a7733d8f349964c8c68a0`: rc=0, `PR-BODY: 0 error(s)`.
- `python3 tools/audit/carry_audit.py check --body BODY.md`: rc=0, `CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` (scoped, by the round's ruling): `PRE-PR: 5a2ef0c7425e58ae05d87b8e591127ca22b391b1 0000000000000000 rc=0`, with `CI PREDICT: no closures, fast, governance or instrument red predicted against dc0facbae733` and `merged structure` `STRUCTURE RATCHET PASSED`.

## Raise justification

Rows of `tests/structure_budgets.json` that differ between `git show dc0facbae7:tests/structure_budgets.json` and the head's file (a key-by-key comparison of the two JSON objects), each at measured == budget by `python3 tests/structure.py` at the head:

- `class_excess_loc` 16946 -> 16847 (down 99)
- `max_class_loc` 7568 -> 7570 (up 2)
- `module_excess_loc` 21577 -> 21612 (up 35)

The two raised rows are #4175's COP-source feature surface, net of the decreases the other three record: #4179 lowers `class_excess_loc` and `module_excess_loc`; #4173 splits the standby-cooling learner out as `dhw_learning.StandbyCooling`, lowering `class_excess_loc`; #4155 lowers all three. #4179, #4173 and #4155 raise no row against their own bases.

Payments tried: (1)-(6) and (9) taken, (7), (8), (10) and (11) not taken, each described below.

- (1)-(8): the eight payments under `## Raise justification` in #4175's body, (1)-(6) taken and (7)-(8) not taken, with the reason given there for each.
- (9), taken in `c306a4f16b`: `_fold_cop_evidence` probed the install itself (`install = probe_install(...)`) to choose the COP sensor's reading over the heat reading and to name which refusal a missing one earns. The choice moves to `flow_meter.cop_sample_for`, beside `cop_evidence`, which folds by the same precedence, so the reading judged and the reading folded have one owner; the coordinator keeps the refusal codes and the fold. `flow_meter.py` is under the module cap, and the coordinator loses one line from each of the three rows.
- (10), not taken: binding the hubs first (`ctx = _ctx_of(self)`, then `install = probe_install(ctx._config)`) reads as two delegations, which `tools/audit/archscore/metrics/footprint.py` does not count. It moves no decision out of the coordinator and changes only the spelling, so it pays the score without improving the code.
- (11), not taken: re-wrapping coordinator lines would pay a line count without improving the code.

The remaining `max_class_loc` +2 and `module_excess_loc` +35 are #4175's feature lines in the coordinator class after (1)-(9); no further move was found that the score does not read as worse and that leaves the code sounder.

Raised under mandate 6893738184 (scope all).

Architecture score: dS +0.0000 NULL, from `python3 -I tools/audit/archscore/score.py --diff dc0facbae733e874449a7733d8f349964c8c68a0 HEAD` at `5a2ef0c7425e58ae05d87b8e591127ca22b391b1`.

## Architecture score

n/a: no metric rises; `python3 -I tools/audit/archscore/score.py --diff dc0facbae733e874449a7733d8f349964c8c68a0 HEAD` at `5a2ef0c742` prints `Architecture score: dS +0.0000 NULL`.

## Red checks

Read at `5a2ef0c7425e58ae05d87b8e591127ca22b391b1` (`gh api repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs`, 2026-12-12 ~12:47Z, while the `tests / fast`, `tests / closures`, `tests / replay`, `tests / coverage`, `tests / arch-instrument` and `governance / instrument-self-tests` runs were still in progress, so no conclusion is named for them), in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, with the branch's red history over the 177 commits `git rev-list dc0facbae7..HEAD` (the record `node tools/policy/policy_lint.mjs --pr-body BODY.md --head <sha>` prints). A red on a commit of one of the four heads (`git merge-base --is-ancestor <commit> <head>` for 1e28fad3, 8e57e053, 038a7b86, 500b1db6) is answered in that head's own body; the branch's own reds are answered here.

- `budget-raise-gate / budget-raise-gate`: red at the head (check run 150628948182) and at every head of this branch: the expected red. The head raises the two rows under `## Raise justification`, and the gate stays red until an approving review is posted at the head under mandate 6893738184. Not a defect; no cheaper detector exists, since the gate's offline half already runs in `prepr.sh`.
- `tests / fast (3.14)`: shard 4/4 red at `44af6f9a4e`, `b75b061dd7`, `07adc98656` and `eb54a11b4f` (check run 150611122696), each `FAILED node tests/card.mjs`: key-for-key (`fi: missing health.input_heat_pump_cop_entity; fi: missing health.cop_reason_sensor; ...`, the same for nb and da), its planted-key control, and UX-HEALTH A and E for fi, nb and da. Cause: the branch carries #4175's COP-source card keys in en, sv and de, and main's fi, nb and da card dictionaries reached it by main merges without them, with no textual conflict. Repaired by `82c25cecb6`, which the head merges. Disclosed self-correction: the branch's main merges were pushed without running `node tests/card.mjs` on the merged tree. Cheaper detector: `node tests/card.mjs` already exists and runs in prepr's scoped code lane; none to build. Earlier branch-own fast reds, each cleared at a later head: `f7907a3259` (shard 1/4, `tests/entities.py`'s features-freeze seam rule on #4175's span, repaired by `efb70431b6`, which moved it to `tests/features_model.py`); `47cdb0bbe2` (shard 2/4, `tests/entities.py` `2 of 2933 ENTITY CHECKS FAILED`, the main merge over `f7907a3259` before `efb70431b6`; no shard 2/4 failure at `89c63c1f74`); `47cdb0bbe2`, `89c63c1f74` and `81e0a44c99` (shard 4/4, `tests/guard_pins.py` ended `KeyError: 'Buffer tank: 35 L'`, cleared at `22cf2576f5`, where no fast shard is red); `c101e2d4d4`, `abebc0dd5c` and `44af6f9a4e` (shard 2/4, `tests/entities.py` `1 of 2947` and `9 of 3073 ENTITY CHECKS FAILED`, cleared by `67a42787fb`'s gap-row routing fields and `fa2217c467`'s da, fi and nb translation keys). Each cheaper detector is the named script, which exists; none to build.
- `tests / mutation`: branch-own red at `c101e2d4d4` and `abebc0dd5c` (check run 149482623716): `MUTATION TABLE REFUSED`, three of this branch's `dhw_learning.py` gap rows carrying no `owner` or `due` after #4130's routing rule reached the branch by a main merge. Repaired by `67a42787fb`. Cheaper detector: `python3 tests/mutation_table.py --routing`, which exists and runs in seconds; none to build. At the head, check run 150628948191 concluded `success`.
- `tests / closures`: branch-own red at `c101e2d4d4`, `abebc0dd5c`, `44af6f9a4e` and `b75b061dd7` (check run 149918864887): `UNDER-SCOPED: tests/features_model.py really reads 3 file(s) the committed closure does not list` (at `44af6f9a4e`, `tests/features_cycle.py`, 1 file), after main merges. Repaired by `closures-autofix`'s `ci: re-record closures` commits, the last `07adc98656`. Cheaper detector: prepr's closures step, skipped by the owner's ruling (`## Friction`); `closures-autofix` is the countermeasure that exists.
- `arch-score / arch-score`: branch-own red at `f7907a3259` (check run 148634558327) and `47cdb0bbe2`: `FAIL: dS -0.0006 WORSENS; unexplained: coord_footprint 2478->2479`, because the body then named no `## Architecture score` section. Payment (9) in `c306a4f16b` removed the rise; at the head the score reads `dS +0.0000 NULL` (`## Figures`) and the check run 150628948249 is `success`. Cheaper detector: `prepr.sh` runs the same score; none to build.
- `gate`: red at the head (check run 150633743665), the roll-up of the reds above, clearing with them.

`tests / nightly-status`, `tests / replay`, `governance / instrument-self-tests`, `tests / closures-autofix` and `tests / mutation-autofix` are on the history and outside the owed set.

## Forward-carry

none

## Friction

- fixer-brief: contradiction: the standing terms ask for `python3 tests/mutation_table.py --pin-killed --base origin/main` and the `tests/features_plan.py` 40-word sentence check, with their output committed, and the per-PR task forbids any code or test change in this body-only re-cut; neither was run. Carry: dismissed: the per-PR task's scope governs, and `mutation-autofix` pins killed sites on the pull request
- fixer-brief: contradiction: the fire's setup line pins the commit identity `hpo-fixer`, and the per-PR brief's standing terms name `tvofi`; this re-cut makes no code commit, and the body ref was written under the setup line's identity. Carry: dismissed: no code commit carries either identity
- prepr.sh: cost: run scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) by the round's ruling, so the closures step did not run here and `closures-autofix` covers the pull request. Carry: dismissed: the owner's ruling, triage s6-batch194 P616

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
