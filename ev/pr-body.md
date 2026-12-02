R11-CARRY-PREDICT part 1 of #3766. Built: carry 2, carry 4, and carry 1's PC-1113-20. Dismissed with a number (`## Figures`): Carry 0 and Carry 3 item 6, and the predicted class of carry 1's PC-1113-04. The rest is under `## Forward-carry`.

## Head

`7ec536dbe84306243fe8f75f10960f41099cbf89` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4025.md`. The authored code head is `40ff326e61cb6dd7a35416a232278046d1e2ab76`.

`9f985680ddef0b319dc41e20772c31b302359332` merges origin/main `5b5d86ff38` into the authored code head `40ff326e61cb6dd7a35416a232278046d1e2ab76` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

40ff326e61cb6dd7a35416a232278046d1e2ab76 (merge base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc, origin/main at 95e30c6d40, measured 2026-12-02).

## Mutation proof

- brief_lint `staleLegacyMembers`: the drift branch replaced by `else if (false)`: `node tools/policy/brief_lint.mjs` rc 1, `LEGACY-LISTED-CLEAN VACUOUS: a listed carry held only by a stale path:line citation is not refused`. Restored: rc 0.
- ci_predict `main_line_tip` returning `tip`: `stackbase_self_test` FAIL `a stacked base's main line tip is its merge base with origin/main` and FAIL `with that tip named main, the stack's own merge is off the walk` (bad 2). Restored: 0 failed.
- policy_lint `inheritedReds`: the every-commit clause replaced by `true`: `node tools/policy/policy_lint.mjs` rc 1, `FIXTURE VACUOUS: inherited reds: a red on a commit carrying the fix is answered (it is the branch's own)`. The filter line in `cmdPrBody` replaced by `void 0`: rc 1, `cmdPrBody does not hand the red history to inheritedReds ... and drop what it answers from the reds`. Restored: rc 0.

## Null control

- Carry 4: at 95e30c6d40 `brief_lint.mjs` with the barrier added and carry-1644.json still listed is rc 1 (`LEGACY-CONTROL VACUOUS: carry-1644.json: its only control errors are stale path:line citations`); the other 11 members are not refused, each holding a non-`path:line` control error. The new fixture arm also asserts its own precondition (the drift fixture's errors are all `path:line`).
- Carry 2: `stackbase_self_test` drives the defect first (with the stacked base itself named main, the stack's merge is on the `merge-base HEAD origin/main` first-parent walk), then a base on main's line (main's tip, an older main commit) maps to itself, as does any base with no origin/main.
- PC-1113-20: each of the five clauses has its null arm (a red on a commit carrying the fix, a red at the head, an unregistered check, a head without the fix stay owed). An unreadable registry answers nothing.

## Figures

- Carry 4 survey: `node` over `lintCarryFile(f, { roster: new Map(), legacy: new Set() })` for each member of `tools/policy/legacy_control_files.json` (the carry's own control, run as `LEGACY-CONTROL` now runs it): 12 members at 95e30c6d40. Control errors by kind: `carry` only in 1336, 1395, 1454, 1459, 1659, 752; `carry`+`path` in 1067; `symbol`+`carry` in 1398; `path` only in 1463 and 1660 (a missing file, which an unrelated edit cannot add); `path:line`+`carry` in 1645; `path:line` only in 1644. So 1 drift-exposed member. At the head: 11 members, 0 drift-exposed (`LEGACY-CONTROL ok`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --self-test`: `ci_predict self-test: 0 failed`, rc 0.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: rc 0, `no closures, fast, governance or instrument red predicted against 95e30c6d40ec`.
- `node tools/policy/policy_lint.mjs`: rc 0, `FIXTURE ok: 93 error(s) hold 280 pins across 12 check classes`.
- `python3 tests/closure.py select --diff 95e30c6d40`: `MODE: SCOPED -- 1 script(s) run, 36 scoped out`, the one being `tests/entities.py`; `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: `ALL 2851 ENTITY CHECKS PASSED`, rc 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- prepr's one refusal this diff cannot repair: `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` fails `target nonproduction_merges 453 <= 430 + band 5` at 40ff326e61. The same command with `--head origin/main` (5b5d86ff38, 2026-12-02T19:38Z) prints the same line, rc 1. The count is main's merges past anchor b3831ff64eca, and this branch adds no merge.
- Carry 0 and Carry 3 item 6 dismissed: `refresh_round_rosters` is at `tools/pr/ci_predict.py` (b616193b6a), called by `predict` under a body, and `roundfetch_self_test` asserts `ROSTER UNFETCHED` on a failed fetch; it passes inside the self-test run above.
- PC-1113-04, re-measured at 95e30c6d40: of its two classes, "unpinned sites" is predicted by ci_predict's `mutation` arm (`unpinned`, ARMS entry `mutation`), which `body_push.sh`'s handoff gate runs (`body_push.sh --self-test`: 47 checks, 0 failed, including `REFUSED PREDICTOR`) and prepr step 6d refuses on (`step "ci predict" 1`). The doc_claims class is predicted by no arm: `grep -c doc_claims tools/pr/ci_predict.py` prints 1, a comment; and under `PREPR_SKIP_CLOSURES` prepr runs no closure script. That residual is a predicting detector for a red only CI produces, item 4's class.
- PC-1113-20, re-measured: at 95e30c6d40 `cmdPrBody` unions every failure over `base..head` into the owed set with no exemption for a main-side red; the proposal's "15 gating heads" is a 2026-11-14 snapshot no open window reproduces today, so it is not re-taken. The instance's fix is c987209cc7 (PR 3578), its RCA `dev/audit/rca/R10-RCA-FEATURES-WEEKEND-CLOCK.md`, both in `tools/policy/inherited_reds.json`.

## Design

- Carry 2: `ci_tree_run`'s clone names `main_line_tip(root, tip)` origin/main: `tip`'s merge base with root's origin/main. This leaves `tip` unchanged for every base on main's line, including the frozen-main case the existing comment describes. The alternative, teaching agreement.mjs's `mainLineEnd` about stacks, lost: CI has main as origin/main, and the predictor's job is to reproduce CI, not to change the lane.
- PC-1113-20: of the proposal's two shapes, "red at main's tip at that time" needs a timed read of main's check runs per red. The registered line (check, main's fixing merge, RCA) is decided from git ancestry and the history this run already reads, so it adds no API read. The registry is data, so a new main-side defect is one pull request. Head reds from CI stay owed: a check red at the head is never answered.
- Carry 4: the barrier sits in `staleLegacyMembers`, the one place that already lints each member with no exemption. carry-1644's control is a measurement record; only its line number is re-cited ("line 10010 at that head"), no figure changes.

## Red checks

none

## Forward-carry

- Carry 0 and Carry 3 items 1 (prepr body-check parity with pr-contract), 2 (one Forward-carry grammar owner), 3 (instrument-self-tests prediction) and 4 (a predicting detector for the HEAD-ONLY class), with PC-1113-04's doc_claims residual (Figures: no arm predicts it) as item 4's instance. These are not built in this part: the roster's resume note for this group (`handoff/audit-r11-roster`, `wave-r11-groups.json`) names them part 2. The dispatch prompt names part 1 as carries 0-4, so the split is the orchestrator's to confirm. Carry: R11-CARRY-PREDICT
- Carry 0 and Carry 3 items 5 (an INERT import labelled INERT READS) and 7 (the never tips of open_prepr_receipts split by the Prepr-absent reason): part 3 by the same note. Carry: R11-CARRY-PREDICT

## Friction

none

