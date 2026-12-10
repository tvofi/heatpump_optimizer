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
- 3c42179e56, 704b86c8b9, f2c81d5626 and dca0c2d314: the answer to the fix review's `mutation-vacuous` block at 89c63c1f74, and two merges. See `## Head` and `## Mutation proof`.

## Head

`dca0c2d314ce93c846a333b26bff99b9fe8a4536` (`git rev-parse HEAD`), measured 2026-12-10T05:37Z. It is the live PR head `577fa238a9264889914e73f056bd23536a556f63` plus this repair, which answers the `mutation-vacuous` block at 89c63c1f74. 577fa238a9 is github-actions' second "ci: merge main" past the reviewed head: 89c63c1f74 -> 81e0a44c99 -> 577fa238a9, and the second merge brings in #4210. The repair consists of:

- 3c42179e56 `tests/features_model.py`: two checks on the DHW learner's standby seam. A snapshot's `cooling_rate` restores into `StandbyCooling`. `async_fold_draw_stats` and `async_learn_usage` take the beyond-standby part of a fall from it. An explicit `dhw_cooling_rate` through `async_update_thermal_params` resets the coordinator's standby model to that value with 0 samples.
- 704b86c8b9 `heat_energy.py`: `observe_cycle` passes `heat.value if heat.ok else None` to `observe_counters` again, as main does. Behaviour is unchanged, because the head's `heat_kwh` is that expression, assigned on the line above. The revert was an equivalent mutant that no check can kill.
- f2c81d5626: a merge of the live head 577fa238a9, with no conflict. It makes this head a descendant of the PR's head.
- dca0c2d314: a merge of origin/main a70a1db678, because GitHub read the PR `DIRTY`. `dev/audit/config/scopes.json` conflicted: each side had moved one entry out of the same D5 scope to keep it under its cap. This branch moved `tools/plan/**`, and main moved `dev/audit/harnesses/**`. Both moves are kept. `tools/audit/check_scopes.py --repo . --ref HEAD` exits 0, and `dev/audit/harnesses/owner_only_channel.py` reads `RESULT arms=48 failed=0`.

Merge base: `a70a1db67824c6e51319a1930aa24b8b8bf0de72` (`git merge-base origin/main HEAD`, origin/main a70a1db678 at measurement). `git merge-tree --write-tree origin/main HEAD` exits 0. 89c63c1f74 merged the authored code head 625274c8c4be13a0a51b15f7ce27fd804ad5fe36 and added `dev/programme/delivery/4206.md`. The `## Raise justification` rows were measured at f7907a3259 against 53a7d0b2c4. `python3 tests/structure.py` at this head reads `STRUCTURE RATCHET PASSED`, with the budget file unchanged by this repair.

## Mutation proof

Instrument: `python3 vacuous_probe.py --repo . --head HEAD --base <merge base> --body <body> --spec-out spec.json` (proto/vacuous-probe).

- At 81e0a44c99, base a08cade309, it printed `rule A 0, B 0, C 36 (36 line revert(s), 0 hand-owed)`. These are the fix review's 36 lines at 89c63c1f74, at the same numbers.
- At f2c81d5626 (base 1664b55c46) and at dca0c2d314 (base a70a1db678), it draws the same 35 lines with byte-identical spec text. heat_energy.py:497 is gone, deleted by 704b86c8b9. main's merge moved six coordinator lines up by one: 6676, 7758, 7759, 7760, 7792 and 9207 became 6675, 7757, 7758, 7759, 7791 and 9206. Each moved entry's `old`/`new` text is byte-identical to its 81e0a44c99 entry, which was asserted when the specs were split.

Driver: `tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/<script>.py'`, in its default git-archive copy. Each run's automatic NULL mutant printed `SURVIVED NULL`, so the unedited tree exits 0. `KILLED` therefore means the named script exits non-zero with only that line reverted. The drive had two stages:

1. At 81e0a44c99, over all 36 lines: `features_model`, `features_actuation`, `features_inputs` and `config_flow_steps`, then `features_plan` over the lines still open. 26 were killed by the first four scripts, and `features_plan` killed 3 more. The DHW lines coordinator.py:6436 and dhw_learning.py:520, :697 and :737 survived every script. heat_energy.py:497 survived every script too. 3c42179e56 then killed the four DHW lines under `tests/features_model.py`. Each fails for the reason the head's change states: the reverted text calls `set_cooling_rate`, `apply_cooling_rate` or `_standby_rate`, which the head moved onto `StandbyCooling` and no longer defines. The restore, the draw fold, the usage fold and the explicit-rate reset each raise.
2. Re-executed after each merge (fixer.md step 6), first at f2c81d5626 and then again at dca0c2d314: every one of the 35 drawn lines was driven again under the script that killed it in stage 1, in five parallel runs (`features_model` 24, `features_actuation` 3, `config_flow_steps` 3, `features_plan` 3, `features_inputs` 2). At both heads, all 35 read `KILLED` and all five NULLs read `SURVIVED NULL`.

One line per revert, at this head's line numbers:

- `custom_components/heatpump_optimizer/config_flow.py:1930 LINE_REVERT` -> killed-by tests/config_flow_steps.py rc!=0
- `custom_components/heatpump_optimizer/config_flow.py:1931 LINE_REVERT` -> killed-by tests/config_flow_steps.py rc!=0
- `custom_components/heatpump_optimizer/config_flow.py:3531 LINE_REVERT` -> killed-by tests/config_flow_steps.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:1133 LINE_REVERT` -> killed-by tests/features_actuation.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:1221 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:3337 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:3929 LINE_REVERT` -> killed-by tests/features_actuation.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:5304 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:5339 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:5341 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:5359 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:5360 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:5367 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:5395 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:6436 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (the check added in 3c42179e56)
- `custom_components/heatpump_optimizer/coordinator.py:6675 LINE_REVERT` -> killed-by tests/features_inputs.py rc!=0 (line 6676 at 81e0a44c99)
- `custom_components/heatpump_optimizer/coordinator.py:7757 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (line 7758 at 81e0a44c99)
- `custom_components/heatpump_optimizer/coordinator.py:7758 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (line 7759 at 81e0a44c99)
- `custom_components/heatpump_optimizer/coordinator.py:7759 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (line 7760 at 81e0a44c99)
- `custom_components/heatpump_optimizer/coordinator.py:7791 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (line 7792 at 81e0a44c99)
- `custom_components/heatpump_optimizer/coordinator.py:9206 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (line 9207 at 81e0a44c99)
- `custom_components/heatpump_optimizer/dhw_learning.py:498 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/dhw_learning.py:499 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/dhw_learning.py:520 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (the check added in 3c42179e56)
- `custom_components/heatpump_optimizer/dhw_learning.py:697 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (the check added in 3c42179e56)
- `custom_components/heatpump_optimizer/dhw_learning.py:737 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (the check added in 3c42179e56)
- `custom_components/heatpump_optimizer/flow_meter.py:227 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/flow_meter.py:241 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/heat_energy.py:479 LINE_REVERT` -> killed-by tests/features_actuation.py rc!=0
- `custom_components/heatpump_optimizer/optimizer.py:2596 LINE_REVERT` -> killed-by tests/features_plan.py rc!=0
- `custom_components/heatpump_optimizer/optimizer.py:4113 LINE_REVERT` -> killed-by tests/features_plan.py rc!=0
- `custom_components/heatpump_optimizer/optimizer.py:4122 LINE_REVERT` -> killed-by tests/features_inputs.py rc!=0
- `custom_components/heatpump_optimizer/optimizer.py:5282 LINE_REVERT` -> killed-by tests/features_plan.py rc!=0
- `custom_components/heatpump_optimizer/thermal_model.py:1391 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/thermal_model.py:1392 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/heat_energy.py:497 LINE_REVERT` -> site deleted in 704b86c8b9: the line is main's text again. The revert was equivalent: it named `heat_kwh`, which is assigned `heat.value if heat.ok else None` on the line above. No script killed it, and the probe no longer draws it.

`config_flow.py:1930` is the line the fix review measured KILLED by `tests/config_flow_steps.py`. Both stages agree, at the same line.

`python3 tests/mutation_table.py --pin-killed --base origin/main` wrote no pin. At 704b86c8b9 it drew `10 new unpinned site(s) against a08cade309` and ended `MUTATION TABLE INCONCLUSIVE`, because its `tests/guard_pins.py` baseline was red on main (see `## Red checks`). After #4210 had merged in, the run at f2c81d5626 was still driving its 26 drivers (`tests/entities.py` and `tests/features.py` among them) after about 80 minutes. It was stopped when the PR read `DIRTY`, so the pins are left to `mutation-autofix` (fixer.md step 2: `--pin-killed` is `ci-autofix.md`'s). The 35 kills above are each measured. They do not wait on that pin.

## Null control

- Unmutated, every killing script passes at this head: each of the five stage-2 NULLs printed `SURVIVED NULL`. `tests/features_model.py` reads `ALL 116 FEATURE CHECKS (MODEL SEAM) PASSED`: the 114 at 81e0a44c99 plus the two added.
- With a fix line reverted, no pinned check passes: all 35 drawn reverts read KILLED, 0 SURVIVED. The driver does report survivors. In stage 1, 10 of the 36 lines read `SURVIVED` under all four first-stage scripts.
- 704b86c8b9 changes no behaviour. The restored line is byte-identical to main's, and the value it passes is the one the head's `heat_kwh` held: the same expression, one line above, with nothing between the two lines. `tests/golden.py` (GOLDEN_MODE=drift, against origin/main) at 704b86c8b9 reads `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`.
- `git diff 577fa238a9 HEAD --stat` covers `tests/features_model.py`, the one line of `heat_energy.py`, and main's own files from a70a1db678. There is no golden, budget or claim-file change.

## Figures

- `vacuous_probe.py` at 81e0a44c99 with the reviewed body: `rule A 0, B 0, C 36 (36 line revert(s), 0 hand-owed)`, all `UNMEASURED`. The rule: every 1:1-modified added line under `custom_components/` with no result in the body.
- Stage 1 at 81e0a44c99: 35 KILLED, 1 deleted, 0 survived.
- Stage 2: 35 of 35 KILLED at f2c81d5626, and 35 of 35 KILLED at dca0c2d314.
- `vacuous_probe.py --head HEAD --base a70a1db678 --body <this body>` at this head: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (35 line revert(s), 0 hand-owed)`. heat_energy.py:497 is no longer drawn, because 704b86c8b9 makes it main's text again.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`. `tests/doc_claims.py` at 704b86c8b9 (the comment ratchet's 40-word sentence check on the test files included): `ALL 462 checks PASSED`. At dca0c2d314: `tests/structure.py` reads `STRUCTURE RATCHET PASSED` and `tests/guard_pins.py` reads `ALL 576 GUARD PIN CHECKS PASSED`.
- D12 combination matrix: no axis is reached. 3c42179e56 is test-only. 704b86c8b9 restores main's text for a value that is equal on every install, so every D12 row behaves as it did at 81e0a44c99.

## Raise justification` rows were measured at f7907a3259 against 53a7d0b2c4; `python3 tests/structure.py` passes at 625274c8c4be with the budget file unchanged.

## Mutation proof

n/a: no production line here is new. The round's vacuous probe (`vacuous_probe.py --head HEAD --base 53a7d0b2c4`) prints rule A 0, B 0, C 36: every C line is a line-revert of a production line one of the four heads changed, each answered by that head's own `## Mutation proof` and the train's `tests / mutation` run; the four non-merge commits this branch adds (686660aec1, f7907a3259, d0232a6441, efb70431b6) change no file under `custom_components/` (`git diff --name-only <c>^ <c> | grep -c custom_components` reads 0 for each), and the one merge resolution there is the `coordinator.py` import union. The pre-handoff `python3 tests/mutation_table.py --pin-killed --base origin/main` at efb70431b6 drew 10 new unpinned sites over 13 files and wrote no pin: its run was cut off at 80 minutes by a container restart while its drivers were still running, so the pins are left to `mutation-autofix` (`ci-autofix.md`). The four heads carry their own mutation proofs, in #4175, #4179, #4173 and #4155. This branch adds only merge resolutions and one budget re-record. The one production line it resolves, the `coordinator.py` import, fails at import time if either name is dropped.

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

Read 2026-12-10, at the reviewed head's successors 81e0a44c99 and 577fa238a9. Each check below is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints:

- `tests / fast (3.14)` (shard 4/4, job 148836607599 at 81e0a44c99): `>>> ENDED BEFORE ITS SUMMARY: python3 tests/guard_pins.py (exit 1; last line reached: KeyError: 'Buffer tank: 35 L')`. This was main's red, not this diff's. The same `KeyError` appears in git-archive copies of a08cade309 and 30fe9f9428. main's topology change (8c4dd0a2cb, c38f2f05eb) renamed that heading to `System water: 35 L`. Hotfix #4210 repaired it on main, and 577fa238a9 merged that fix into this branch. `tests/guard_pins.py` at dca0c2d314 reads `ALL 576 GUARD PIN CHECKS PASSED`. Cheaper detector: none to build here. The cause and the countermeasure belong to #4210.
- `tests / mutation` (job 148833046488): green at 81e0a44c99. It is named because a red was predicted: before #4210, the local `mutation_table.py --pin-killed` read `MUTATION TABLE INCONCLUSIVE` on the `guard_pins.py` baseline red named above. That cause is gone at this head. The 36 line reverts are answered one by one under `## Mutation proof`, independently of this check. Cheaper detector: the one named for `tests / fast (3.14)`.
- `arch-score / arch-score`: green at 81e0a44c99 (job 148833046580: `PASS: dS -0.0006 WORSENS; every rise explained in the body: coord_footprint 2478->2479`). An earlier head read red because that head's body had no `## Architecture score` section, which this body carries. The rise is #4175's, approved under mandate approval 6268479276. No code change is owed. No cheaper detector exists, because `prepr.sh` runs the same score.
- `budget-raise-gate / budget-raise-gate` (job 148833046499, expected red): this PR raises two rows of `tests/structure_budgets.json` (see `## Raise justification`). The gate stays red until an approving review is posted at this head under mandate 6893738184. This is not a defect. No cheaper detector exists: the gate's offline half already runs in `prepr.sh`.
- `gate`: the roll-up of the reds above, which clears with them.

Not owed, named only: `governance / instrument-self-tests` is main's D5 cap red (owner-only canary; self-tests outside `tools/audit/seat/`), cured by hotfix #4209. `tests / nightly-status` is main's.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


