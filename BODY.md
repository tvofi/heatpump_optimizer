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
- 3c42179e56 and 704b86c8b9: the answer to the fix review's `mutation-vacuous` block at 89c63c1f74. See `## Head` and `## Mutation proof`.

## Head

`704b86c8b98149098a6d3a7e73b410507ae920b0` (`git rev-parse HEAD`), measured 2026-12-10T03:27Z. It is the PR head `81e0a44c99dd6bb463a1e65f0afa1b6426e78c64` (github-actions' "ci: merge main" of 89c63c1f74, the fix-reviewed head) plus two commits of this repair, which answer the `mutation-vacuous` block at 89c63c1f74:

- 3c42179e56 `tests/features_model.py`: two checks on the DHW learner's standby seam. A snapshot's `cooling_rate` restores into `StandbyCooling`. `async_fold_draw_stats` and `async_learn_usage` take the beyond-standby part of a fall from it. An explicit `dhw_cooling_rate` through `async_update_thermal_params` resets the coordinator's standby model to that value with 0 samples.
- 704b86c8b9 `heat_energy.py`: `observe_cycle` passes `heat.value if heat.ok else None` to `observe_counters` again, as main does. Behaviour is unchanged, because the head's `heat_kwh` is that expression, assigned on the line above. The revert was an equivalent mutant that no check can kill.

Merge base: `a08cade3091db865bf7b0497af1d7fb43b5f0ed6` (`git merge-base origin/main HEAD`), with origin/main at 30fe9f9428 at measurement. `git merge-tree --write-tree origin/main HEAD` exits 0 (no conflict), so the head does not re-merge main. 89c63c1f74 merged the authored code head 625274c8c4be13a0a51b15f7ce27fd804ad5fe36 and added `dev/programme/delivery/4206.md`. The `## Raise justification` rows were measured at f7907a3259 against 53a7d0b2c4. `python3 tests/structure.py` at 704b86c8b9 reads `STRUCTURE RATCHET PASSED`, with the budget file unchanged by this repair.

## Mutation proof

Instrument: `python3 vacuous_probe.py --repo . --head HEAD --base a08cade309 --body <this body> --spec-out spec.json` (proto/vacuous-probe), run at 81e0a44c99. It printed `VACUOUS-PROBE: FAIL -- 13 changed production file(s); rule A 0, B 0, C 36 (36 line revert(s), 0 hand-owed)`. Those 36 are the fix review's 1 measured line and 35 unmeasured lines at 89c63c1f74, at the same line numbers, because the bot's merge moved none of them.

Each spec entry was driven by `tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/<script>.py'` in its default git-archive copy. The scripts were `features_model`, `features_actuation`, `features_inputs` and `config_flow_steps` over all 36 lines, then `features_plan` over the lines still open. Each run's automatic NULL mutant printed `SURVIVED NULL`, so the unedited tree exits 0. `KILLED` therefore means the named script exits non-zero with only that line reverted. (`tests/guard_pins.py` printed `UNMEASURED NULL`: it is red on the unedited tree, as main is. See `## Red checks`.) The four DHW lines marked 3c42179e56 survived every script at 81e0a44c99. They read KILLED by `tests/features_model.py` once 3c42179e56 was committed: `mutant_run.py --spec <those four> --cmd '... tests/features_model.py'`, NULL SURVIVED. Each fails for the reason the head's change states. The reverted text calls `set_cooling_rate`, `apply_cooling_rate` or `_standby_rate`, which the head moved onto `StandbyCooling` and no longer defines. So the restore, the draw fold, the usage fold and the explicit-rate reset each raise.

One line per revert, at this head's line numbers. The only production edit since the probe is a 1:1 edit, so no line moved:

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
- `custom_components/heatpump_optimizer/coordinator.py:6676 LINE_REVERT` -> killed-by tests/features_inputs.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:7758 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:7759 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:7760 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:7792 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/coordinator.py:9207 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/dhw_learning.py:498 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/dhw_learning.py:499 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/dhw_learning.py:520 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (the check added in 3c42179e56)
- `custom_components/heatpump_optimizer/dhw_learning.py:697 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (the check added in 3c42179e56)
- `custom_components/heatpump_optimizer/dhw_learning.py:737 LINE_REVERT` -> killed-by tests/features_model.py rc!=0 (the check added in 3c42179e56)
- `custom_components/heatpump_optimizer/flow_meter.py:227 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/flow_meter.py:241 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/heat_energy.py:479 LINE_REVERT` -> killed-by tests/features_actuation.py rc!=0
- `custom_components/heatpump_optimizer/heat_energy.py:497 LINE_REVERT` -> site deleted in 704b86c8b9: the line is main's text again; the revert was equivalent (it named `heat_kwh`, assigned `heat.value if heat.ok else None` on the line above), killed by no script, and the probe at the new head no longer draws it
- `custom_components/heatpump_optimizer/optimizer.py:2596 LINE_REVERT` -> killed-by tests/features_plan.py rc!=0
- `custom_components/heatpump_optimizer/optimizer.py:4113 LINE_REVERT` -> killed-by tests/features_plan.py rc!=0
- `custom_components/heatpump_optimizer/optimizer.py:4122 LINE_REVERT` -> killed-by tests/features_inputs.py rc!=0
- `custom_components/heatpump_optimizer/optimizer.py:5282 LINE_REVERT` -> killed-by tests/features_plan.py rc!=0
- `custom_components/heatpump_optimizer/thermal_model.py:1391 LINE_REVERT` -> killed-by tests/features_model.py rc!=0
- `custom_components/heatpump_optimizer/thermal_model.py:1392 LINE_REVERT` -> killed-by tests/features_model.py rc!=0

`config_flow.py:1930` is the line the fix review measured KILLED by `tests/config_flow_steps.py`. This run agrees, at the same line. Re-running the probe at 704b86c8b9 with this body reads the figure under `## Figures`.

`python3 tests/mutation_table.py --pin-killed --base origin/main` at 704b86c8b9 drew `10 new unpinned site(s) against a08cade309` and ended `MUTATION TABLE INCONCLUSIVE`. Its baseline `tests/guard_pins.py: rc=1 failed=1` (`KeyError: 'Buffer tank: 35 L'`) is main's red, so it wrote no pin and there is nothing to commit. The pins are left to `mutation-autofix` (`ci-autofix.md`) once hotfix #4210 has made that baseline green.

## Null control

- Unmutated, every killing script named above passes at this head: `tests/features_model.py` `ALL 116 FEATURE CHECKS (MODEL SEAM) PASSED` (114 at 81e0a44c99, plus the two added), `tests/features_actuation.py` `ALL 126`, and `tests/features_inputs.py` `ALL 61`. Each mutant_run NULL also read `SURVIVED NULL` for `config_flow_steps` and `features_plan`.
- 704b86c8b9 changes no behaviour. The line it restores is byte-identical to main's line, and the value it passes is the one the head's `heat_kwh` held: the same expression, one line above, with nothing between the two lines. `git diff a08cade309 HEAD -- custom_components/heatpump_optimizer/heat_energy.py` no longer shows that line as changed.
- `git diff 81e0a44c99 HEAD --stat` is `tests/features_model.py` and that one line of `heat_energy.py`. There is no golden, budget or claim-file change.

## Figures

- `vacuous_probe.py --head 81e0a44c99 --base a08cade309 --body <the reviewed body>`: `rule A 0, B 0, C 36 (36 line revert(s), 0 hand-owed)`, all 36 `UNMEASURED`. Rule: every 1:1-modified added line under `custom_components/` with no result in the body.
- Driven results over the 36 lines, from `mutant_run.py` lines `KILLED <name>`: 35 KILLED, 1 deleted (heat_energy.py:497). 31 were killed at 81e0a44c99 with no new check. 4 (coordinator.py:6436, dhw_learning.py:520, :697, :737) were killed after 3c42179e56. 0 survived. Null control: 10 of the 36 read `SURVIVED` under all four first-stage scripts, so the driver does report survivors.
- `vacuous_probe.py --head HEAD --base a08cade309 --body <this body>` at 704b86c8b9: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (35 line revert(s), 0 hand-owed)`. The 36th line, heat_energy.py:497, is no longer drawn, because 704b86c8b9 makes it main's text again.
- `tests/structure.py` at 704b86c8b9: `STRUCTURE RATCHET PASSED`.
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

Red at 81e0a44c99 (check-runs read 2026-12-10T03:20Z), in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, answered:

- `tests / fast (3.14)` (shard 4/4, job 148836607599): `>>> ENDED BEFORE ITS SUMMARY: python3 tests/guard_pins.py (exit 1; last line reached: KeyError: 'Buffer tank: 35 L')`. This is main's red, not this diff's. The same script exits with the same `KeyError` in git-archive copies of the merge base a08cade309 and of origin/main 30fe9f9428. main's topology change (8c4dd0a2cb, c38f2f05eb) renamed that heading to `System water: 35 L`, and `_topology_pins` still reads the old key. Hotfix #4210 (R11-HOTFIX-GUARDPINS-BUFFER-HEADING) repairs it, so this branch does not repeat that repair. Cheaper detector: none to build here. The scoped gate selects `guard_pins.py` for `topology.py`, and the cause and countermeasure belong to #4210.
- `tests / mutation` (job 148833046488): green at 81e0a44c99. It is named because a red was predicted. The local `mutation_table.py --pin-killed` at 704b86c8b9 reads `MUTATION TABLE INCONCLUSIVE` on the `tests/guard_pins.py` baseline red named above, and CI's run at this head can read the same until #4210 lands. The 36 line reverts are answered one by one under `## Mutation proof`, independently of this check. Cheaper detector: the one named for `tests / fast (3.14)`. Such a red would be a consequence of that one, not a second cause.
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


