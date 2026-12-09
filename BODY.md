R11-D12-curve-learner-surface (D12 survey pass 3, gap P3-G6, ref handoff-body/r11-d12-survey-p3 at 66fcb7282b64). The curve bias reaches the plant only through `heat_curve.publish`'s sinks: an ECL110 command topic (`ecl110_displace_set_topic`, `ecl110_command_topic`) or the curve entity (`heat_curve_displace_entity`). With none stored, `_track_curve_comfort` still learned, walked the bias down, published it as the coordinator's `heat_curve.bias_k`, and on a comfort miss logged from curve_learning.py that the bias had been applied and reset; nothing applied it.

The fix names the sinks once, `heat_curve.commanded` (heat_curve.py owns `publish`), and reads it at the three places the learner's surface is decided:

- `_track_curve_comfort`: the existing `curve_learning_enabled` guard also requires a sink, so no evidence is collected and no bias moves without one. The "applied; bias reset" log line is reached only from this method, so it now fires only where `publish` applies the bias.
- `_load_t4b_learners` (the store loader's and the snapshot restore's one parser): a stored curve bias is loaded only beside a sink. An install that learned a bias before this fix with no sink starts at 0, so the bias it never validated is not applied the first time a sink is added (a sink change is an options save, which reloads the entry through this loader).
- the options row `curve_learning_enabled` takes `when=heat_curve.commanded`: not offered without a sink.

docs/configuration.md's row for the option says when it is shown, in the form the page's other gated rows use ("Shown when ...").

Alternatives that lost: a separate guard plus a runtime reset in `_track_curve_comfort` (the first draft): +5 lines in the coordinator class, breaching `class_excess_loc`, `max_class_loc` and `module_excess_loc` at zero headroom; folding the check into the existing guard and the existing loader condition costs the class no line. A dormant notice on the option row instead of hiding it: the row would still be stored and read, and the hidden row is the pattern the table already uses for a gated row (`when=`). Rewording the log line: it is true wherever it can still fire, so no wording change is owed. The bias application in `async_publish_ecl110_command` is left as is: it feeds `publish`, which sends nothing without a sink.

## Setup matrix

D12 axes this change reaches: control surface, learning flag, room list (a learner input), and the stored learner state at both ends of its range. Every cell is one row of the check "the curve learner runs, keeps a stored bias and is offered only where a displace sink exists (R11-D12-curve-learner-surface)" in tests/features_model.py, which drives the real `_load_t4b_learners`, `_track_curve_comfort` and `config_flow._page_rows("learning_features", ...)`:

| curve surface | learning | room list | stored bias | tracked | bias after | row offered |
|---|---|---|---|---|---|---|
| none | on / off | absent / mapped | 0 / BIAS_MIN | no | 0 | no |
| ECL110 state topic only (a read, no sink) | on / off | absent / mapped | 0 / BIAS_MIN | no | 0 | no |
| ECL110 set topic | on | absent / mapped | 0 / BIAS_MIN | yes | stored | yes |
| ECL110 legacy command topic | on | absent / mapped | 0 / BIAS_MIN | yes | stored | yes |
| number offset entity | on | absent / mapped | 0 / BIAS_MIN | yes | stored | yes |
| input_number offset entity | on | absent / mapped | 0 / BIAS_MIN | yes | stored | yes |
| persistent (number entity, kind persistent) | on | absent / mapped | 0 / BIAS_MIN | yes | stored | yes |
| any of the five sinks above | off | absent / mapped | 0 / BIAS_MIN | no | stored | yes |

7 surfaces x 2 learning x 2 room lists x 2 stored biases = 56 cells, asserted as a count. The bias reaching the write with a sink present is pinned at the base already ("the published displace carries the learned bias" for ECL110 and "the learned curve bias reaches the entity: 3 with a -1 bias sends 2; with curve learning off, 3" for the entity, both tests/features.py) and re-measured by the finder's harness's `offset` arm below. Buffer, secondary heat, mixing valve, DHW, emitters, zones beyond the room list, cooling and the optional sensors other than the room list: not reached; the learner reads only the zone temperatures and the base comfort floor, and the gate reads only the three sink slots.

Enumeration (fixer.md step 8), `grep -n "curve_learning_enabled" custom_components/heatpump_optimizer/*.py` at the head, four lines, each dispositioned:

- const.py:1273 `CONF_CURVE_LEARNING_ENABLED` (the key's definition): no behaviour; its one form reader, the config_flow.py `learning_features` row (read by constant name, so the grep does not return it), is closed in this diff (`when=heat_curve.commanded`).
- entry_config.py:177 (the parse): no behaviour.
- coordinator.py:7446 `async_publish_ecl110_command` (the bias joins the displace): already guarded by route; its one sink is `heat_curve.publish`, which writes nothing without a sink, and the bias it adds is now 0 on a sinkless install (not learned, not loaded).
- coordinator.py:8977 `_track_curve_comfort`: closed in this diff.

The predicate's input domain (fixer.md step 8): the three sink slots, each alone, the read-only state topic alone, none, and the entity under both target kinds, are the matrix's surface axis; the hand mutants below remove each `or` arm and add the state topic, each killed.

## Head

`aa085086a20b40d2e1c02e1c41bdf5225e459285` adds one commit on `5e7be7114e00f63d9b90d4d9f99096c52e016ee5`: dev/audit/rounds/round4/D6/claims.json and claims.md regenerated by their generator, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`, run at this head. Claim C108's relative-link count moves from 106 to 107. The change comes from docs/setup.md's new `[heat-curve.md](heat-curve.md)` footnote link, which 38a83639cb added. No production line changes. Checks at this head, 2026-12-09T08:39Z, origin/main `11409a606b`, merge base `356e7dca8c`, with PYTHONPATH=tests/hastub:custom_components:tests: `python3 tests/harness_headers.py` reads `1 of 112 HARNESS HEADER CHECKS FAILED` at 5e7be7114e, with `FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]`. That is the same line as CI job 148043423837. The committed outputs at this head are the files that run wrote (sha1 `0fd9fd0d33d5caa3c2f1f1243f25b9d9d904fe05` claims.json, `4ac0e70d079144633e3e1f6fcd63737708401f93` claims.md). Control: the same generator at origin/main `11409a606b` leaves both files byte-identical (`git diff --quiet && echo MAIN-BYTE-IDENTICAL` printed `MAIN-BYTE-IDENTICAL`), so the red is INTRODUCED by this branch, not inherited. `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`. `python3 tests/closure.py select --diff 356e7dca8c` reads `MODE: SCOPED -- 30 script(s) run, 10 scoped out`.

`5e7be7114e00f63d9b90d4d9f99096c52e016ee5` merges the authored code head `38a83639cb9b8b621e4e11d3f8ca77eb613b4026`.

`38a83639cb9b8b621e4e11d3f8ca77eb613b4026` adds one commit on `0debd8897bbe76e4399025416863a14897670a6e`: the curve-learning option's gate `heat_curve.commanded` gets its own row in dev/audit/config/supported_installs.json (`curve-learning`, k1, owner coordinator.py), and docs/setup.md's generated supported-installs block is regenerated from `python3 -I tools/audit/enumerate.py d12-installs --markdown` (one new row, `needs heat-curve entity`, its note naming the ECL110 offset and legacy command topics as the other sinks; later footnotes renumbered). The row, not a `not_user_facing` entry, because the option is user-facing: it is shown or hidden by the install's curve surface. No production line changes. Checks at this head, PYTHONPATH=tests/hastub: `python3 tests/doc_claims.py` reads `ALL 460 checks PASSED` (at 0debd8897b: `2 of 460 checks FAILED`, `every options-field gate is a row's or a declared not-user-facing one  [commanded]` and its null control `a new gated field no row names is red`).

`0debd8897bbe76e4399025416863a14897670a6e` merges the authored code head `4e785428d945261a213cee82ffdd370781dd8b25` and then merges origin/main `356e7dca8c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`0debd8897bbe76e4399025416863a14897670a6e` re-keys 4 `## Unpinned sites` line(s) the main merge moved from `4e785428d945261a213cee82ffdd370781dd8b25`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/coordinator.py:4625 BOOLOP -> custom_components/heatpump_optimizer/coordinator.py:4626 BOOLOP; custom_components/heatpump_optimizer/coordinator.py:4625 GUARD_OFF -> custom_components/heatpump_optimizer/coordinator.py:4626 GUARD_OFF; custom_components/heatpump_optimizer/coordinator.py:8977 BOOLOP -> custom_components/heatpump_optimizer/coordinator.py:8971 BOOLOP; custom_components/heatpump_optimizer/coordinator.py:8977 GUARD_OFF -> custom_components/heatpump_optimizer/coordinator.py:8971 GUARD_OFF.

`4e785428d945261a213cee82ffdd370781dd8b25` merges origin/main `3deb75ef5484b98c6538d51ecb619c0946935181` (Merge #4119) into `326499c2bb71e76c2d8648d7f106c6fdb3953e77`, made because `git merge-tree --write-tree origin/main 326499c2bb` refused tests/features_model.py: both sides appended a block after the transport-reader check. Resolved as the union, this branch's curve-learner surface matrix first, then main's R11-MUTPIN-diagnosis section; every other path merged without conflict (the ledger driver took tests/closures.json). The diff the verdict read is unchanged: `git diff --name-only` of 0dca3ae40a..326499c2bb and of origin/main..HEAD list the same 21 paths, and their +/- lines hash identically on all 21 (null control: the same comparison printed `DIFFERS tests/features_model.py` for the first resolution commit 70cea3d, which carried one extra blank separator line, removed by 4e785428). Checks at the merge, 2026-12-07T06:19Z, PYTHONPATH=tests/hastub: `python3 tests/features_model.py` reads `ALL 73 FEATURE CHECKS (MODEL SEAM) PASSED`, with both merged blocks' checks `ok`; `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`; tests/golden/claimed_drift.txt differs from main only by this branch's config_flow claim, `claims-for` unchanged at `VERSION` 10.2.2.

`326499c2bb71e76c2d8648d7f106c6fdb3953e77` merges the authored code head `4c1f64d68c6587497554f04872c3a1f76238b9ba` and then merges origin/main `0dca3ae40a` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`4c1f64d68c6587497554f04872c3a1f76238b9ba` is this PR's head: a merge of origin/main `0dca3ae40a2b4215429fef610fdf3c5f73770c04` (the v10.2.2 stamp) into `a63de2526001a6d51536c5325f0f13acb98099a0` (the merge-verdicted `1a281ea9a487` plus the mutation-autofix pin commit), made because the PR read `DIRTY`: `git merge-tree --write-tree origin/main a63de252` refused tests/golden/claimed_drift.txt (CONFLICTING CLAIMS on config_flow: the stamp emptied the list, this branch carries its own config_flow claim). Resolved by claim-files.md: main's stamped file (`claims-for: 10.2.2`, list emptied) with only this branch's own config_flow claim re-declared, byte for byte as at a63de252; nothing inherited. Every other path merged without conflict (the ledger driver took tests/structure_budgets.json). The diff the verdict read is unchanged: `git diff --name-only` of merge-base..a63de252 and of origin/main..HEAD list the same 21 paths, and their +/- lines are identical on 20 of them; the one that differs is tests/golden/claimed_drift.txt, whose removed line (main's R11-D12-tank-ambient claim) the stamp already removed (null control: that comparison prints `DIFFERS <path>` for any path whose lines changed, and printed it for the claim file). Checks at the merge, 2026-12-07 UTC, PYTHONPATH=tests/hastub: `python3 tests/golden.py --only config_flow` reads `ALL 1 GOLDEN SCENARIOS UNCHANGED`; `python3 tests/env_drift.py --all` (baseline origin/main 0dca3ae40a, captured from scratch) reads `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)`, exit 0, with `CLAIMED config_flow: 1 leaves moved` (`learning_features.model.fields.curve_learning_enabled: present on one side only`), 36 scenarios `byte-identical to origin/main`, 19 `may-drift ... did not move here` (36+19+1=56: the claim excuses exactly this PR's config_flow leaf); `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`; the round's vacuous probe (`proto/vacuous-probe`, `--base` origin/main) reads `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.

`0e0afc8a9281a97c3fea853f8119d2c391198510`, merge base `4ef23b9b357b33eca3eb6579e20842faab287f6d` (origin/main, Merge #4131), gate and figures measured 2026-12-06 13:00Z to 2026-12-06T15:48Z.

## Mutation proof

Each probed with `python3 tools/audit/seat/mutant_run.py --probe --diff 4ef23b9b357b33eca3eb6579e20842faab287f6d...HEAD --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` at 54eb06c975 (production unchanged since):

- `PROOF custom_components/heatpump_optimizer/coordinator.py:8977 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (the learner's gate, reverted to `curve_learning_enabled` alone)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:4625 LINE_REVERT: ...` (the loader's condition, reverted), the same text
- `PROOF custom_components/heatpump_optimizer/config_flow.py:1959 LINE_REVERT: ...` (the row without `when=`)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:8977 GUARD_OFF: ...`, `PROOF custom_components/heatpump_optimizer/coordinator.py:4625 GUARD_OFF: ...`
- `PROOF custom_components/heatpump_optimizer/heat_curve.py:121 RETURN_DEL: ...`, `PROOF custom_components/heatpump_optimizer/heat_curve.py:120 STMT_DEL: ...`

Hand mutants (`--spec`, same command): `and` to `or` in each of the two guards (`load_boolop_or`, `track_boolop_or`), each `or` arm of `commanded` removed (`drop_set_topic`, `drop_command_topic`, `drop_entity`), the state topic added as a sink (`add_state_topic`), and `return True`: all seven `PROOF ... killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`.

With the fix reverted (a `git archive 4ef23b9b35` copy with the head's tests/features_model.py): `1 of 67 FEATURE CHECKS (MODEL SEAM) FAILED`, the matrix check, wrong in 16 cells, every sinkless cell (none and state topic only, x learning x room list x stored bias) and no sink cell.

Re-measured at `38a83639cb` after the main merge moved the two coordinator lines, with `--diff $(git merge-base origin/main HEAD)...HEAD`, same command:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:4626 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:8971 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

## Unpinned sites

`tools/pr/ci_predict.py`: 5 sites the diff adds with no ledger pin. Two replace lines whose `killed_by` pins named the old text (`_track_curve_comfort.GUARD_OFF.8cec65d2`, `_load_t4b_learners.GUARD_OFF.aac9118d`), read STALE PIN by the same predictor and deleted in this branch, since mutation-autofix never drops one:

- custom_components/heatpump_optimizer/coordinator.py:4626 BOOLOP: pinned by mutation-autofix; killed here by `load_boolop_or` (`## Mutation proof`)
- custom_components/heatpump_optimizer/coordinator.py:4626 GUARD_OFF: pinned by mutation-autofix (old pin aac9118d); killed here by the GUARD_OFF probe
- custom_components/heatpump_optimizer/coordinator.py:8971 BOOLOP: pinned by mutation-autofix; killed here by `track_boolop_or`
- custom_components/heatpump_optimizer/coordinator.py:8971 GUARD_OFF: pinned by mutation-autofix (old pin 8cec65d2); killed here by the GUARD_OFF probe
- custom_components/heatpump_optimizer/heat_curve.py:121 RETURN_DEL: pinned by mutation-autofix; killed here by the RETURN_DEL probe

## Null control

- Installs not setting the key: `curve_learning_enabled` defaults off, and the bias is published unchanged wherever a sink exists. Goldens: `GOLDEN_MODE=drift python3 tests/env_drift.py --all 4ef23b9b357b33eca3eb6579e20842faab287f6d` (the gate's run) reads every solve and coordinator fixture byte-identical to the merge base; the one fixture that moves is `config_flow` (float-free), whose config stores no sink: `config_flow.learning_features.model.fields.curve_learning_enabled: present on one side only`, removed at this head, claimed in tests/golden/claimed_drift.txt (main's inherited R11-D12-tank-ambient line replaced) and re-recorded with `golden.py --record --only config_flow`.
- The one behaviour that moves with the key unset: a sinkless install holding a stored curve bias from before (learned while the flag was on) now publishes `bias_k` 0 instead of it; the matrix's learning-off, sinkless, BIAS_MIN cells pin it. No fixture stores one.
- With a sink, the finder's harness's `offset` arm: `null_offset_applied_k=-1` at base and head; `--learning-off` gives `learned_unapplied_arms=0` and `null_offset_applied_k=0` at both.
- Existing learner tests that enabled curve learning on a sinkless fixture (tests/features.py `_c2c`, `_c2e`, `_c2f`, `_T2_CURVE_GATE_CFG`, `_t2_room_readers`, `_t2_nan_zones`, `_p8s_cc`, the T4b round trip `_cq4`, the factory-reset undo's `_FR_DATA`; tests/guard_pins.py `_lrn_curve`; tests/finite_boundary.py `_build_coord`, whose loader sweep round-trips the stored curve learner) now store `ecl110_displace_set_topic`, the configuration they model; each asserts what it asserted before. tests/config_flow_steps.py's render seed stores the same topic so the gated row renders in "every field every page renders is a registry row for that page".

## Figures

At `0e0afc8a9281a97c3fea853f8119d2c391198510`, PYTHONPATH=tests/hastub, this host (x86_64, OPENBLAS_CORETYPE Haswell):

- finder's harness, committed byte for byte from 66fcb7282b64's BODY.md Appendix A as dev/audit/rounds/round11/D12-survey-p3/curve_learner_no_surface.py (sha1 acd49e7a04a0ef0fa98db2efe4a4faa0f5742dd6): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/curve_learner_no_surface.py`
  - at 4ef23b9b357b (merge base): `RESULT learned_unapplied_arms=2`, `RESULT null_offset_applied_k=-1` (cells nosurf and nosurf_rooms `bias_k=-1.4 applied_k=0.0`, offset `bias_k=-1.4 applied_k=-1`)
  - at the head: `RESULT learned_unapplied_arms=0`, `RESULT null_offset_applied_k=-1` (nosurf and nosurf_rooms `bias_k=0.0`, offset `bias_k=-1.4 applied_k=-1`)
  - `--learning-off`, both ends: `learned_unapplied_arms=0`, `null_offset_applied_k=0`
- tests/features_model.py: `ALL 67 FEATURE CHECKS (MODEL SEAM) PASSED` (66 at the merge base): `PYTHONPATH=tests/hastub python3 tests/features_model.py`; under every kernel CI draws: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`
- matrix cells: 56, the product of the four axes' sizes (7 x 2 x 2 x 2), asserted by the check as a count; at the merge base 16 wrong, all sinkless
- structure: `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`; the first draft read class_excess_loc, max_class_loc and module_excess_loc +5 each, paid by folding the check into the existing guard and loader condition (no raise)
- Architecture score: `python3 tools/audit/archscore/score.py --diff 4ef23b9b357b33eca3eb6579e20842faab287f6d HEAD` reads `Architecture score: dS +0.0000 NULL` (the first draft read `coord_footprint 2473->2476`, WORSENS)
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; the matrix section homes to the model seam (curve_learning, with config_flow as surface, ties to model by ORDER); tests/features.py's line count is unchanged from the merge base (the edits there are 1:1)
- scope: `python3 tests/closure.py select --diff 4ef23b9b357b33eca3eb6579e20842faab287f6d` reads `MODE: SCOPED -- 30 script(s) run, 10 scoped out`; run at this head as `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=4ef23b9b357b33eca3eb6579e20842faab287f6d PYTHONPATH=tests/hastub ./tests/run.sh`: `32 TEST SCRIPT(S) PASSED; 9 SCOPED OUT AND NOT RUN`, exit 0 (tests/features.py `ALL 6460 FEATURE CHECKS PASSED`, tests/entities.py `ALL 2896 ENTITY CHECKS PASSED`, tests/env_drift.py `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)` among them)
- closures: the new harness joins tests/harness_headers.py's recorded closure (`tests/derive_closures.sh --single tests/harness_headers.py`, Linux), since that script's discovery opens `dev/audit/rounds/round*/D*/*.py`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 4ef23b9b357b33eca3eb6579e20842faab287f6d`: `claims hygiene: 4ef23b9b357b33eca3eb6579e20842faab287f6d ok`

## Red checks

- `tests / fast (3.14, 3/4)` (at 5e7be7114e, job 148043423837): `FAILED python3 tests/harness_headers.py`, with `FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]`.
  - Cause: 38a83639cb regenerated docs/setup.md and added one relative link. The round-4 D6 claims harness counts those links (C108, 106 -> 107), and its committed output was not regenerated.
  - Introduced: at origin/main the generator leaves its output byte-identical (`## Head`).
  - Fixed at aa085086a2 by committing the generator's output.
  - Process state (c): the claims harness runs only inside tests/harness_headers.py, about 119 s alone on the box in CI. That script joins the scope only through its tests/closures.json entry, not through a docs/*.md change. Its closure records the harness files, not the docs they read.
  - Cheaper detector: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py && git diff --quiet dev/audit/rounds/round4/D6/` takes about 10 s locally. None built here. A docs-touching diff that reaches the claims harness is a closure-recording question for tests/closures.json, and the gate's next re-derivation owns it. Carry: dismissed: one occurrence, and CI caught it at no cost to main; the cost test needs a measured recurrence rate before building
- `tests / replay` (at 5e7be7114e, job 148043423872): `FAIL synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.1 over its budget 2.084]`. This is runner noise, not this diff's cost. No budget is changed.
  - Mechanism: the diff's only per-cycle code is `heat_curve.commanded`, the second operand of the `and` in `_track_curve_comfort` and `_load_t4b_learners`. `synthetic-dhw-only.json` never evaluates it. An in-process `tests/replay.py --one tests/replay/synthetic-dhw-only.json` run at the head counted `COMMANDED_CALLS=0`. The same run counted `TRACK_CURVE_COMFORT_CALLS=48`, one per cycle of the case's 48, which shows the counter instruments a live path.
  - A/B, `python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json`, 5 alternating runs each on this host:
    - head 5e7be7114e: mean `cpu_ratio` 2.5651 [2.6095 2.5289 2.4197 2.6781 2.5891]
    - merge base 356e7dca8c: mean 2.5127 [2.5235 2.4057 2.6241 2.4896 2.5205]
    - The difference of 0.052 is smaller than either arm's own range (0.26 head, 0.22 base). The ranges overlap: the head's minimum is below the base's maximum.
  - CI's 2.1003 is 0.8% over the 2.084 budget. A re-run of the lane at this head is the authority. Not owed an answer: `merge_train.py owed-reds` does not list it.
- `gate`: the aggregate of the two above. It clears with them.
- `tests / nightly-status`: main's nightly slow-lane red, owned by #4183. Nothing in this diff reaches it.
- `tests / mutation`: this head adds no production line. The pins for the five sites under `## Unpinned sites` landed with mutation-autofix (`tests/mutation_ledger/` entries in the diff).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



