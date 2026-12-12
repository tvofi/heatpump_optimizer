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

- c306a4f16b: moves one coordinator statement behind `flow_meter` (see `## Raise justification`, payment (9)) and re-records three budget rows down by one line each.

## Head

`82c25cecb60a0475f01483e7096e1e6eacbdad75` (`git rev-parse HEAD`) is one commit on `07adc986561633adb489f05f9e8e0bf20941d422` (the bot's `ci: re-record closures` over `b75b061dd7`), merge base `86376ab448` (`git merge-base origin/main HEAD`), measured 2026-12-12 against origin/main `edae518476`; `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main was not merged. The commit adds to the fi, nb and da dictionaries in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` the five keys the branch's en, sv and de carry for #4175 and main's v10.3.1 dictionaries lack:

- `health.input_heat_pump_cop_entity`: the options flow's `heat_pump_cop_entity` label from `translations/<lang>.json`, the `(valinnainen)`/`(valgfritt)`/`(valgfri)` marker stripped (fi `Lämpöpumpun COP-anturi`, nb and da `COP-sensor for varmepumpen`).
- `health.cop_reason_sensor`, `health.cop_reason_sensor_estimate`, `health.cop_reason_no_cop_reading`, `health.cop_reason_cop_learning_off`: written in each language beside that dictionary's `cop_reason_heat_metered` and `cop_reason_estimated_inputs` wording. en's strings carry no placeholders, and none were added.

Checks at `82c25cecb6`, each with `PYTHONPATH=tests/hastub`:
- `node tests/card.mjs` rc=0 `ALL CARD CHECKS PASSED`. Null control: at `07adc98656` it prints `8 CARD CHECK(S) FAILED` (key-for-key, its planted-key control, UX-HEALTH A for fi, nb and da, UX-HEALTH E for fi, nb and da).
- `tests/entities.py` rc=0 `ALL 3073 ENTITY CHECKS PASSED`; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: FULL` (`.github/workflows/tests.yml` is in the branch's diff). Scoped to this commit alone (`--diff HEAD~1`) it names `tests/arch_score_head.py`, `tests/deployment_shape.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features.py`, `tests/harness_headers.py`, `tests/plan_view.py`, `tests/card.mjs`, `tests/card_drift.mjs`; their results are under `## Figures`.

D12 (owner order 2026-12-04): the commit adds display strings only; the rows (COP sensor present or absent, marked estimate or not, COP learning on or off) are #4175's, driven by its spans, and the card's UX-HEALTH A and E checks now hold them in fi, nb and da as in en, sv and de.

### Earlier heads

`b75b061dd73e547dbe3a53ad95b9a5571b0c3a14` merges the authored code head `67c89d5a2a7ebc745b023ac1863167f2a692bd0a` and then merges origin/main `86376ab448` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`67c89d5a2a7ebc745b023ac1863167f2a692bd0a` (`git rev-parse HEAD`) is a 2-parent merge of `b6c86f3abb` (described below) and origin/main `e6591256e9`, measured 2026-12-11T09:33Z against merge base `e6591256e9` (`git merge-base origin/main HEAD`). Main moved while `b6c86f3abb` was being checked: #4238 (the features-freeze hotfix) and #4219 (R11-SEAM-REASON-TEXT-SPLICE) landed, and `git merge-tree --write-tree origin/main b6c86f3abb` reported a conflict in `tests/features_model.py`. That merge is why this head exists.

Hand-resolved hunk at `67c89d5a2a` (delta reviewer: read this one beside the three listed for `b6c86f3abb` below):

- `tests/features_model.py`, after the `_dg_rows` checks: a textual conflict only. Both sides appended a section at the same point: this branch's COP-source part-2 span (`_in_cop_runs` and the `_cs_*` section, #4175) and main's R11-SEAM-REASON-TEXT-SPLICE census (`_rts_*`, #4219). Both are kept, this branch's first, each with its own closing `R.check(...)`.

Resolved by the drivers at `67c89d5a2a`: `tests/structure_budgets.json` (ledger driver, both sides' deltas summed; `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`, and no row was re-recorded by hand) and `tests/closures.json` (ledger driver). Main's `tests/features.py` line payment (#4238) merged without conflict: `tests/features.py` has 106244 lines against the 106244 that `tests/features_frozen_budgets.json` records.

Checks run at `67c89d5a2a`, each with `PYTHONPATH=tests/hastub`. `closure.py select` still prints `MODE: FULL`, because `.github/workflows/tests.yml` is in the diff.
- `tests/features_model.py` rc=0 `ALL 195 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `tests/features_inputs.py` rc=0 `ALL 69 FEATURE CHECKS (inputs) PASSED`.
- `tests/entities.py` rc=0 `ALL 3073 ENTITY CHECKS PASSED`. The freeze red that `b6c86f3abb` inherited is cured by #4238's merge.
- `tests/config_flow_steps.py` rc=0 `ALL 828 checks PASSED`. Main's #4219 changed the translations.
- `tests/features_surface.py` rc=0 `ALL 642 FEATURE CHECKS (surface) PASSED`.
- `tests/doc_claims.py` rc=0 `ALL 473 checks PASSED`. Its comment ratchet holds the 40-word sentence check on `tests/features_plan.py`.
- `tests/features_plan.py` rc=0 `ALL 240 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `tests/features.py` rc=0 `ALL 6489 FEATURE CHECKS PASSED`.
- `python3 tests/env_drift.py --all origin/main` rc=0: `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`.
- `python3 -I tools/audit/archscore/score.py --diff e6591256e96d350973bd435bed1cd99465754a54 HEAD`: `Architecture score: dS +0.0000 NULL`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `vacuous_probe.py --repo . --head HEAD --base e6591256e9 --body <this body>`: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (37 line revert(s), 0 hand-owed)`. Main's merge moved none of the 37 reverts off the numbers recorded under `## Mutation proof`.

Earlier head, as this body recorded it before the second merge:

`b6c86f3abb085df16efcae96733aa66a9817e3f0` (`git rev-parse HEAD`) is the previous handoff `a7368cd3685fb52013eee77ef55b9cb00c60b48d` plus two commits, measured 2026-12-11T07:49Z against origin/main `9fcab2c0e8` (merge base `9fcab2c0e8`, `git merge-base origin/main HEAD`). `a7368cd3` was never applied to the pull request because main moved; the pull request's head is still `44af6f9a4e`.

- `0dbd87d564`, a 2-parent merge of `a7368cd3` and origin/main `9fcab2c0e8` (main's v10.3.1 stamp `13ff565ec0` and the merges after it, including #4202), made because `git merge` conflicted on two files. The clone's `claimnotes` and ledger drivers were installed (`python3 tests/env_drift.py --install-merge-driver` printed `MERGE-CLAIM: already-installed`).
- `b6c86f3abb`, a semantic resolution of the same merge (see below).

Hand-resolved hunks, the only ones (delta reviewer: read these alone):

- `custom_components/heatpump_optimizer/optimizer.py`, in the result-assembly block of `HeatPumpOptimizer` (the line after `room = upper_temps if ...`): this branch added `idle_caps = _idle_caps(h.power_caps_extra, _duty_floor(self))` (#4179), and main's #4202 added `source_report = fuel_report(h.source_cost, source_kw, h.dt)` at the same point. Both are kept, this branch's first. The two assignments are independent: each reads only `h` and earlier locals, and each binds a name the other does not read.
- `tests/features_inputs.py`, at the end of the file: this branch's #3769 charge-heat section (`_uf_*`, `_rc_cycle`, #4173) and main's R11-OUTSIDE-HYBRID-SOURCE-P2 part E section (`_pe_*`, #4202) were both appended at the same point. Both are kept, this branch's first, each with its own closing `R.check(...)`.
- `b6c86f3abb`, `tests/features_inputs.py`, one added line: main's part E section calls `_InReader`, which main imports in the module header (`from heatpump_optimizer.inputs import InputReader as _InReader`). This branch had moved the header's COP fixtures to `tests/plants.py` and dropped that import line, so the merged file raised `NameError: name '_InReader' is not defined` at the first part E check. The commit restores main's line at main's position, after the `Segment` import. `tests/features_inputs.py` reads `ALL 69 FEATURE CHECKS (inputs) PASSED` at `b6c86f3abb`, and failed with that `NameError` at `0dbd87d564`.

Resolved by the drivers, not by hand: `tests/structure_budgets.json` (ledger driver, both sides' deltas summed against the merge base `fdb191b008`: `class_excess_loc` 16879, `max_class_loc` 7570, `module_excess_loc` 21624, which is main's 16978/7568/21589 plus this branch's -99/+2/+35, the deltas `## Raise justification` records). The seat brief asked for the lower of each cap. The lower caps (16864, 7568, 21573) sit below what the merged tree measures, because main's own +15 and +51 growth and this branch's +35 and +2 are both in the tree. Taking them would turn `tests/structure.py` red, so the driver's summed values are kept. Against main, the merge raises only this branch's own +2 and +35, and lowers `class_excess_loc` by 99. `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED` at `b6c86f3abb`, each of the three rows at measured == budget. Also resolved by the drivers: `tests/closures.json` (ledger driver, set merge) and `tests/golden/claimed_drift.txt` (`claimnotes`: main's v10.3.1 stamp emptied the list and set `claims-for: 10.3.1`, equal to `VERSION`; this branch's `config_flow` line is kept).

Checks run at `b6c86f3abb`, each with `PYTHONPATH=tests/hastub`. `python3 tests/closure.py select --diff 9fcab2c0e8` prints `MODE: FULL` (reason: `.github/workflows/tests.yml` is in the diff), so CI runs the whole suite. The scripts below are the `tests/closures.json` closures holding the two conflicted files, plus the run_always claims check:
- `tests/features_inputs.py` rc=0 `ALL 69 FEATURE CHECKS (inputs) PASSED`. At `0dbd87d564`, before the import fix, it was rc=1 with the `NameError` (the control).
- `tests/features_plan.py` rc=0 `ALL 240 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `tests/features.py` rc=0 `ALL 6489 FEATURE CHECKS PASSED`.
- `tests/features_model.py` rc=0 `ALL 190 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `tests/guard_pins.py` rc=0 `ALL 602 GUARD PIN CHECKS PASSED`.
- `tests/validate.py` rc=0 `NO ISSUES`.
- `tests/edge.py` rc=0 `ALL EDGE CASES PASS`.
- `tests/doc_claims.py` rc=0 `ALL 473 checks PASSED`. Its comment ratchet holds the 40-word sentence check on `tests/features_plan.py`.
- `tests/entities.py` rc=1 `4 of 3073 ENTITY CHECKS FAILED`: main's features freeze, all four inherited (`## Red checks`).
- `python3 tests/env_drift.py --all origin/main` rc=0: `CLAIMED config_flow: 11 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`.
- `python3 tests/env_drift.py --claims-only origin/main` rc=0 `claims hygiene: origin/main ok`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 -I tools/audit/archscore/score.py --diff 9fcab2c0e8157314b64b189c7b084859d300a86b HEAD`: `Architecture score: dS +0.0000 NULL`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` rc=0: `claims hygiene: 9fcab2c0e8... ok`, `CI PREDICT: no closures, fast, governance or instrument red predicted against 9fcab2c0e815`, `PR-BODY: 0 error(s)`.

The scripts in the two closures that were not run here (`backtest`, `optimality`, `stress`, `golden`, `card*.mjs` and the rest of the 35) are left to CI, whose `MODE: FULL` runs them.

Earlier head, as the previous body recorded it:

`a7368cd3685fb52013eee77ef55b9cb00c60b48d`'s own account follows.

`a7368cd3685fb52013eee77ef55b9cb00c60b48d` (`git rev-parse HEAD`) is a 2-parent merge of `fa2217c4676cc3e727cf5526f95177032eeb14ee` and origin/main `fdb191b008` (merge base `fdb191b008`, `git merge-base origin/main HEAD`, measured 2026-12-11), made because main moved while this body was pushed and GitHub's driverless merge conflicts on `tests/golden/claimed_drift.txt` (`body_push.sh`'s predictor: `AGREEMENT UNMERGED`). No hunk was resolved by hand: the `claimnotes` driver joined main's five `coord_*` claims (R11-D12-BUFFER-LABEL-P2, `claims-for: 10.3.0` on both sides, equal to `VERSION`) with this branch's `config_flow` line, and `python3 tests/env_drift.py --drop-inherited fdb191b008` printed `AUTOFIX: skip-not-inherited`; main's other files (`tests/features_surface.py`, the roster and a delivery row) merged without conflict. `fa2217c4676cc3e727cf5526f95177032eeb14ee` is `47a7a4e9fa9c19ee4b6e7c5d56ca0994e4ad34a9` plus one commit, measured 2026-12-10 against merge base `faedc1c7cf`. `47a7a4e9fa` is a 2-parent merge of the previous head `44af6f9a4e` and origin/main `faedc1c7cf` (merge base `faedc1c7cf`, measured 2026-12-10), made because `git merge-tree --write-tree origin/main 44af6f9a4e` conflicted; the clone's `claimnotes` and ledger drivers were installed (`python3 tests/env_drift.py --install-merge-driver`). The merge itself adds no code of this branch's own.

The one commit on top of the merge, `fa2217c467`, is a semantic resolution of the same merge: main's #4164 added `translations/da.json`, `fi.json` and `nb.json` after this branch added nine keys to `strings.json` (the COP sensor `heat_pump_cop_entity`, `heat_pump_cop_source` and `heat_pump_cop_sees_dhw` labels and descriptions, `cop_learning_enabled`'s label and description, and `options.error.cop_entity_needs_power`). At `47a7a4e9fa`, `tests/entities.py` read `13 of 3073 ENTITY CHECKS FAILED`, nine of them `da.json/fi.json/nb.json has exactly strings.json's keys` and the label/description checks per file naming those keys. The commit adds the nine keys to each of the three files at strings.json's position, translated from the English text (the Swedish as cross-check), with each file's own terms for the neighbouring meters (`Effektmåler`/`tehomittari`, `estimat`/`arvio`/`anslag`); `git diff 47a7a4e9fa HEAD --stat` is 3 files, 27 insertions, no deletion. Delta reviewer: read this commit beside the `tests/features_model.py` hunk.

Checks run, each with `PYTHONPATH=tests/hastub` (the scope is `MODE: FULL` by `python3 tests/closure.py select --diff faedc1c7cf`, because `.github/workflows/tests.yml` is in the diff, so CI runs the whole suite): at the merge `47a7a4e9fa`, `tests/features_model.py` rc=0 `ALL 190 FEATURE CHECKS (MODEL SEAM) PASSED`, `tests/features.py` rc=0 `ALL 6489 FEATURE CHECKS PASSED`, `tests/features_plan.py` rc=0 `ALL 229 FEATURE CHECKS (PLAN SEAM) PASSED`, `tests/doc_claims.py` rc=0 `ALL 473 checks PASSED` (its comment ratchet holds the 40-word sentence check on `tests/features_plan.py`), `tests/entities.py` rc=1 `13 of 3073 ENTITY CHECKS FAILED`; at `fa2217c467`, `tests/entities.py` rc=1 `4 of 3073 ENTITY CHECKS FAILED` (main's freeze red, `## Red checks`), `tests/config_flow_steps.py` rc=0 `ALL 828 checks PASSED`, `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`, and `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` rc=0 (`CI PREDICT: no closures, fast, governance or instrument red predicted against fdb191b00845`; `PR-BODY: 0 error(s)`). The scripts run only at the merge were not re-run at `fa2217c467`, which changes only the three translation files; CI runs them there. At `a7368cd368`: `tests/features_surface.py` (main's changed seam script) rc=0 `ALL 642 FEATURE CHECKS (surface) PASSED`, `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`, and the scoped `prepr.sh` rc=0 again (`claims hygiene: fdb191b008... ok`; `CI PREDICT: no closures, fast, governance or instrument red predicted against fdb191b00845`; `PR-BODY: 0 error(s)`).

Hand-resolved hunk, the only one (delta reviewer: read this hunk alone):

- `tests/features_model.py`: a textual conflict only. Both sides appended a section at the same point after the `_dg_rows` checks: this branch's COP-source part-2 span (`_in_cop_runs` and the `_cs_*` section, #4175) and main's coil-wood pairing section (`R11-NIGHTLY-COLD-RANK P1`, `_wf_*`/`_r1`..`_r4`). Both are kept as written, this branch's first. The merge defines no new duplicate top-level name: a regex scan of module-level assignments and defs finds `_cm_rows`, `_a` and `_b` assigned more than once, 6 times in all, in this head, in `44af6f9a4e` and in origin/main alike.

Resolved by the drivers, not by hand: `tests/structure_budgets.json` (ledger driver, both sides' deltas summed: `class_excess_loc` 16864, `max_class_loc` 7570, `module_excess_loc` 21573, which is main's 16963/7568/21538 plus this branch's -99/+2/+35 against its base, the raise `## Raise justification` records; the merge raised nothing further) and `tests/closures.json` (ledger driver, `inert_reads` merged as a set). `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED` at this head, each of the three rows at measured == budget.

Earlier head, as the previous body recorded it:

`44af6f9a4e6cf2e303d5b2633dae28f788ab5532` merges origin/main `187d6b2cd1` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f` merges the authored code head `67a42787fbed0729e0ebd661b29c71c0b41e1436`.

`67a42787fbed0729e0ebd661b29c71c0b41e1436` (`git rev-parse HEAD`) is the pull request's head `abebc0dd5c180059bc2c8400feec026e7e49e9e1` (one `ci: merge main` over `c101e2d4d4`) plus one commit, measured 2026-12-10 against merge base `975a8ee04d` (`git merge-base origin/main HEAD`). The commit adds two routing fields, `"owner": "debt:D3-s3"` and `"due": "2027-01-11"`, to each of this branch's three `dhw_learning.py` gap rows under `tests/mutation_ledger/survivor_triage/` (`UnflaggedCharge._joins CMP_BOUND 98274c5c`, `UnflaggedCharge.step CMP_BOUND 69f247d5` and `79f82f21`), and nothing else: 3 files, 6 insertions. `debt:D3-s3` is the owner `python3 tests/mutation_table.py --routing` proposes for `dhw_learning.py` (its `suggest_owner`, offline); `2027-01-11` is the time box the other 66 gap rows carry. No verdict, reason or `old` pin changed. `python3 tests/mutation_table.py --routing` read `3 gap unowned` with six refusal lines at `abebc0dd` and reads `217 open, 217 routed, 0 unrouted (0 past 3 d), 69 gap, 0 gap unowned, 0 gap past due` with no refusal line at this head. `git merge-tree --write-tree origin/main HEAD` exits 0.

Earlier head, as the previous body recorded it:

`c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562` merges the authored code head `fa39494fee6c46fb11a1d0b9b7e86a37547c370c` and then merges origin/main `a5dbe3d3a0` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`fa39494fee6c46fb11a1d0b9b7e86a37547c370c` (`git rev-parse HEAD`), measured 2026-12-10 ~19:30Z against origin/main `b35557330c` (`git merge-base origin/main HEAD`). It is the previous code head `3b4adefa17` plus one 2-parent merge of origin/main `b35557330c`, made because `git merge-tree --write-tree origin/main 3b4adefa17` conflicted on two files; the clone's `claimnotes` and ledger drivers were installed (`python3 tests/env_drift.py --install-merge-driver`):

- `tests/golden/claimed_drift.txt`: the driver refused `CONFLICTING CLAIMS` on `config_flow`. Main's v10.3.0 stamp emptied the list and set `claims-for: 10.3.0`, which equals `VERSION` at this head. This branch keeps only its own claim: the `config_flow` line's #4175/#4155 half. The #4200 half (R11-OWNER-FLOW-METER-HEAT-P2) and the inherited `coord_all_features` line (R11-OWNER-WOOD-COST-SAVING) are main's, shipped in 10.3.0, and are dropped. `python3 tests/env_drift.py --all b35557330c` at this head: `CLAIMED config_flow: 11 leaves moved`, `ok    coord_all_features is byte-identical to b35557330c...` (so its inherited claim would have been stale), `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`.
- `tests/plants.py`: a textual conflict only. Both sides appended a block at the end of the file: this branch's `_in_*` COP fixtures and main's `_hp_*`/`_dsp_*` heat-price fixtures (#4167). Both are kept, this branch's first. No top-level name is defined twice (an `ast` scan of the merged file's module-level defs and assignments prints `[]`).
- `tests/structure_budgets.json` and `tests/closures.json` were resolved by the ledger driver (both sides' deltas summed; closures merged as a set). No budget was raised by the merge: see `## Raise justification`.

Scripts whose `tests/closures.json` closure holds `tests/plants.py`, run at this head with `PYTHONPATH=tests/hastub`: each exit 0, their last lines: `tests/block_duty.py` `ALL 249 BLOCK DUTY CHECKS PASSED`; `tests/doc_claims.py` `ALL 462 checks PASSED`; `tests/entities.py` `ALL 2942 ENTITY CHECKS PASSED`; `tests/features.py` `ALL 6462 FEATURE CHECKS PASSED`; `tests/features_actuation.py` `ALL 134 FEATURE CHECKS (ACTUATION SEAM) PASSED`; `tests/features_cycle.py` `ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED`; `tests/features_inputs.py` `ALL 61 FEATURE CHECKS (inputs) PASSED`; `tests/features_model.py` `ALL 182 FEATURE CHECKS (MODEL SEAM) PASSED`; `tests/features_plan.py` `ALL 229 FEATURE CHECKS (PLAN SEAM) PASSED`; `tests/features_surface.py` `ALL 636 FEATURE CHECKS (surface) PASSED`. `python3 tests/closure.py select --diff b35557330c` prints `MODE: FULL` (reason: `.github/workflows/tests.yml` is in the diff), so CI runs the whole suite; the scoped gate was not reproduced locally.

The merge shifted line numbers in `coordinator.py` and `optimizer.py`, so every `LINE_REVERT` under `## Mutation proof` was re-taken at this head; the line numbers there are this head's.

Earlier head, as the previous body recorded it:

`3b4adefa1712f5cef91b4344d21dc185c9695ef9` (`git rev-parse HEAD`), measured 2026-12-10 ~19:10Z against origin/main `cb2072352a`. It is the previous head `78ad8f4d40` plus three commits:

- `0a96d571ca`, a 2-parent merge of `78ad8f4d40` and origin/main `cb2072352a`, because the pull request read `DIRTY` once #4200 (the house circuit's flow meter, part 2) landed. Eleven files conflicted, and each side is kept as written: `flow_meter.observe_water` takes main's `cooling` flag and then this branch's `meter` and `power_kw` (the coordinator's one call passes all three; the two test calls that passed `meter` by position now pass it by keyword); `config_flow.py` imports both sides' names and refuses on `house_meter_refusal` and then on `cop_entity_needs_power`; `flow_lift.py`, `strings.json`, the three translations, `tests/config_flow_steps.py` and `tests/features_model.py` keep both appended spans, this branch's first. `tests/golden/claimed_drift.txt`: both sides rewrote the `config_flow` claim, which the `claimnotes` driver refuses, so the two claims are joined on one line; `golden.py --record --only config_flow` at the merge writes a fixture byte-identical to the text merge (`git diff --quiet` exits 0 after it). The clone's drivers resolved `tests/structure_budgets.json` and `tests/closures.json`; `python3 tests/structure.py` read `STRUCTURE RATCHET PASSED` at `0a96d571ca` with no row re-recorded.
- `c306a4f16b`, the payment under `## Raise justification`.
- `3b4adefa17`, mutation pins only: the payment changed the text of two pinned guards in `_fold_cop_evidence`, so their two `killed_by` records are replaced, and the return of `cop_sample_for` is pinned; `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py` wrote the three. The mutation runs below were taken at `c306a4f16b`, whose `custom_components/` and `tests/features_model.py` are the head's (`git diff --quiet c306a4f16b HEAD -- custom_components tests/features_model.py` exits 0).

Earlier heads, as the previous body recorded them:

`78ad8f4d40fb12983db645ce1b3a071c8f56d74e` merges the authored code head `9463956da5106d3ffe1e94a1c8c5988d29e7eb51` and then merges origin/main `6ece58f66e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`9463956da5106d3ffe1e94a1c8c5988d29e7eb51` (`git rev-parse HEAD`) is a 2-parent merge of the previous head `22cf2576f5` and origin/main `6ece58f66e` (merge base 6ece58f66e, measured 2026-12-10 ~09:05Z), because the head read `DIRTY`: `docs/automations.md` conflicted. The `heatpump_optimizer_monthly_receipt` row takes main's text (main added `saving_wood_cost`; the branch left that row at the base), and the `heatpump_optimizer_comfort_at_risk` row keeps the branch's `peak_guard_suppressing` text (main left that row at the base). The clone's drivers resolved `tests/structure_budgets.json`, `tests/closures.json` and `tests/golden/claimed_drift.txt`; `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED` at 9463956da5 with no row re-recorded.

`22cf2576f590139f11cb6e6973a7e020fd7e55a0` merges the authored code head `9d0d43ca6237028954e480efc09f342fa053e3a5` and then merges origin/main `12c3eaaad8` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`89c63c1f745884722017117778551410c9d996a9` merges the authored code head `625274c8c4be13a0a51b15f7ce27fd804ad5fe36` and then adds one commit containing only this PR's own row, `dev/programme/delivery/4206.md`.

625274c8c4be13a0a51b15f7ce27fd804ad5fe36 (`git rev-parse HEAD`), a 2-parent merge of efb70431b6 and origin/main 2c2d7a2dc3 by the clone's merge drivers (`claimnotes` resolved `tests/golden/claimed_drift.txt`, the ledger driver `tests/closures.json`), because GitHub's driverless merge of efb70431b6 conflicted; merge base 2c2d7a2dc3 (`git merge-base origin/main HEAD`), measured 2026-12-09 ~23:35Z. `tests/entities.py` at efb70431b6: `ALL 2926 ENTITY CHECKS PASSED`. The `## Raise justification` rows were measured at f7907a3259 against 53a7d0b2c4; `python3 tests/structure.py` passes at 625274c8c4be with the budget file unchanged.

## Mutation proof

Re-taken at `b6c86f3abb085df16efcae96733aa66a9817e3f0` (the merge of origin/main `9fcab2c0e8`): `vacuous_probe.py --repo . --head HEAD --base 9fcab2c0e8 --body <the previous body>` printed `rule A 0, B 0, C 6 (37 line revert(s), 0 hand-owed)`. The six unmeasured are lines that main's merge moved. Main's #4202 lines in `optimizer.py` shift `optimizer.py:2602` to `:2607`, `:4131` to `:4175`, `:4140` to `:4184` and `:5301` to `:5347`. `config_flow.py:3530` and `coordinator.py:9196` sit at the numbers the previous re-take recorded below. The other 31 sit at the numbers listed below. All six were re-run as `mutant_run.py --spec` entries from the probe's `--spec-out`, under three commands. Each command printed `SURVIVED NULL` first (the unmutated control, green), and then:

- `--cmd "env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py"`: `KILLED config_flow.py:3530:LINE_REVERT`
- `--cmd "env PYTHONPATH=tests/hastub python3 tests/features_plan.py"`: `KILLED optimizer.py:2607:LINE_REVERT`, `KILLED optimizer.py:4175:LINE_REVERT`, `KILLED optimizer.py:4184:LINE_REVERT`, `KILLED optimizer.py:5347:LINE_REVERT`
- `--cmd "sh -c 'PYTHONPATH=tests/hastub python3 tests/features_inputs.py && PYTHONPATH=tests/hastub python3 tests/features_actuation.py && PYTHONPATH=tests/hastub python3 tests/features_model.py'"`: `KILLED coordinator.py:9196:LINE_REVERT`

The six, in the list format the probe reads:
- config_flow.py:3530 LINE_REVERT: killed by `tests/config_flow_steps.py`
- optimizer.py:2607 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:4175 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:4184 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:5347 LINE_REVERT: killed by `tests/features_plan.py`
- coordinator.py:9196 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`

Earlier proofs, as the previous body recorded them:

Re-taken at `47a7a4e9fa9c19ee4b6e7c5d56ca0994e4ad34a9` (the merge of origin/main `faedc1c7cf`): `vacuous_probe.py --repo . --head HEAD --base faedc1c7cf --body <this body>` printed `rule A 0, B 0, C 2 (37 line revert(s), 0 hand-owed)`, the two unmeasured being lines main's merge moved: `config_flow.py:3535` is now `:3530` and `coordinator.py:9210` is now `:9196`; the other 35 sit at the numbers listed below. Both were re-run as `mutant_run.py --spec` entries from the probe's `--spec-out`, each printing `SURVIVED NULL` (the unmutated control, green) and then:

- `--cmd "env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py"`: `KILLED config_flow.py:3530:LINE_REVERT`
- `--cmd "sh -c 'PYTHONPATH=tests/hastub python3 tests/features_inputs.py && PYTHONPATH=tests/hastub python3 tests/features_actuation.py && PYTHONPATH=tests/hastub python3 tests/features_model.py'"`: `KILLED coordinator.py:9196:LINE_REVERT`

Earlier proofs, as the previous body recorded them:

The payment's own revert, `python3 tools/audit/seat/mutant_run.py --probe --diff 0a96d571ca...c306a4f16b --mutant 'custom_components/heatpump_optimizer/coordinator.py:5368 LINE_REVERT' --cmd "env PYTHONPATH=tests/hastub python3 tests/features_model.py"` at `c306a4f16b`:

`PROOF custom_components/heatpump_optimizer/coordinator.py:5368 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

`mutant_run.py --diff 0a96d571ca...c306a4f16b --cmd "env PYTHONPATH=tests/hastub python3 tests/features_model.py"` draws 14 mutants on the payment's lines (`--list`: 6 `LINE_REVERT`, 2 `GUARD_OFF`, 2 `RETURN_DEL`, 1 `CALL_DEL`, 3 `STMT_DEL`, in `coordinator.py` and `flow_meter.py`) and exits 0 printing no `SURVIVED` line. The moved statement is `flow_meter.py:334`, the return of `cop_sample_for`; its `RETURN_DEL` is among the 14. The killing check runs green under each kernel CI draws: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

The four heads carry their own proofs in #4175, #4179, #4173 and #4155. The round's vacuous probe (`vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)`, proto/vacuous-probe) at `c306a4f16b` prints rule A 0, B 0 and 37 line reverts under rule C: each is a one-for-one production line this branch changed, restored to its base text. Each was re-run at `c306a4f16b` as a `mutant_run.py --spec` entry written by the probe's `--spec-out`, in three runs, each printing `SURVIVED NULL` first (the unmutated tree green under the command), then one `KILLED` per mutant, 37 of 37 (the third command ran as two spec files, 19 and then 11 mutants, because the first run was stopped by this host's 30-minute background limit; each part printed its own `SURVIVED NULL`):

Re-taken at `67a42787fbed0729e0ebd661b29c71c0b41e1436`: main's merge in `abebc0dd` moved `coordinator.py` lines, so `vacuous_probe.py --repo . --head HEAD --base 975a8ee04d --spec-out spec.json` re-wrote the 37 line reverts, and `python3 tools/audit/seat/mutant_run.py --spec <that file's rows per --cmd below> --cmd <below>` printed `SURVIVED NULL` (the unmutated control, green) and then `KILLED` for each of the 37 (3, 4 and 30 under the three commands below). The line numbers below are this head's.

Re-taken at `fa39494fee6c46fb11a1d0b9b7e86a37547c370c` (the merge of origin/main b35557330c): `vacuous_probe.py --repo . --head HEAD --base b35557330c --spec-out spec.json` wrote the 37 line reverts, and `python3 tools/audit/seat/mutant_run.py --spec <that file's rows per --cmd below> --cmd <below>` printed `SURVIVED NULL` (the unmutated control, green) and then `KILLED` for each of the 37 (3 by `tests/config_flow_steps.py`, 4 by `tests/features_plan.py`, 30 by the three-script command). With this list the probe prints `VACUOUS-PROBE: PASS ... rule A 0, B 0, C 0 (37 line revert(s), 0 hand-owed)`.

`--cmd "env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py"` (config_flow.py):
- config_flow.py:1937 LINE_REVERT: killed by `tests/config_flow_steps.py`
- config_flow.py:1938 LINE_REVERT: killed by `tests/config_flow_steps.py`
- config_flow.py:3535 LINE_REVERT: killed by `tests/config_flow_steps.py`

`--cmd "env PYTHONPATH=tests/hastub python3 tests/features_plan.py"` (optimizer.py):
- optimizer.py:2602 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:4131 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:4140 LINE_REVERT: killed by `tests/features_plan.py`
- optimizer.py:5301 LINE_REVERT: killed by `tests/features_plan.py`

`--cmd "sh -c 'PYTHONPATH=tests/hastub python3 tests/features_inputs.py && PYTHONPATH=tests/hastub python3 tests/features_actuation.py && PYTHONPATH=tests/hastub python3 tests/features_model.py'"` (the other production files):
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
- coordinator.py:9210 LINE_REVERT: killed by `tests/features_inputs.py, features_actuation.py or features_model.py`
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

Nine of those kills are the tree no longer agreeing with itself, not a behavioural pin: three signatures whose revert restores a renamed parameter (`coordinator.py:9212`, `flow_meter.py:338`, `heat_energy.py:479`), one whose revert drops the `meter` and `power_kw` parameters the coordinator passes (`flow_meter.py:359`), one whose revert takes the main merge's `house_meter_refusal` call apart (`config_flow.py:3535`), and the payment's four coordinator lines (`coordinator.py:5368`, `:5369`, `:5402`, `:5404`), whose base text names `install` or `measured`, which the head no longer binds. The payment's behavioural pins are the 14 drawn mutants above.

`python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py` printed `PIN KILLED: 3 pinned, 10 left unpinned (10 survived, 0 not started for the budget, 0 exclusive tails cut, 0 timed out, 0 skipped)`; the 3 are the payment's sites, and the 10 are sites of the four heads, driven here by that one script alone; see `## Friction`.

## Null control

At `fa39494fee6c46fb11a1d0b9b7e86a37547c370c`, the merge of origin/main b35557330c adds no code of this branch's own: `git diff 3b4adefa17 HEAD` is main's commits since cb2072352a plus the two resolutions under `## Head`. Main's own tests at the merged tree are the `tests/plants.py` closure scripts listed under `## Head` (main's #4167 `_hp_*` spans live in `tests/features_plan.py`), green beside this branch's.

`git diff cb2072352a HEAD` is the four heads' own diffs, the resolutions listed above and the payment. The payment changes no behaviour: `tests/features_model.py`, `tests/features_inputs.py` and `tests/features_actuation.py` pass at `0a96d571ca` (181, 61 and 134 checks) and at `3b4adefa1712f5cef91b4344d21dc185c9695ef9` (182, 61 and 134), the one added check being the payment's own; `tests/config_flow_steps.py` reads `ALL 785 checks PASSED` at `0a96d571ca`, and the payment touches no file it reads. The `config_flow` fixture recorded at the merge is byte-identical to the text merge of both sides' recordings. Every other fixture is the merge of fixtures that each head left untouched.

D12 axes the payment reaches (owner order 2026-12-04): the COP sensor and the heat meter, each present or absent. The added check in `tests/features_model.py` drives `flow_meter.cop_sample_for` over those rows: a sensor with a COP read and no heat is a measured sample; a sensor with a heat reading and no COP refuses (the heat does not stand in); a heat meter with a heat reading is a measured sample; a heat meter handed a COP and no heat refuses (the COP does not stand in); an install with neither slot is the inference, the null row, as before the move. The hot-water curve passes through `cop_sample_for` unchanged to `InstallCapability.cop_sample`, whose `dhw` rows #4175's span already drives through `_fold_cop_evidence`.

## Figures

At `82c25cecb6`, each with `PYTHONPATH=tests/hastub`, the scripts `python3 tests/closure.py select --diff HEAD~1` names for this commit:
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED` (at `07adc98656`: `8 CARD CHECK(S) FAILED`).
- `python3 tests/entities.py`: `ALL 3073 ENTITY CHECKS PASSED`.
- `python3 tests/features.py`: `ALL 6489 FEATURE CHECKS PASSED`.
- `python3 tests/doc_claims.py`: `ALL 473 checks PASSED`.
- `python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- `python3 tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED`.
- `python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `node tests/card_drift.mjs`: `card_drift: identical in all 50 states`.
- `tests/plan_view.py` rc=0 (writes the payload `card.mjs` reads).
- `vacuous_probe.py --head HEAD --base 86376ab448`: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (37 line revert(s), 0 hand-owed)`.

## Raise justification

Rows of `tests/structure_budgets.json` against the merge base b35557330c (the committed file at `fa39494fee6c46fb11a1d0b9b7e86a37547c370c` against `git show b35557330c:tests/structure_budgets.json`; `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED` at `fa39494fee6c46fb11a1d0b9b7e86a37547c370c`, each moved row at measured == budget). The deltas are the ones the previous head `3b4adefa17` carried against its base cb2072352a (+2, +35, -99): the ledger driver summed both sides' deltas and the merge raised nothing.

- `class_excess_loc` 16985 -> 16886 (down 99)
- `max_class_loc` 7584 -> 7586 (up 2)
- `module_excess_loc` 21559 -> 21594 (up 35)
- every other row is unchanged

The two raised rows are #4175's COP-source feature surface: against its own base, `max_class_loc` +10 and `module_excess_loc` +45. They are net of the decreases recorded by the other three:

- #4179: `class_excess_loc` and `module_excess_loc` down.
- #4173: the standby-cooling learner split out as `dhw_learning.StandbyCooling`, so `class_excess_loc` goes down.
- #4155: `class_excess_loc`, `max_class_loc` and `module_excess_loc` down.

Payments tried: (1)-(8) under #4175, of which (1)-(6) were taken; (9), taken in this pull request's `c306a4f16b`; (10) and (11), not taken. Each is described below.

- (1)-(8): the eight payments listed under `## Raise justification` in #4175's body, (1)-(6) taken and (7)-(8) not taken, with the reason given there for each. #4179, #4173 and #4155 raise no row against their own bases.
- (9), taken in `c306a4f16b`: `_fold_cop_evidence` probed the install itself (`install = probe_install(...)`, the one statement `coord_footprint` charged: that method reads 26 -> 27 logic statements against main by `tools/audit/archscore/metrics/footprint.py`'s `logic_stmts`, and no other coordinator function moves) to choose the COP sensor's reading over the heat reading and to name which refusal a missing one earns. The choice moves to `flow_meter.cop_sample_for`, beside `cop_evidence`, which folds by the same precedence, so the reading judged and the reading folded have one owner; the coordinator keeps the refusal codes and the fold and no longer probes the install on this path. `flow_meter.py` is under the module cap, so the new function costs no budget row, and the coordinator loses one line: `class_excess_loc`, `max_class_loc` and `module_excess_loc` each fall by 1 and are re-recorded, the rows named in the commit message. Architecture score: dS +0.0000 NULL at `3b4adefa1712f5cef91b4344d21dc185c9695ef9` (from -0.0006 WORSENS at `0a96d571ca`, the merge alone).
- (10), not taken: binding the hubs first (`ctx = _ctx_of(self)`, then `install = probe_install(ctx._config)`) reads as two delegations, which `footprint.py` does not count, so it would also read 2478. It moves no decision out of the coordinator and changes the spelling alone, so it pays the score without improving the code.
- (11), not taken: a re-wrap of the coordinator's lines would pay a line count without improving the code, which #4175's body also rules out.

The remaining `max_class_loc` +2 and `module_excess_loc` +35 are #4175's feature lines in the coordinator class after (1)-(9); no further move was found that the score does not read as worse and that leaves the code sounder.

Raised under mandate 6893738184 (scope all, until 2026-12-15T12:00Z).

Architecture score: dS +0.0000 NULL, from `python3 -I tools/audit/archscore/score.py --diff b35557330c0567cb26266b2c537c520adde32d4e HEAD` at `fa39494fee6c46fb11a1d0b9b7e86a37547c370c` (the merged head; the same command at `3b4adefa1712f5cef91b4344d21dc185c9695ef9` against cb2072352a also printed NULL). The same command at `0a96d571ca`, before the payment, printed `Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2478->2479)`.

## Architecture score

At `67c89d5a2a7ebc745b023ac1863167f2a692bd0a`, `python3 -I tools/audit/archscore/score.py --diff e6591256e96d350973bd435bed1cd99465754a54 HEAD` prints `Architecture score: dS +0.0000 NULL`. At `b6c86f3abb085df16efcae96733aa66a9817e3f0`, `python3 -I tools/audit/archscore/score.py --diff 9fcab2c0e8157314b64b189c7b084859d300a86b HEAD` prints `Architecture score: dS +0.0000 NULL`. Earlier: At `47a7a4e9fa9c19ee4b6e7c5d56ca0994e4ad34a9` (the merge; `fa2217c467` on top changes only three translation files), `python3 -I tools/audit/archscore/score.py --diff faedc1c7cf8d660f5900faee71f22c4015e18f80 HEAD` prints `Architecture score: dS +0.0000 NULL`. Earlier: n/a: no metric rises at `fa39494fee6c46fb11a1d0b9b7e86a37547c370c` against b35557330c (`score.py --diff` prints `dS +0.0000 NULL`), so the `coord_footprint` payment survives the merge.

## Red checks

Red at `07adc986561633adb489f05f9e8e0bf20941d422`, in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints:

- `tests / fast (3.14)` (shard 4/4, job 149946680721): `node tests/card.mjs` failed key-for-key (`fi: missing health.input_heat_pump_cop_entity; fi: missing health.cop_reason_sensor; ...`, the same for nb and da), its null control, UX-HEALTH A (`heat_pump_cop_entity: card "undefined" vs "Lämpöpumpun COP-anturi"`, and nb, da) and UX-HEALTH E. Cause: the branch carries #4175's COP-source card keys in en, sv and de, and main's v10.3.1 added the fi, nb and da card dictionaries without them; the `b75b061dd7` main merge combined the two without a textual conflict. Repaired in `82c25cecb6` (`## Head`). Cheaper detector: `node tests/card.mjs`, which runs in seconds and is in prepr's scoped code lane; it was not run on the merged tree `b75b061dd7` before that head was pushed, which the red itself shows.
- `budget-raise-gate / budget-raise-gate`: the expected red; the head raises the two rows under `## Raise justification` and the gate clears on an approving review at the head under mandate 6893738184. No budget row moves in `82c25cecb6`.
- `gate`: the roll-up of the reds above, clearing with them.

`tests / nightly-status` is outside the owed set.

Earlier heads, as this body answered them:

Predicted red at `67c89d5a2a7ebc745b023ac1863167f2a692bd0a`, in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints:

- `budget-raise-gate / budget-raise-gate`: the expected red. Against origin/main `e6591256e9`, this head raises the same two rows (`max_class_loc` +2, `module_excess_loc` +35; see `## Raise justification`). The gate stays red until an approving review is posted at the head under mandate 6893738184. This is not a defect. No cheaper detector exists: the gate's offline half already runs in `prepr.sh`.
- `gate`: the roll-up of the red above, clearing with it.

The features-freeze red predicted for `b6c86f3abb` below is cured at this head by main's #4238: `tests/entities.py` reads `ALL 3073 ENTITY CHECKS PASSED`.

Predicted reds at earlier heads, as this body answered them:

Predicted red at `b6c86f3abb085df16efcae96733aa66a9817e3f0`, in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints:

- `budget-raise-gate / budget-raise-gate`: the expected red. Against origin/main `9fcab2c0e8`, this head raises the same two rows (`max_class_loc` +2, `module_excess_loc` +35; see `## Raise justification`). The gate stays red until an approving review is posted at the head under mandate 6893738184. This is not a defect. No cheaper detector exists: the gate's offline half already runs in `prepr.sh`.
- `tests / fast` (through `tests/entities.py`), inherited from main: `4 of 3073 ENTITY CHECKS FAILED`. All four are the `tests/features.py` freeze (`lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records`) and the three null controls that quote that refusal. Origin/main `9fcab2c0e8` carries the same 106245-line file against the same 106244 budget, and this branch changes `tests/features.py` only by 41 insertions and 41 deletions (`git diff origin/main HEAD --stat -- tests/features.py`). Hotfix #4238 fixes it on main. This pull request does not pay main's line.
- `gate`: the roll-up of the reds above, clearing with them.

Reds at earlier heads, as the previous body answered them:

Red at the previous head `44af6f9a4e6cf2e303d5b2633dae28f788ab5532`, in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (check runs read 2026-12-10; the rest were queued at read time, so no other conclusion is named):

- `budget-raise-gate / budget-raise-gate` (check run 149605864170): the expected red. This pull request raises two rows of `tests/structure_budgets.json` (see `## Raise justification`), and the gate stays red until an approving review is posted at the head under mandate 6893738184. This is not a defect. No cheaper detector exists: the gate's offline half already runs in `prepr.sh`.
- `gate`: the roll-up of the red above, clearing with it.

Head `a7368cd3685fb52013eee77ef55b9cb00c60b48d` has no check runs of its own until pushed to the pull request; it raises the same two rows against `faedc1c7cf`, so `budget-raise-gate` and `gate` are expected red there until the approving review at that head.

Predicted red at `a7368cd3685fb52013eee77ef55b9cb00c60b48d` (as at `fa2217c467`), inherited from main and not this branch's: `tests/entities.py` reads `4 of 3073 ENTITY CHECKS FAILED` here, all four the `tests/features.py` freeze (`lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records`) and the three null controls that quote that refusal. `python3 dev/audit/harnesses/features_freeze.py --check` in a detached checkout of origin/main `faedc1c7cf` prints the same refusal and `FEATURES FREEZE: REFUSED (1 refusal(s))`, and origin/main `fdb191b008` (read 2026-12-11) still records `lines` 106244 against a 106245-line file. This branch's `tests/features.py` has main's line count (`git diff origin/main HEAD --stat -- tests/features.py`: 41 insertions, 41 deletions, the four heads' signature updates). If CI reports it under `tests / fast`, it is main's red, cured by main; this pull request does not raise the freeze's `lines` or pay main's line. The other nine failures at the bare merge `47a7a4e9fa` (the da/fi/nb keys) are cured by `fa2217c467` (`## Head`).

Reds at earlier heads, as the previous body answered them:

Red at the previous head `abebc0dd5c180059bc2c8400feec026e7e49e9e1`, in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (check runs read 2026-12-10):

- `tests / mutation` (check run 149482623716): `MUTATION TABLE REFUSED -- survivor_triage or tests/mutation_survivors.json is malformed or unrouted`. Cause: #4130's routing rule (an accepted `gap` row names an `owner` and a `due`) reached this branch through the main merge in `abebc0dd`, and three of this branch's own `dhw_learning.py` gap rows carried neither. Repaired in `67a42787fb` by adding the two fields (see `## Head`); `python3 tests/mutation_table.py --routing` reads `0 gap unowned` there. Cheaper detector: `python3 tests/mutation_table.py --routing`, which runs in seconds and printed all six refusal lines at `abebc0dd`; a re-merge of main is the moment to run it.
- `budget-raise-gate / budget-raise-gate` (check run 149482623669): the expected red. This pull request raises two rows of `tests/structure_budgets.json` (see `## Raise justification`), and the gate stays red until an approving review is posted at the head under mandate 6893738184. This is not a defect.
- `tests / closures` (check run 149483989142, job 149483989142 of run 48638039367): not a failure at read time. It was `in_progress` at 21:28Z, in its `Re-record the closures` step since 20:47Z, with no conclusion, so no failure is named. This head's commit touches only three ledger rows under `tests/mutation_ledger/survivor_triage/`, which no closure recording reads. Cheaper detector: none to build, because the step has not failed; prepr's closures step is skipped here by the round's ruling (`## Friction`), and `closures-autofix` covers the pull request if the re-record finds an under-approximation.
- `gate`: the roll-up of the reds above, clearing with them.

`tests / nightly-status` (check run 149482623712) is red there too and is outside the owed set.

Reds at earlier heads, as the previous body answered them:

Red at the previous head `78ad8f4d40`, in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (check runs read 2026-12-10 ~18:20Z, re-read ~19:40Z with the same set: the pull request still reads `DIRTY` at `78ad8f4d40`):

- `budget-raise-gate / budget-raise-gate` (check runs 149223591957, 149118273325): the expected red. This pull request raises two rows of `tests/structure_budgets.json` (see `## Raise justification`), and the gate stays red until an approving review is posted at the head under mandate 6893738184. This is not a defect. No cheaper detector exists: the gate's offline half already runs in `prepr.sh`.
- `gate` (check runs 149223591554, 149222152105): the roll-up of the red above, clearing with it.

`tests / nightly-status` (check run 149118273539) is red there too and is outside the owed set. Heads `3b4adefa1712f5cef91b4344d21dc185c9695ef9` and `fa39494fee6c46fb11a1d0b9b7e86a37547c370c` have no check runs of their own until pushed to the pull request; `fa39494fee6c46fb11a1d0b9b7e86a37547c370c` raises the same two rows against b35557330c (`## Raise justification`), so `budget-raise-gate` and `gate` are expected red there until the approving review at that head.

Reds at earlier heads, as the previous body answered them:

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

- ci-autofix.md: cost: `python3 tests/mutation_table.py --pin-killed --base origin/main` was not re-run at `82c25cecb6`: the commit adds 15 lines to `www/heatpump-optimizer-card.js` and no `.py` line, so it draws no mutant; the four heads' unpinned sites stay with `mutation-autofix`. The 40-word sentence check on `tests/features_plan.py` is `tests/doc_claims.py`'s comment ratchet, run under `## Figures`. Carry: dismissed: no new site to pin at this head
- fixer-brief: contradiction: the per-PR task asks for `tools/audit/seat/remerge_main.sh`, which pushes the pull request's branch as the App, and the same brief forbids this seat every branch but its return refs. The merge was made in the clone with `git merge origin/main`, the `claimnotes` and ledger drivers installed, and nothing was pushed to the pull request. Carry: dismissed: the relay applies the handoff, and `## Head` describes the merge
- fixer-brief: contradiction: the per-PR task asks for the lower of each `tests/structure_budgets.json` cap. The lower caps sit below what the merged tree measures, because both sides' growth is in it, so the ledger driver's summed values are kept (`## Head`). Carry: dismissed: the summed values raise nothing past this branch's own recorded deltas
- ci-autofix.md: cost: `mutation_table.py --pin-killed --base origin/main` was not re-run at this head. The merge adds one test import line and no production line of this branch's own, and the six moved `LINE_REVERT`s were re-taken under `## Mutation proof` (all `KILLED`). Carry: dismissed: `mutation-autofix` pins killed sites on the pull request
- fixer-brief: cost: the first run of the test battery ran under a 30-minute background-watch limit, which killed it inside `tests/features.py`. It was re-run as a plain background job to completion, and only the completed runs are reported. Carry: dismissed: a local tooling limit, no repository change owed
- fixer-brief: contradiction: the standing terms ask for `mutation_table.py --pin-killed --base origin/main` and the `tests/features_plan.py` 40-word check before handoff, and the per-PR task limits this head's commit to the three routing-field additions; neither was run, since this head changes no production or test line. Carry: dismissed: the per-PR task's scope governs, and `mutation-autofix` pins killed sites on the pull request
- ci-autofix.md: cost: `mutation_table.py --pin-killed` was not re-run at the merged head `fa39494fee`: the merge adds no line of this branch's own, and each of the diff's 37 `LINE_REVERT`s was re-taken there under `## Mutation proof` (all `KILLED`); pins for the four heads' unpinned sites stay with `mutation-autofix`, as the previous head's run recorded. Carry: dismissed: no new site to pin at this head
- fixer-brief: contradiction: the per-PR task names `tools/audit/seat/remerge_main.sh` for the main merge, which pushes the pull request's branch as the App, and the same brief forbids this seat every branch but its return refs; the merge was made in the clone with the `claimnotes` and ledger drivers installed and nothing was pushed to the pull request. Carry: dismissed: the relay applies the handoff, and the merge is described under `## Head`
- ci-autofix.md: cost: `python3 tests/mutation_table.py --pin-killed --base origin/main` over every driver ran 90 minutes at the previous head with no pin written (the previous body's record), so it was run here with `--scripts tests/features_model.py` alone; the four heads' 10 unpinned sites that script does not kill are left to `mutation-autofix` and its full driver set. Carry: dismissed: `mutation-autofix` pins killed sites on the pull request
- prepr.sh: cost: run scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) by the round's ruling, so the closures step did not run here and `closures-autofix` covers the pull request. Carry: dismissed: the owner's ruling, triage s6-batch194 P616

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none




