Nine round-12 groups joined onto `origin/main` (`9b4f4fb45d4d`), covering simplification, emitter conductance, radiator floor-return limits, and hot-water learning edits.

Closes #4929
Closes #4930

Part of #4926

## What it holds

| item | reviewed sha | its body |
|---|---|---|
| R12-SIMPLIFY-P05 | `bee65f63dc8` | `handoff-body/r12-simplify-p05` at `3ba1dd71c3b8` |
| R12-SIMPLIFY-P12 | `6a2c63ed62e` | `handoff-body/r12-simplify-p12` at `28c5bcd39b30` |
| R12-SIMPLIFY-P16 | `8d5cf276192` | `handoff-body/r12-simplify-p16` at `f467d214809f` |
| R12-SIMPLIFY-P17 | `b65df290b4f` | `handoff-wip/r12-simplify-p17-body` at `a28158c7eeaa` |
| R12-CLASS-CLOSE-PRODUCT part 4 | `982f06e64c5` | `handoff-body/r12-class-close-product-p4` at `2ffdf06e8dec` |
| R12-LEARNED-EDITS-P1 | `05f751bbf42` | `handoff-body/r12-learned-edits-p1` at `ef5639b5c77b` |
| R12-SIMPLIFY-P03 | `fe7e676c978` | `handoff-body/r12-simplify-p03` at `6fc3c3ae589b` |
| R12-SIMPLIFY-P04 | `90ed9826294` | `handoff-body/r12-simplify-p04` at `df700d2c39b8` |
| R12-OWNER-EMITTER-CONDUCTANCE-P1 | `66f336f9936` | `handoff-body/r12-owner-emitter-conductance-p1` at `f45831c2128f` |

On top of the nine joins, `f651ce0a97d`, `288372e6d03`, and `471498b2c0c` refine card claims and unread-tank charge closure (`handoff-wip/r12-batch-h-prep`), `1c21543da08` extracts `duty_switch._fallback_charge` and re-records `tests/structure_budgets.json` (zero budget raises), `2dfa9503857` resolves the join blockers B1-B4 from the first review (`probe/pre-batch-h-1c21543d-local` at `82642ae36aca`), `02d536f4f3d` merges `origin/main` (`aa618b5ad146`), `baae033c6d5` drops the stale `StandbyCooling.load` survivor-triage file (`8cdfedb0`) and places the two B1 regression checks into the look-back admission span of `tests/features_model.py`, `3893be1c682` extracts `pvTextHits` in `tests/card.mjs` so `dev/audit/harnesses/r12_process_view_score.mjs` shares it, `b3c1a23cc556` merges `origin/main` (`5058e9d1086f`) and repairs the `661f09d7` CI reds, `8d3c2cd4d75` pre-stacks onto `#4947` (`9316177b8eb9`), `f78b63c94102` merges `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) cleanly with zero conflicts (`ledger-merge` resolved `tests/closures.json` and `tests/closures_recorded/tests/{env_drift,stress}.py.json`), `796036c2e78b` pins 6 killed `fuse_advisor.py` mutants, and `c01ca62dd4fd` repairs the two introduced code reds from `796036c2e78b`.

## Head

`08d7362193999b69bb2701acfae315fd02ab7fe3` (r3 on top of `796036c2e78b2115b71b120cdc0ff75751b77ccf`).

r3 delta (2 files, +4/-3 lines; zero budget raises, no version/manifest/release-notes/claim-file edits):
- `tests/features_plan.py:11220`: pass `_sm_snap` positionally to `_whatif_solve` (the only caller in `custom_components/` and `tests/` still passing `snapshot=`).
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:18977`: extract `portEnds` inside `processInsertManifolds` so `card_clone_copies` returns from 47 to 45 (matching `origin/main`).
- `tools/audit/enumerate.py`: kept (not reverted, workflow timeout not edited). `origin/main`'s copy fails with `Refuse: presets.py: unreadable EMITTERS element Name(id='EMITTER_FLOOR', ctx=Load())` because `9c3979f0c1a` (`R12-OWNER-EMITTER-CONDUCTANCE-P1`) moved `EMITTER_FLOOR`/`EMITTER_RADIATORS` into `const.py` and re-exported them in `presets.py`.

## Mutation proof

Each member group's mutation proof stands in its own body. At the join (`baae033c6d56d5258d2f9061843d42552a95cee9`):

- `tests/features_model.py` checks `slab_seed` radiator-loop mass derivation (`radiators derived on both of two floors`) and `StandbyCooling` superseded-rate reload (older zero-sample store yields to a new setting).
- `tests/features_actuation.py` pins the unread-probe guard (`duty_switch.py` with `unavailable` probe within and after a closed step).
- `796036c2e78b` pinned the 6 `fuse_advisor.py` killed sites; at `c01ca62dd4fd`, `python3 tools/pr/ci_predict.py` reports 2 remaining added unpinned sites at `solve_gate.py:292`, listed under `## Unpinned sites`.

## Null control

Each member group's null control stands in its own body. At the join (`baae033c6d56d5258d2f9061843d42552a95cee9`), the two B1 checks in `tests/features_model.py` fail against the pre-fix 3-argument `_store_admitted` call on a frost-hold departure mark and an unavailable buffer-tank sensor.

At `c01ca62dd4fd`, the `_sm_age` block of `tests/features_plan.py` passes all 11 checks with positional `_sm_snap`, and fails with `TypeError: HeatPumpOptimizerCoordinator._whatif_solve() got an unexpected keyword argument 'snapshot'` when run with the pre-fix `snapshot=_sm_snap` keyword call.

## Figures

Measured at `08d7362193999b69bb2701acfae315fd02ab7fe3` (with `tests/features_plan.py` and `heatpump-optimizer-card.js` identical to the verified working tree):

- Card archscore metric (`tools/audit/archscore/metrics/card.py`): `card_clone_copies` 45 (was 47 at `796036c2e78b`, 45 on `origin/main`), `card_rule_copies` 12, `card_dead_definitions` 0.
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED`.
- `node tests/card_drift.mjs`: `card_drift: 49 state(s) moved and claimed, 1 identical`.
- `tests/features_plan.py` `_sm_age` block (`_np_make` + `_SmHouse` + `_sm_age`, lines 11211-11224): `ALL 11 sm_age PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (zero budget raises).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d` (2 added unpinned site(s) listed under `## Unpinned sites`).

## Red checks

- `tests / fast (3.14, 2/4)` at `796036c2`: fixed at `c01ca62dd4fd` (`tests/features_plan.py:11220` passes `_sm_snap` positionally to `_whatif_solve`; `git grep -n "_whatif_solve"` confirms no other caller passes `snapshot=`). Cheaper detector: running the `_sm_age` block of `tests/features_plan.py` (or `git grep "snapshot=" custom_components/ tests/`).
- `arch-score / arch-score` at `796036c2`: fixed at `c01ca62dd4fd` (extracted `portEnds` in `processInsertManifolds` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, bringing `card_clone_copies` from 47 back to 45; `card_rule_copies` 12, `card_dead_definitions` 0). Cheaper detector: `tools/audit/archscore/metrics/card.py` (`clone_copies`).
- `governance / instrument-self-tests` at `796036c2`: cancelled at the 45-minute timeout inside `bg_wait prepr` (after `ci_predict` finished cleanly). `tools/audit/enumerate.py` is kept because `origin/main` raises `Refuse: presets.py: unreadable EMITTERS element Name(id='EMITTER_FLOOR', ctx=Load())` after `9c3979f0c1a` moved `EMITTER_FLOOR`/`EMITTER_RADIATORS` to `const.py`; `tools/ci/selftest_closures.json` lists 13 steps reading `tools/audit/enumerate.py`, including `prepr`. No workflow timeout was edited (policy). Cheaper detector: checking `tools/ci/selftest_closures.json` against `git diff --name-only`.
- `validate / validate-hacs` at `796036c2`: external HACS action flake on unchanged `hacs.json` (0 lines changed vs `origin/main`); passes on `main` and rerun requested. Cheaper detector: `git diff origin/main...HEAD -- hacs.json`.
- `tests / mutation` at `796036c2`: 2 remaining added unpinned site(s) listed under `## Unpinned sites` (`solve_gate.py:292 BOOLOP`, `solve_gate.py:292 GUARD_OFF`; `796036c2` pinned the 6 `fuse_advisor.py` killed sites); `mutation-autofix` pending. Cheaper detector: `python3 tools/pr/ci_predict.py`.
- `tests / nightly-status` at `796036c2`: unrequired check inherited from `main`'s scheduled nightly replay failure (`cycle_cost`), not reachable by this diff. Outside this PR; requires fixing the nightly lane on `main`.
- `code-scanning alert 89 (py/redos)`: pre-existing open CodeQL alert on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (0 lines changed vs `origin/main`). No cheaper local detector than CodeQL `py/redos` analysis.
- `code-scanning alert 90 (py/redos)`: pre-existing open CodeQL alert on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (0 lines changed vs `origin/main`). No cheaper local detector than CodeQL `py/redos` analysis.

## Unpinned sites

- custom_components/heatpump_optimizer/solve_gate.py:292 BOOLOP: if gate.unplanned is not None and (extras or mode not in SOLVING_MODES): — pending pin or mutation-autofix
- custom_components/heatpump_optimizer/solve_gate.py:292 GUARD_OFF: if gate.unplanned is not None and (extras or mode not in SOLVING_MODES): — pending pin or mutation-autofix

## Forward-carry

`none`

## Friction

`none`

## Approval

No policy file changes. Pending the approving review of `@tvofi` for the code-owned files in the diff. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

