One pull request that lands four reviewed pull requests together: #4175 (head 1e28fad3), #4179 (head 8e57e053), #4173 (head 038a7b86) and #4155 (head 500b1db6). Each re-records rows of `tests/structure_budgets.json` against its own base, so the train would take them one serial entry at a time and each later one would need its budget rows re-measured after the one before it landed. This branch is `origin/main` 53a7d0b2c4 with the four heads merged in, unchanged, plus one commit that re-records the budget rows once, measured at the combined tree. Merging it lands all four heads' commits, and GitHub marks the four pull requests merged.

Closes #4002

Refs #3769

The outside request behind #4175 is #4002, by Markus8510; #4175's body carries the thanks.

What this branch adds on top of the four heads:

- Merge resolutions. Each side was kept as written:
  - `tests/features_inputs.py`: #4175's COP-source section and #4173's charge-heat section both appended at the same point. Both are kept, #4175's first, with #4173's duplicate `import asyncio` line dropped.
  - `custom_components/heatpump_optimizer/coordinator.py`: one import line, the union of `learns_cop` (#4175) and `has_lever` (#4155).
  - `docs/configuration.md`: the main-fuse row takes #4179's wording and the live-peak-guard row takes #4155's. Each pull request changed only its own row.
  - `tests/golden/claimed_drift.txt`: #4175 and #4155 each rewrote the `config_flow` claim. Both claims are joined into one line, and `golden.py --record --only config_flow` at the combined head writes a fixture byte-identical to the text merge.
- 686660aec1: deletes `tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json`. #4179 replaced its site, `if extra.size < n_steps:`, with `np.pad`. prepr's ledger predict named that row `STALE PIN` at the combined head, and #4179's own `tests / mutation` run is red.
- f7907a3259: `python3 tests/structure.py --record --allow-regression=...` at the combined tree. The reason is in the commit message.

## Head

`78ad8f4d40fb12983db645ce1b3a071c8f56d74e` merges the authored code head `9463956da5106d3ffe1e94a1c8c5988d29e7eb51` and then merges origin/main `6ece58f66e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`9463956da5106d3ffe1e94a1c8c5988d29e7eb51` (`git rev-parse HEAD`) is a 2-parent merge of the previous head `22cf2576f5` and origin/main `6ece58f66e` (merge base 6ece58f66e, measured 2026-12-10 ~09:05Z), because the head read `DIRTY`: `docs/automations.md` conflicted. The `heatpump_optimizer_monthly_receipt` row takes main's text (main added `saving_wood_cost`; the branch left that row at the base), and the `heatpump_optimizer_comfort_at_risk` row keeps the branch's `peak_guard_suppressing` text (main left that row at the base). The clone's drivers resolved `tests/structure_budgets.json`, `tests/closures.json` and `tests/golden/claimed_drift.txt`; `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED` at 9463956da5 with no row re-recorded.

`22cf2576f590139f11cb6e6973a7e020fd7e55a0` merges the authored code head `9d0d43ca6237028954e480efc09f342fa053e3a5` and then merges origin/main `12c3eaaad8` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`89c63c1f745884722017117778551410c9d996a9` merges the authored code head `625274c8c4be13a0a51b15f7ce27fd804ad5fe36` and then adds one commit containing only this PR's own row, `dev/programme/delivery/4206.md`.

625274c8c4be13a0a51b15f7ce27fd804ad5fe36 (`git rev-parse HEAD`), a 2-parent merge of efb70431b6 and origin/main 2c2d7a2dc3 by the clone's merge drivers (`claimnotes` resolved `tests/golden/claimed_drift.txt`, the ledger driver `tests/closures.json`), because GitHub's driverless merge of efb70431b6 conflicted; merge base 2c2d7a2dc3 (`git merge-base origin/main HEAD`), measured 2026-12-09 ~23:35Z. `tests/entities.py` at efb70431b6: `ALL 2926 ENTITY CHECKS PASSED`. The `## Raise justification` rows were measured at f7907a3259 against 53a7d0b2c4; `python3 tests/structure.py` passes at 625274c8c4be with the budget file unchanged.

## Mutation proof

n/a as a new fix: no production line here is new; the four heads carry their own proofs in #4175, #4179, #4173 and #4155. The round's vacuous probe (`vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)`, proto/vacuous-probe) at 9463956da5 prints rule A 0, B 0, C 35: each C line is a one-for-one production line one of the four heads changed, restored to its base text. Each was re-run at 9463956da5 as a `mutant_run.py --spec` entry written by the probe's `--spec-out`, in three runs, each printing `SURVIVED NULL` first (the unmutated tree green under the command), then one `KILLED` per mutant, 35 of 35:

`--cmd "env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py"` (config_flow.py):
- config_flow.py:1930 LINE_REVERT: killed by `tests/config_flow_steps.py`
- config_flow.py:1931 LINE_REVERT: killed by `tests/config_flow_steps.py`
- config_flow.py:3531 LINE_REVERT: killed by `tests/config_flow_steps.py`

`--cmd "env PYTHONPATH=tests/hastub python3 tests/features_plan.py"` (optimizer.py):
- optimizer.py:2597 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:4138 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:4147 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:5308 LINE_REVERT: killed by `tests/features_plan.py`

`--cmd "sh -c 'PYTHONPATH=tests/hastub python3 tests/features_inputs.py && PYTHONPATH=tests/hastub python3 tests/features_actuation.py && PYTHONPATH=tests/hastub python3 tests/features_model.py'"` (the other production files):
- coordinator.py:1137 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:1225 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:3342 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:3934 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5309 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5344 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5346 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5364 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5365 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5372 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:5400 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:6441 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:6680 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:7762 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:7763 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:7764 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:7796 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- coordinator.py:9211 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:498 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:499 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:520 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:697 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- dhw_learning.py:737 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- flow_meter.py:227 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- flow_meter.py:241 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- heat_energy.py:479 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- thermal_model.py:1391 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
- thermal_model.py:1392 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`

Three of those lines are signatures whose revert restores a renamed parameter (`coordinator.py:9211`, `flow_meter.py:227`, `heat_energy.py:479`); their kill is the body still naming the new name, the shape #4175's own proof records for its `heat_kw` renames, not a behavioural pin. The pre-handoff `python3 tests/mutation_table.py --pin-killed --base origin/main` at 9463956da5 drew 10 new unpinned sites over 13 files (601 unpinned of 9169 candidate sites, 603 at the base 6ece58f66e) across 37 drivers, `tests/features.py` among them; it was stopped after 90 minutes with no pin written, so those pins are left to `mutation-autofix` (`ci-autofix.md`).

## Null control

`git diff 53a7d0b2c4 HEAD` is the four heads' own diffs plus the resolutions listed above. The `config_flow` fixture recorded at this head is byte-identical to the text merge of #4175's and #4155's recordings: `git diff` is empty after `golden.py --record --only config_flow`. Every other fixture is the merge of fixtures that each head left untouched.

## Figures

none

## Raise justification

Rows of `tests/structure_budgets.json` against the merge base 53a7d0b2c4, measured at f7907a3259 by `python3 tests/structure.py --record`, not carried from the four bodies:

- `class_excess_loc` 16929 -> 16831 (down 98)
- `max_class_loc` 7588 -> 7591 (up 3)
- `module_excess_loc` 21479 -> 21515 (up 36)
- every other row is unchanged

The two raised rows are #4175's COP-source feature surface: against its own base, `max_class_loc` +10 and `module_excess_loc` +45. They are net of the decreases recorded by the other three:

- #4179: `class_excess_loc` and `module_excess_loc` down.
- #4173: the standby-cooling learner split out as `dhw_learning.StandbyCooling`, so `class_excess_loc` goes down.
- #4155: `class_excess_loc`, `max_class_loc` and `module_excess_loc` down.

Payments tried: the eight payments listed under `## Raise justification` in #4175's body (1)-(6), which were taken, and (7)-(8), which were not taken, with the reason given there for each. #4179, #4173 and #4155 raise no row against their own bases; their recorded decreases are counted in the figures above. This combination adds no production code beyond the one import-line union, so it has nothing further to pay with. A re-wrap of the coordinator's lines would pay a line count without improving the code, which #4175's body also rules out.

Two raises are approved separately and are not part of this pull request:

- outside PR #4202: `class_excess_loc` +15, `module_excess_loc` +51.
- #4200 (flow-meter part 2): `class_excess_loc` +32, `module_excess_loc` +55, `seam_cut_total` +1 against main 53a7d0b2.

Whichever pull request merges later merges main and re-measures at its own head.

Raised under mandate 6893738184 (scope all, until 2026-12-15T12:00Z).

Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2478->2479), from `python3 -I tools/audit/archscore/score.py --diff 53a7d0b2c4377239a35341e4a17fb4f36a944d29 HEAD` at f7907a3259, and the same line from `--diff 2c2d7a2dc3 HEAD` at 625274c8c4be. `coord_footprint` 2478 -> 2479 is the only metric that moves. It is #4175's own move (2469 -> 2470 against its base), and the other three heads leave it flat.

## Architecture score

- `coord_footprint` 2478 -> 2479: #4175's COP-source part 2 adds one coordinator statement (2469 -> 2470 against its own base, per `## Raise justification` above); the other three heads and this branch's three commits leave it flat. Approved under mandate approval 6268479276.

## Red checks

Red at the previous head 22cf2576f5, in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (read 2026-12-10 ~09:30Z, while `tests / mutation` and several `tests / *` jobs were still running there):

- `budget-raise-gate / budget-raise-gate` (check runs 148990687005, 148990467109): the expected red answered below; it clears on an approving review at the head.
- `gate` (check run 149002071380): the roll-up of the head's reds, clearing with them.

`tests / nightly-status` is red there too and is outside the owed set. Head 9463956da5 has no check runs of its own until it is pushed to the pull request.

Red at f7907a3259 (gate run 48396336129), the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, answered:

- `tests / fast (3.14)` (shard 1/4, job 148635437398): `tests/entities.py` read `2 of 2926 ENTITY CHECKS FAILED`, both the `tests/features.py` freeze's seam rule (`dev/audit/harnesses/features_freeze.py`): #4175 appended its COP-source part-2 span to `tests/features_inputs.py`, whose home by that rule is `tests/features_model.py`. Repaired in efb70431b6 by moving the span home; `python3 dev/audit/harnesses/features_freeze.py --check` reads `HOLDS (0 refusal(s))` at efb70431b6 and `REFUSED (1 refusal(s))` with that commit's diff stashed. Cheaper detector: none to build. `features_freeze.py --check` already runs in seconds and `prepr.sh`'s scoped gate reaches it through `tests/entities.py`; the combine's merge resolution placed #4175's span without running it.
- `tests / mutation` (job 148634557877): `MUTATION TABLE INCONCLUSIVE`, because its `tests/entities.py` baseline was red (`rc=1 failed=3`) at f7907a3259, the same freeze refusal as `tests / fast (3.14)` above; no mutant verdict was read. Repaired by efb70431b6, at which `tests/entities.py` reads `ALL 2926 ENTITY CHECKS PASSED` locally. Cheaper detector: the one named for `tests / fast (3.14)`; this red is its consequence, not a second cause.
- `arch-score / arch-score` (job 148634558327): `FAIL: dS -0.0006 WORSENS; unexplained: coord_footprint 2478->2479`. The rise is #4175's, covered by mandate approval 6268479276; it was red only because the body named no `## Architecture score` section, added below. No code change; no cheaper detector, since `prepr.sh` runs the same score.
- `budget-raise-gate / budget-raise-gate` (expected red): this PR raises two rows of `tests/structure_budgets.json` (see `## Raise justification`). The gate stays red until an approving review is posted at this head under mandate 6893738184. This is not a defect. No cheaper detector exists: the gate's offline half already runs in `prepr.sh`.
- `gate`: the roll-up of the reds above, which clears with them.

Outside the owed set, repaired because this diff's scope selects it (`defect-root-cause.md`, Enforcement): `governance / instrument-self-tests` (job 148634557919) read `OWNER-ONLY CHANNEL BROKEN: SCOPES null` because `tools/audit/check_scopes.py` refused D5's s10 at 4502 units over its 4500 cap, the two harnesses this branch adds. Repaired in d0232a6441; `python3 dev/audit/harnesses/owner_only_channel.py` reads `RESULT arms=48 failed=0` there, and `check_scopes.py --ref HEAD` exits 1 on f7907a3259's table. `tests / nightly-status` is #4183's, not this diff's.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



