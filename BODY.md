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
| #4550 jump out of `finally` | Python half: `tools/audit/classes/n_finally_return.py` (#4839) | the branch's own barrier dropped; the live `return` in `mutation_proof.py` fixed; JavaScript, which the finding names and main did not read, added to main's enumerator, the card included now that main admits `tests/class_ratchet.py` to the package-wide closures; its controls now run on every gate run |
| #4557 swallowed failure | `tools/audit/classes/n_swallowed_failure.py` (#4839, #4874) | the branch's own barrier dropped; one shape main does not count is carried |
| #4561 entry covering now | no | kept in `tests/entities.py`; the bound test counts order comparisons, so an and-ed or second condition is read too |
| #4562 raw `Store` | no | kept in `tests/finite_boundary.py`, replaced by one rule: `store.py` alone may name `Store` or its module, and only to import it and to base a quarantine class on it, so no alias is followed |
| #4566 fenced cycle steps | no | kept; the room-history step takes main's new name, `room_record.async_note_and_refresh` |
| #4567 floor spellings | no | kept; the R9-P3 source census moves from the frozen `tests/features.py` to `tests/features_cycle.py`, the seam script the freeze names for it; a conditional expression is read as the `max` it spells |
| #4568 guard tokens | no | kept in `tests/entities.py` |
| #4572 latch words | no | kept in `tests/entities.py` |
| #4578 deferred imports | no | kept in `tests/entities.py` |

The one production edit is a comment in `thermal_model.py` that names the census's file. No budget is raised over either parent: the line cap of the frozen `tests/features.py` is 105977, from 106190 on main and 106011 on the first round's head.

## Head

`972eba5a22fa80207394d4651b3cfa4338d7166b`, with `origin/main` `d46b45d398089621ed95b75472d37d67034498f9` merged in, measured 2026-12-24. That merge is its last commit. The arm sweeps and the harness readings were taken at its parent, `25f4a0f1ab6b5eae1755775c76dabf24f880ba40`, or before; Figures says which scripts were run again after it.

Round 2. It answers the review of `ca3d7afbc651caed20b9ce8ee6d01361cb14429a`:

- class-open on #4562: the alias fixpoint is gone. The reviewer's probe of 16 routes lists all 16 at this head and missed 13 at the reviewed head.
- Four unchecked arms: each has a plant and dies alone. Every arm of the predicates they sit in was then broken in turn, below.
- Conflict: main merged, twice as it moved, `lines` re-recorded from the merged file.
- Unbuilt ids: named under Forward-carry.

## Mutation proof

Failing test first: the reviewed head's `_boundary_sites` under this head's plants misses 25 raw routes, among them every one the review names; this head's misses none.

Then each arm of every predicate this round changed was broken in turn, by a scratch sweep: one `and`/`or` operand dropped, one member of a literal set or tuple dropped, or one `if` made false, with the predicate's own check run on each. The changed lines are in `tests/`, outside the line lane of `mutant_run.py`.

| predicate | killed | survived | the survivors |
|---|---|---|---|
| `_boundary_sites` (#4562) | 39 | 2 | the return annotation, twice |
| `_r10_covering_lookups` (#4561) | 92 | 7 | guards on a call with no or extra arguments, a non-name callee, and an unaliased import, already in the set |
| `_r9p3_max_args`, `_r9p3_floor` (#4567) | 36 | 2 | equivalent: a call with no arguments, and a constant clipped to a constant, which names no parameter |
| `_r10_unlatched_logs` (#4572) | 46 | 7 | six in the level reading main already had, untouched here; one keeps a flag to a name or attribute, so a subscripted flag counts as a flood |

The four arms the review found unchecked, each broken alone:

- `_r10_covering_lookups`, the `sum(1 for x in s if x <= now) - 1` arm: killed.
- `_p2_registry`, `cycle_fns=None`: killed, by a fence planted in a function `_P2_CYCLE` does not name. Dropping the line that adds that function, and dropping the derived steps from the universe: killed.
- `_r9p3_floor`, the constant on the left, both directions: the four arms are now one, killed; all eight spellings are planted.

Taken on the first round's head, whose text for these is unchanged:

- #4550: `return 2` put back in the `finally`: `FAIL N-finally-return: seams=1 above its recorded 0` (main has since excluded `dev/archive/`, where that file is, from the count). The JavaScript arm blinded: `perturbation --js read 0, not 14`. Its function test dropped: `null control read 5, not 0`. Its brace-less loop test dropped: `null control read 4, not 0`. At this head a `return` planted in each of the card's 3 `finally` blocks reads 3.
- #4568: the ambiguity test dropped, and the old `settled` token restored: `FAIL R11 N-confounded-learner guard binding (#4568)`.
- #4578: the deferred-import faults dropped: `FAIL the cited-program arm`.
- #4566: `_actuate_plan` dropped from `_P2_CYCLE`: `FAIL and each P2 fact fails on a new sibling`.
- Survivor: `_async_step_tail` alone dropped from `_P2_CYCLE`. It is redundant, not untested: a tail that loses its fences is also refused by the rule's required steps.

## Null control

Each finding's harness was run on `origin/main` `0bd38e01a525` and at this branch's head, except #4550's, taken at the first round's head, whose files for it are unchanged. The harnesses are the `harness_source` fields and the `N-finally-return` detector on `refs/heads/r12pre/find/D14-k2` and `refs/heads/r12pre/find/D14-k1`.

| issue | harness (sha1) | main | head |
|---|---|---|---|
| #4550 | N-finally-return detector (`f26ec8a2`) | instances=1 of 1955 | instances=0 of 1955 |
| #4561 | D14-k2-A2, ported (`1939aa6d`) | escaped_plants=4, control_flagged=1 | escaped_plants=0, control_flagged=1 |
| #4562 | D14-k2-A3 (`cd1c29e0`) | escaped_spellings=3, null_raw=0 | escaped_spellings=0, null_raw=0 |
| #4566 | D14-k2-B3 (`853a0d32`) | valve 0, follow 0, unlisted steps 3 | valve 1, follow 1, unlisted steps 0; unplanted tree 0 |
| #4567 | D14-k2-B4, ported (`11cc3467`) | keyed=2 of 8 | keyed=7 of 8 |
| #4568 | D14-k2-B5 (`a4cd1a30`) | gutted=0, base=0 | gutted=1, base=0 |
| #4572 | D14-k2-C4 (`a284720f`) | 77 sites, 77 with the plant | 81 sites, 82 with the plant |
| #4578 | D14-k2-D6 (`e11ce1b6`) | planted_in_function_faults=0, planted_null_faults=0 | planted_in_function_faults=1, planted_null_faults=0 |

The reviewer's route probe (`ev/probes/store_probe.py`, sha1 `65d935ad`) on `_boundary_sites`: 13 of 16 routes missed at `ca3d7afb`, 0 of 16 here. The unplanted package reads 0 raw and 23 quarantined sites at both.

Two harnesses needed a port, because main or this branch moved what they read; the reviewer's ports, under `ev/probes/` on `refs/heads/probe/pre-test-barriers-ca3d7afb`, are the ones run. A2 gives its planted module a package for main's relative imports. B4 reads the census from its new file. Neither port touches a plant or a count. B4's eighth plant uses a local floor it never assigns; the in-tree check assigns one and keys it.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=18 controls_run=16 void=2 failed=0`
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` -> `ALL 154 FINITE BOUNDARY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py` -> `ALL 7 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `python3 dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`
- `python3 tools/pr/ci_predict.py --base origin/main` -> no red predicted
- `python3 tests/closure.py select --diff origin/main --workdir "$D"` -> 38 scripts in scope.
- The gate was started with `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh` and stopped at its last scripts, every one it had finished being green. The rest were run directly, beside it, so no single run closes with a gate verdict. Each script in scope exited 0 at `25f4a0f1`. After the merge of `d46b45d3` these were run again: `tests/entities.py`, `tests/features.py`, `tests/features_cycle.py`, `tests/finite_boundary.py`, `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/harness_headers.py`, `tests/structure.py`, `tests/validate.py` and `tests/env_drift.py --all origin/main`, each exit 0. The others are in scope only through `thermal_model.py`, whose syntax tree is the one on main; they were not run again.
- From the gate: `tests/env_drift.py --all origin/main`, `tests/validate.py`, `tests/edge.py`, `tests/backtest.py`, `tests/arch_score_head.py`, `tests/boost_drift_replay.py`, `tests/optimality.py`, `tests/plan_view.py`, `tests/card.mjs`, `tests/card_drift.mjs`, `tests/features.py`, `tests/features_plan.py`, `tests/features_surface.py`. `tests/golden.py` is not run in drift mode; `env_drift.py --all` stands for it.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` -> `ALL 3292 ENTITY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 478 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/stress.py` -> exit 0
- The JavaScript scan was compared with acorn's syntax tree, one-off and outside the tree. The input was every tracked JavaScript file, each with a jump planted in each `finally`, plus 6000 generated blocks. It disagreed on 0 of the 5715 sources acorn could parse (6330 in all); 4645 of those hold an escaping jump.
- `python3 tools/audit/classes/n_finally_return.py` -> `RESULT seams=0 seams`; `--null` 0, `--reintroduce` 1, `--js` 14 of 14 planted. It reads 35 JavaScript files, the card among them.
- `tests/closures.json`: `tests/closure.py record` on Linux, then `merge --partial`, adds 24 package modules to `tests/features_cycle.py`; none is dropped. The JavaScript `tests/class_ratchet.py` reads is already in main's recording.
- The rule for #4562 states its residue: reflection that writes neither the class's name nor its module's (`__mro__`, a name joined at run time, source text handed to `exec`).

## Red checks

none

## Forward-carry

- #4557 stays open for one shape. The ratchet's count skips a synchronous handler for a named operational error, such as `except OSError:` with no record. The finder's detector lists 4 such sites at this head: `_read_reply`, `_read_stores`, `_bootstrap` and `run_worker`. Counting them lifts the recorded 54 in `dev/audit/config/class_ratchet.json`, a raise this group was told not to make. Carry: dismissed: kept on the open issue #4557 for the orchestrator's ruling
- Not built, no text of theirs being found on origin: D3-s1-01, D3-s3-02, D3-s3-03, D3-s3-04, D3-s3-05 and D9-s3-03, which the plan of record lists for this group. Carry: dismissed: no text on origin to build from

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
