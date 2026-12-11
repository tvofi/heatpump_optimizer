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

`21a54f5d32de8c1cfa5cf66aa067851b260a9ba8` commits the round-4 D6 register regenerated over `10673f3200efc7890795de2ed6a10fdf2b010f75` (the merge-main bot's merge of main `d1adf2a413` into the reviewed head `716a96c053`), answering verdict f94697dd (`blocked 716a96c0 test-red`). It touches only dev/audit/rounds/round4/D6/claims.json and claims.md; no main merge. The merges 716a96c053 and 10673f3200 resolved the register to main's text, C108 `every relative link resolves (111 links)`, and this PR's docs/setup.md adds `[heat-curve.md](heat-curve.md)`, so the tree holds 112. Regenerated by the register's own harness, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`, which rewrites only the C108 row and its JSON record (111 -> 112), no hand edit. Measured 2026-12-11 UTC, PYTHONPATH=tests/hastub, this host (x86_64, OPENBLAS_CORETYPE Haswell):

- `python3 tests/harness_headers.py` at `10673f3200`: `FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]`, `1 of 112 HARNESS HEADER CHECKS FAILED`, rc 1.
- the same at `21a54f5d32`: `ALL 112 HARNESS HEADER CHECKS PASSED`, rc 0.
- null control, the same at origin/main `d1adf2a413` (detached worktree): `ALL 112 HARNESS HEADER CHECKS PASSED`, rc 0. Main is green on it, so the red was this branch's, not inherited.
- `python3 tests/closure.py select --diff 10673f3200`: `MODE: SCOPED -- 4 script(s) run, 37 scoped out` (entities.py, harness_headers.py, plan_view.py, card_drift.mjs); results at this head: harness_headers.py as above; plan_view.py `plan reason codes, price provenance and slot energy OK` rc 0; card_drift.mjs `card_drift: identical in all 50 states` rc 0; entities.py `4 of 3073 ENTITY CHECKS FAILED` rc 1, all four the features freeze (`tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records` and the three null controls that read it), main's own red (see `## Red checks`).

`300341d255b38a87535602820d2c3d317a593975` merges the authored code head `b6de46da1c638bfea1fb46b99b49ed9a58a843f7`.

`b6de46da1c638bfea1fb46b99b49ed9a58a843f7` merges main `b35557330c0567cb26266b2c537c520adde32d4e` (#4201 and the v10.3.0 stamp) into the previous handoff `d68262b282d351f30ce1bc3132a4b4a99818098d`. It was made because `git merge-tree --write-tree origin/main d68262b2` refused tests/golden/claimed_drift.txt: the claimnotes driver read `CONFLICTING CLAIMS: both sides rewrote the same scenario's claims` on `config_flow`. The v10.3.0 stamp emptied main's list (`# claims-for: 10.3.0`). This branch's side still held three lines: `coord_all_features` (R11-OWNER-WOOD-COST-SAVING), `config_flow` (R11-OWNER-FLOW-METER-HEAT-P2) and its own `config_flow` (R11-D12-curve-learner-surface). The first two describe #4201 and the flow-meter PR, both now in main's v10.3.0 fixtures, so they are not this branch's diff. Resolution (claim-files.md): main's file byte for byte, plus this branch's one `config_flow # R11-D12-curve-learner-surface: ...` line, byte for byte as at d68262b2. `claims-for: 10.3.0` equals `VERSION` at the merged tree. No fixture is both claimed and may-drift. tests/golden/card_claimed_drift.txt merged without conflict and equals origin/main's. Every other path merged with the drivers on: the ledger driver took tests/closures.json, and tools/merge/d6_register.py took dev/audit/rounds/round4/D6/claims.json and claims.md.

The PR's own diff is unchanged. `git diff --name-only b35557330c..b6de46da` and `2ebc53eb34..d68262b2` list the same 26 paths, and their +/- lines are identical on all 26. Null control: the same comparison of `b35557330c..b6de46da` against `2ebc53eb34..b35557330c` differs on 25 of the 26. The reviewed code is unchanged. Measured at this head against origin/main `b35557330c`, 2026-12-10 UTC, PYTHONPATH=tests/hastub, this host (x86_64, OPENBLAS_CORETYPE Haswell):

- `python3 tests/env_drift.py --all`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0. One fixture moves: `CLAIMED config_flow: 1 leaves moved`, `config_flow.learning_features.model.fields.curve_learning_enabled: present on one side only`. `git diff origin/main -- tests/golden/` shows only that 6-line removal from config_flow.json and the one claim line.
- `python3 tests/env_drift.py --claims-only b35557330c0567cb26266b2c537c520adde32d4e`: `claims hygiene: b35557330c0567cb26266b2c537c520adde32d4e ok`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh`: `MODE: SCOPED -- 31 script(s) run, 10 scoped out`, ending `1 TEST SCRIPT(S) FAILED`, rc 1. The one failure is `FAILED python3 tests/golden.py (126s)`, and run.sh kept no output from it. Run alone right after the gate, `PYTHONPATH=tests/hastub python3 tests/golden.py` reads `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0. That is the same pattern the previous head's gate recorded below. tests/doc_claims.py passed in the gate.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (`0 new unpinned site(s) against b35557330c`), rc 0
- `git merge-tree --write-tree origin/main HEAD`: no conflict

`d68262b282d351f30ce1bc3132a4b4a99818098d` merges main `2ebc53eb34cc58fa336d21eba1bacce5fcd34176` into the previous head `04c503e16b1070a70ddf3be95c398844a4440849`. It was made because GitHub read the pull request `DIRTY` on tests/golden/claimed_drift.txt. There the claimnotes driver refused the `config_flow` scenario, which both sides rewrote: main's R11-OWNER-FLOW-METER-HEAT-P2 line and this branch's R11-D12-curve-learner-surface line. The conflict was resolved by keeping both lines, main's first. A scenario may carry several claim lines (`env_drift.py` `parse_claim_map`, #1255), and each line excuses its own side's diff: main's ADDED meter fields, and this branch's REMOVED `curve_learning_enabled`. Every other path, tests/golden/config_flow.json included, merged with no conflict. The merge touches no other file, so the reviewed code is unchanged and verdict d2ebe16d carries. Measured at this head, against origin/main `2ebc53eb34`, 2026-12-10 UTC:

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, rc 0
- `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh`: `MODE: SCOPED -- 31 script(s) run, 10 scoped out`; 30 passed and `tests/golden.py` FAILED (161 s), rc 1. That run overlapped a concurrent `golden.py --only config_flow` of mine in the same worktree. Re-run alone, `PYTHONPATH=tests/hastub python3 tests/golden.py` reads `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0. `--only config_flow` reads `ALL 1 GOLDEN SCENARIOS UNCHANGED`
- `git merge-tree --write-tree origin/main HEAD`: no conflict

`04c503e16b1070a70ddf3be95c398844a4440849` merges main `6ece58f` into the previous head: an automatic merge by the orchestrator, no resolution (the head's instrument-self-tests red is inherited from main before #4209 (d30c3c1c)). The reviewed code is unchanged.

`d2ebe16d24bd12a43215b88bfabbbd56d115c571` merges main `12c3eaa` into the previous head: an automatic merge by the orchestrator, no resolution (its only reds are inherited from a merge base before #4209/#4210, which cure them on main). The reviewed code is unchanged.

`cecab48c2c79e1e3b3e3e050dd0971d654f09826` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`584e34c64c4eb6a5b3c8804c1290107457e77722` merges the authored code head `b7e372b97f5259cb083611b4caa7e1550a1a91c1`.

`b7e372b97f5259cb083611b4caa7e1550a1a91c1` re-keys 4 `Re-measured at this head (the main merge moved the two coordinator lines again), `--diff $(git merge-base origin/main HEAD)...HEAD`, same command:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:4661 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:8995 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:4661 GUARD_OFF: ...`, `PROOF custom_components/heatpump_optimizer/coordinator.py:8995 GUARD_OFF: ...`, the same text
- Re-keyed at `04c503e16b1070a70ddf3be95c398844a4440849`: main merge 04c503e16b moved the two guards from 4656 to 4661 and from 8991 to 8995 (same text and kind). The line reverts at coordinator.py:4661 and coordinator.py:8995 are both killed at this head: each reads `1 of 93 FEATURE CHECKS (MODEL SEAM) FAILED` in tests/features_model.py (fix review verdict d08de730, ev/line_revert_spec.json); unreverted, the head reads `ALL 93 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `config_flow.py:1658 STMT_DEL`, which `--list` now draws: `ADVISORY ... rule C: the mutant edits no line the diff added, so its kill pins a neighbour` (the `_OPTION_FIELDS` header, untouched by this diff)

## Unpinned sites` line(s) the main merge moved from `623b1babf0b814532c2f73d9cfdf2c826333bb0c`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/coordinator.py:4626 BOOLOP -> custom_components/heatpump_optimizer/coordinator.py:4656 BOOLOP; custom_components/heatpump_optimizer/coordinator.py:4626 GUARD_OFF -> custom_components/heatpump_optimizer/coordinator.py:4656 GUARD_OFF; custom_components/heatpump_optimizer/coordinator.py:8971 BOOLOP -> custom_components/heatpump_optimizer/coordinator.py:8991 BOOLOP; custom_components/heatpump_optimizer/coordinator.py:8971 GUARD_OFF -> custom_components/heatpump_optimizer/coordinator.py:8991 GUARD_OFF.

`0c0e8e7f70d4ce05d5054d7046608dd60fee7b06` merges origin/main `44bcd608243a2333aecde2f6be61460c67f2bc58` into this PR's previous head `623b1babf0b814532c2f73d9cfdf2c826333bb0c`, made because `git merge-tree --write-tree origin/main 623b1bab` refused tests/golden/claimed_drift.txt with the claimnotes driver's `CONFLICTING CLAIMS: both sides changed claims under different 'claims-for:' stamps (base 10.2.2, this branch 10.2.5, incoming 10.2.2)` (main's side at 10.2.5 after the v10.2.5 stamp and #4196's five claims; this branch's at 10.2.2 with its config_flow claim). Every other path merged with the drivers on (the ledger driver took tests/closures.json; tools/merge/d6_register.py took dev/audit/rounds/round4/D6/claims.json and claims.md).

Resolution of tests/golden/claimed_drift.txt, line by line: main's file byte for byte (header, `# claims-for: 10.2.5` equal to origin/main's `VERSION`, the v10.2.5 note, the R11-SEAM-product-text comment and its five claims `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_two_zone`, every may-drift entry and history comment), plus one line inserted directly after `coord_two_zone`: this branch's own `config_flow # R11-D12-curve-learner-surface: ...` claim, byte for byte as at 623b1bab. Nothing inherited from 10.2.2 is kept. tests/golden/card_claimed_drift.txt merged without conflict and equals origin/main's file (this branch claims no card state).

The delta a reviewer reads, `git diff 623b1babf0b8...0c0e8e7f70d4`: main's commits plus that one resolution. The PR's own diff is unchanged: `git diff --name-only` of 356e7dca8c..623b1bab and of origin/main..0c0e8e7f70 list the same 25 paths, and their +/- lines are identical on all 25, claimed_drift.txt included (null control: the same comparison of 356e7dca8c..623b1bab against 356e7dca8c..origin/main prints a difference on 24 of the 25).

Semantic conflicts the merge left, which no merge driver sees (both found by the scoped gate at `0c0e8e7f70`, both repaired in test code only; no production line changes since 623b1bab):
- origin/main's R11-D12-no-indoor-learners fixtures enable `curve_learning_enabled` on an install with no displace sink: tests/features_model.py `_nl_coord` (`1 of 93 FEATURE CHECKS (MODEL SEAM) FAILED`, the D12 matrix reading `curve: False` on every learning row) and tests/features_inputs.py's `_nh_c` (`1 of 49 FEATURE CHECKS (inputs) FAILED`, R11-D12-no-indoor-house reading None for each margin). This branch gates the curve learner on `heat_curve.commanded`, so each fixture now stores `ecl110_displace_set_topic`, the configuration it models, as this branch already does for its other learner fixtures (`## Null control`); each asserts what it did on main. After: `ALL 93 ... PASSED`, `ALL 49 ... PASSED`. Control: at a detached origin/main worktree, which has no such gate, tests/features_model.py reads `ALL 92 FEATURE CHECKS (MODEL SEAM) PASSED` and tests/features_inputs.py `ALL 49 FEATURE CHECKS (inputs) PASSED`; at `0c0e8e7f70` they fail as quoted.
- tests/features.py read 106384 lines against origin/main's tests/features_frozen_budgets.json 106383 (main re-recorded the freeze after this branch's +1 line): tests/entities.py `4 of 2933 ENTITY CHECKS FAILED`, the freeze check and the three null controls it feeds. `_T2_CURVE_GATE_CFG` now keeps the flag and its sink on one line, the same dict: `python3 dev/audit/harnesses/features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`, 106383 lines.

Checks at this head, 2026-12-10T00:40Z, origin/main `44bcd60824` (the merge base), PYTHONPATH=tests/hastub:
- `python3 tests/env_drift.py --all 44bcd60824` (baseline captured from scratch): `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)`, exit 0; `CLAIMED config_flow: 1 leaves moved`, the claim's declared direction (`learning_features.model.fields.curve_learning_enabled` present on one side only, removed at this head); every other scenario reads `byte-identical` or `may-drift ... did not move here`. Main's five coord_* claims are not this diff's and read byte-identical against main, which is the null.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --diff 44bcd60824`: `MODE: SCOPED -- 30 script(s) run, 10 scoped out`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> PYTHONPATH=tests/hastub ./tests/run.sh` at `0c0e8e7f70` plus the first fix: `2 TEST SCRIPT(S) FAILED`: tests/entities.py (the freeze, fixed above) and tests/guard_pins.py, which ends `KeyError: 'Buffer tank: 35 L'` in `_topology_pins`. The guard_pins failure is main's own: the same command at a detached origin/main worktree ends on the same KeyError, rc 1 (`## Red checks`). Every other selected script is `ok`, among them tests/features.py, features_model.py, features_inputs.py, env_drift.py --all, golden.py, card.mjs, card_drift.mjs, doc_claims.py (`ALL 462 checks PASSED`, the 40-word sentence check included), harness_headers.py (`ALL 112 HARNESS HEADER CHECKS PASSED`), structure.py.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py && git diff --quiet dev/audit/rounds/round4/D6/ && echo D6-BYTE-IDENTICAL` printed `D6-BYTE-IDENTICAL` (the d6_register driver's merge of claims.json/claims.md is what the generator writes).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only <merge base>`: `claims hygiene: 44bcd608243a2333aecde2f6be61460c67f2bc58 ok`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head: `ALL 2933 ENTITY CHECKS PASSED` (at the merge commit plus the first fix, `4 of 2933 ENTITY CHECKS FAILED`, which is the control).
- `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` and the same for tests/features_inputs.py: each `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- the round's vacuous probe (`proto/vacuous-probe`, `--base` the merge base): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`

`623b1babf0b814532c2f73d9cfdf2c826333bb0c` merges the authored code head `aa085086a20b40d2e1c02e1c41bdf5225e459285`.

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

Re-measured at `b6de46da` (main merge b35557330c moved the coordinator guard from 8995 to 8997; the loader line reads 4666). Command: `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:4666 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:8997 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

Re-measured at `d68262b282d351f30ce1bc3132a4b4a99818098d` (the main merge moved the two coordinator lines again, 4661 to 4666 and 8995 to 9000, same text), `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:4666 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:9000 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/config_flow.py:1966 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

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

- custom_components/heatpump_optimizer/coordinator.py:4666 BOOLOP: pinned by mutation-autofix; killed here by `load_boolop_or` (`## Mutation proof`)
- custom_components/heatpump_optimizer/coordinator.py:4666 GUARD_OFF: pinned by mutation-autofix (old pin aac9118d); killed here by the GUARD_OFF probe
- custom_components/heatpump_optimizer/coordinator.py:9000 BOOLOP: pinned by mutation-autofix; killed here by `track_boolop_or`
- custom_components/heatpump_optimizer/coordinator.py:9000 GUARD_OFF: pinned by mutation-autofix (old pin 8cec65d2); killed here by the GUARD_OFF probe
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

- `tests / fast` (harness_headers.py) at `716a96c053` and `10673f3200`, verdict f94697dd: `1 of 112 HARNESS HEADER CHECKS FAILED` on the round-4 D6 register (C108 111 vs 112 links). Cause: the main merges resolved the register to main's text, which does not count this PR's docs/setup.md link. Fixed at `21a54f5d32` by committing the harness's output (`## Head`); main `d1adf2a413` passes the same check, so it is not inherited. Process state (c), as the earlier occurrence below: the merge driver tools/merge/d6_register.py takes main's rows, and the count is a function of both sides. Cheaper detector: re-running claims.py after a main merge (about 10 s), which the verdict's remedy names; none built here. Carry: dismissed: second occurrence, both on this PR's own docs link; the cost test needs a measured recurrence rate across PRs before building
- `tests / fast` (entities.py, features freeze), should it go red at this head: inherited from main. origin/main `d1adf2a413`'s tests/features.py has 106245 lines (`git show d1adf2a413:tests/features.py | wc -l`), the same as this head (`wc -l`), against the 106244 tests/features_frozen_budgets.json records; this PR's tests/features.py hunks are net zero (9+/9-). Fixed on main by hotfix #4238. Carry: dismissed: inherited from main, fixed by #4238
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
- `tests / fast (3.14)` (an owed check), should tests/guard_pins.py go red at this head: the failure is inherited, not introduced. `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at a detached origin/main worktree ends `KeyError: 'Buffer tank: 35 L'` in `_topology_pins`, rc 1, the same line as at this head; this diff touches neither `_topology_pins` nor the buffer slot label, which main's R11-SEAM-product-text (#4196) renamed. Cheaper detector: none owed by this PR; the red is main's. Carry: dismissed: inherited from main, reproduced there
- `governance / instrument-self-tests`, if red: main's known red (owner ruling; fixed by #4209), not this PR's.
- `tests / nightly-status`: main's nightly slow-lane red, owned by #4183. Nothing in this diff reaches it.
- `tests / mutation`: this head adds no production line. The pins for the five sites under `## Unpinned sites` landed with mutation-autofix (`tests/mutation_ledger/` entries in the diff).
- `tests / closures` at `cecab48c`: job(s) 148857667612 concluded `cancelled`, not failed, at 03:43Z: a cancelled run carries no verdict on this diff, and a regrade grades it.
- `tests / coverage` at `cecab48c`: job(s) 148857667675 concluded `cancelled`, not failed, at 03:42Z: a cancelled run carries no verdict on this diff, and a regrade grades it.
- `tests / coverage-ratchet` at `cecab48c`: job(s) 148879532400 concluded `cancelled`, not failed, at 03:42Z: a cancelled run carries no verdict on this diff, and a regrade grades it.

## Forward-carry

none

## Friction

- fixer.md: contradiction: the brief's standing terms name the commit identity `tvofi`, but the seat's setup line pins `hpo-fixer`. The setup line was followed, so merge b6de46da is committed as hpo-fixer. Carry: dismissed: the seat's own setup line rules the identity, and the merge carries no authored code
- fixer.md: contradiction: the brief names tools/audit/seat/remerge_main.sh for the merge. That script pushes as the App through `app_push.sh --recarry`, which this seat may not do (it pushes refs only), and it stops at a claim-file refusal. So the merge was made by hand with the claimnotes driver installed, and the refused scenario was resolved as `## Head` states. Carry: dismissed: the brief's own push channel covers the result
- fixer.md: contradiction: the per-PR task's step 3 (touch nothing but the merge) excludes the commit that the standing terms' `mutation_table.py --pin-killed` would make, so it was not run. tests/doc_claims.py ran green in the scoped gate. Carry: dismissed: the per-PR task rules for this head

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none





