Seven of the nine round-12 test-barrier findings had no owner on main: each barrier now recognises every spelling its finding names. The other two are owned by main's class ratchet, so this branch drops its own copies of them.

Closes #4550
Closes #4561
Closes #4562
Closes #4566
Closes #4567
Closes #4568
Closes #4572
Closes #4578

Refs #4557, which stays open: see Forward-carry.

| issue | on main already? | disposition |
|---|---|---|
| #4550 jump out of `finally` | Python half: `tools/audit/classes/n_finally_return.py` (#4839) | the branch's own barrier dropped; the live `return` in `mutation_proof.py` fixed; JavaScript, which the finding names and main did not read, added to main's enumerator, with the card read through the same function by `tests/entities.py`; count re-recorded 1 to 0; its controls now run on every gate run |
| #4557 swallowed failure | `tools/audit/classes/n_swallowed_failure.py` (#4839, #4874) | the branch's own barrier dropped; one shape main does not count is carried |
| #4561 entry covering now | no | kept in `tests/entities.py` |
| #4562 raw `Store` | no | kept in `tests/finite_boundary.py`, rewritten as one rule: `Store` by any name, module attribute, import or assignment alias, subclass, or subscripted call |
| #4566 fenced cycle steps | no | kept; the room-history step takes main's new name, `room_record.async_note_and_refresh` |
| #4567 floor spellings | no | kept; the R9-P3 source census moves from the frozen `tests/features.py` to `tests/features_cycle.py`, the seam script the freeze names for it |
| #4568 guard tokens | no | kept in `tests/entities.py` |
| #4572 latch words | no | kept in `tests/entities.py` |
| #4578 deferred imports | no | kept in `tests/entities.py` |

The one production edit is a comment in `thermal_model.py` that names the census's file. No budget is raised; the line cap of the frozen `tests/features.py` moves down, 106224 to 106011.

## Head

`ca3d7afbc651caed20b9ce8ee6d01361cb14429a`, with `origin/main` `d92805c868dc0cd558f0b95c643a9781fc9f41a7` merged in, measured 2026-12-23T21:12Z. The harness, mutant and script figures were taken at its parent, `ee93944f6777ed6fe80b02d3a171aba98f126116`, or before; the last commit changes only the line cap in `tests/features_frozen_budgets.json`, which `tests/entities.py` alone reads and was re-run on.

## Mutation proof

Each predicate was broken by hand in a scratch worktree of this branch and its own check run. The changed lines are in `tests/`, `tools/` and `dev/`, outside the line lane of `mutant_run.py`. 21 of 22 went red:

- #4550: `return 2` put back in the `finally`: `FAIL N-finally-return: seams=1 above its recorded 0`. The JavaScript arm blinded: `perturbation --js read 0, not 14`. Its function test dropped: `null control read 5, not 0`. Its brace-less loop test dropped: `null control read 4, not 0`. The card's planted returns unread: `FAIL every finally block of the card ends by itself`.
- #4561: the reversed-`next` arm dropped, and the bounded-lookup exemption dropped: `FAIL R10 N-no-expiry barrier` both times.
- #4562: the attribute, subscript and assignment arms dropped, one at a time: `FAIL boundary Arm 1`, naming the missed spellings.
- #4566: `_actuate_plan` dropped from `_P2_CYCLE`, both names dropped, and the derived fence list dropped: `FAIL and each P2 fact fails on a new sibling`.
- #4567: the `np.clip` arm and the local-constant arm dropped: `FAIL R9-P3: every floor spelling`.
- #4568: the ambiguity test dropped, and the old `settled` token restored: `FAIL R11 N-confounded-learner guard binding (#4568)`.
- #4572: the old word list restored, the body-assignment test dropped, and an `else` branch read as a latch: `FAIL R10 N-log-flood barrier`.
- #4578: the deferred-import faults dropped: `FAIL the cited-program arm`.
- Survivor: `_async_step_tail` alone dropped from `_P2_CYCLE`. It is redundant, not untested: a tail that loses its fences is also refused by the rule's required steps.

## Null control

Each finding's harness was run on `origin/main` and at the head. The harnesses are the `harness_source` fields and the `N-finally-return` detector on `refs/heads/r12pre/find/D14-k2` and `refs/heads/r12pre/find/D14-k1`.

| issue | harness (sha1) | main | head |
|---|---|---|---|
| #4550 | N-finally-return detector (`f26ec8a2`) | instances=1 of 1955 | instances=0 of 1955 |
| #4561 | D14-k2-A2, ported (`9a518b1c`) | escaped_plants=4, control_flagged=1 | escaped_plants=0, control_flagged=1 |
| #4562 | D14-k2-A3 (`cd1c29e0`) | escaped_spellings=3, null_raw=0 | escaped_spellings=0, null_raw=0 |
| #4566 | D14-k2-B3 (`853a0d32`) | valve 0, follow 0, unlisted steps 3 | valve 1, follow 1, unlisted steps 0; unplanted tree 0 |
| #4567 | D14-k2-B4, ported (`c4576a0c`) | keyed=2 of 8 | keyed=7 of 8 |
| #4568 | D14-k2-B5 (`a4cd1a30`) | gutted=0, base=0 | gutted=1, base=0 |
| #4572 | D14-k2-C4 (`a284720f`) | 76 sites, 76 with either plant | 80 sites, 81 with either plant |
| #4578 | D14-k2-D6 (`e11ce1b6`) | planted_in_function_faults=0, planted_null_faults=0 | planted_in_function_faults=1, planted_null_faults=0 |

Two harnesses needed a port, because main or this branch moved what they read. A2 gives its planted module a package for main's relative imports. B4 reads the census from its new file. Neither port touches a plant or a count. B4's eighth plant uses a local floor it never assigns; the in-tree check assigns one and keys it.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=18 controls_run=16 void=2 failed=0`
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` -> `ALL 139 FINITE BOUNDARY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py` -> `ALL 7 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `python3 dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`
- `python3 tools/pr/ci_predict.py --base origin/main` -> no red predicted
- `python3 tests/closure.py select --diff d92805c868dc0cd558f0b95c643a9781fc9f41a7 --workdir "$D"` -> 38 scripts in scope.
- The gate was started with `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh` and stopped when its one remaining lane was serial. The rest of its scripts were then run directly, three at a time, so no single run closes with a gate verdict. Each script in scope exited 0 after the last change to a file in its closure.
- From the gate: `tests/env_drift.py --all origin/main`, `tests/validate.py`, `tests/edge.py`, `tests/backtest.py`, `tests/arch_score_head.py`, `tests/boost_drift_replay.py`, `tests/optimality.py`, `tests/plan_view.py`, `tests/card.mjs`, `tests/card_drift.mjs`, `tests/features.py`. `tests/golden.py` is not run in drift mode; `env_drift.py --all` stands for it.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` -> `ALL 3261 ENTITY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 478 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/stress.py` -> exit 0
- The JavaScript scan was compared with acorn's syntax tree, one-off and outside the tree. The input was every tracked JavaScript file, each with a jump planted in each `finally`, plus 6000 generated blocks. It disagreed on 0 of the 5715 sources acorn could parse (6330 in all); 4645 of those hold an escaping jump.
- `#1218`'s pin refuses a fourth script whose closure is the whole package, so the class ratchet does not read the card.
- `tests/closures.json`: `tests/closure.py record` on Linux, then `merge --partial`, adds 32 JavaScript files to `tests/class_ratchet.py` and 24 package modules to `tests/features_cycle.py`; none is dropped.

## Red checks

none

## Forward-carry

- #4557 stays open for one shape. The ratchet's count skips a synchronous handler for a named operational error, such as `except OSError:` with no record. The finder's detector lists 4 such sites at this head: `_read_reply`, `_read_stores`, `_bootstrap` and `run_worker`. Counting them lifts the recorded 54 in `dev/audit/config/class_ratchet.json`, a raise this group was told not to make. Carry: dismissed: kept on the open issue #4557 for the orchestrator's ruling

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
