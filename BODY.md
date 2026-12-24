Seven of the nine round-12 test-barrier findings had no owner on main: each barrier now recognises every spelling its finding names. The other two are owned by main's class ratchet, so this branch drops its own copies of them.

This lands after the replacement of #4854 (`handoff/r12-fix-4854-rebuild3`, `b1ba6677b1800414aff5631b3a290cc61d698e2b`), which it is stacked on. Until that merges, the diff against main also shows that change.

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
| #4566 fenced cycle steps | no | kept; the room-history step takes main's new name, `room_record.async_note_and_refresh`; the hand-back #4854 adds, `_async_hand_back`, joins the list |
| #4567 floor spellings | no | kept; the R9-P3 source census moves from the frozen `tests/features.py` to `tests/features_cycle.py`, the seam script the freeze names for it; a conditional expression is read as the `max` it spells |
| #4568 guard tokens | no | kept in `tests/entities.py` |
| #4572 latch words | no | kept in `tests/entities.py` |
| #4578 deferred imports | no | kept in `tests/entities.py` |

The one production edit is a comment in `thermal_model.py` that names the census's file. No budget is raised over either parent: the line cap of the frozen `tests/features.py` is 105977, from 106190 on main and 106011 on the first round's head.

## Head

`fc4124b0e7dc37838b9ccd157b661994821e228b`, measured 2026-12-24 with `origin/main` at `0ad00ad3c490ca5b405179bdf6f703acc335f069`, which it holds. It is made of merges, never rebased: #4854's replacement at `96442c21`, round 2's head `972eba5a22fa80207394d4651b3cfa4338d7166b`, #4854's replacement again at `b1ba6677b1800414aff5631b3a290cc61d698e2b` when it took in #4855, and main. This round's own change is in the first merge, `d7f8a4f6`: `tests/entities.py` and the join of `tests/features_cycle.py`.

Round 3. It answers the merge-order note of `probe/pre-4854-060eeb51-local`, which found that #4854's replacement and round 2's head break each other:

- `tests/features_cycle.py` conflicted in its imports and at its end. Both sections are kept whole.
- Two plants of the fenced-step rule (#4566) looked for lines of `_actuate_plan` and `_async_step_tail` that #4854 rewrites, so they planted nothing. They now stand on the lines it leaves.
- The guard that a plant's anchor occurs exactly once covered one of the three groups of plants. It covers all of them now.
- `_async_hand_back`, the cycle step #4854 adds in the `finally` of `_async_update_data`, belongs in `_P2_FENCED` and is there. The rule could not see it before, because it read only methods and this step is a module function. `_apply_action` also calls it bare, by design: it keeps the answer to stop on a stale plan, and a raise there reaches the fenced call in the `finally`. `_P2_ANSWERED` passes that one pair, and only where the answer is kept.
- The `lines` cap in `tests/features_frozen_budgets.json` and the closure of `tests/features_cycle.py` were taken again on a merged tree. Both already matched.

Round 2 answered the review of `ca3d7afbc651caed20b9ce8ee6d01361cb14429a`:

- class-open on #4562: the alias fixpoint is gone. The reviewer's probe of 16 routes lists all 16 and missed 13 at the reviewed head.
- Four unchecked arms: each has a plant and dies alone. Every arm of the predicates they sit in was then broken in turn, below.
- Unbuilt ids: named under Forward-carry.

## Mutation proof

Failing test first: the reviewed head's `_boundary_sites` under this head's plants misses 25 raw routes, among them every one the review names; this head's misses none.

Round 3 changed only the fenced-step rule (#4566); its proof comes first.

Round 3 broke the rule and its plants 14 ways, by a scratch sweep that runs the P2 block of `tests/entities.py` with its registry cut to this fact. 13 were killed and the unbroken control passed:

- The two re-anchored plants, each put back on its old line: killed. The anchor count refuses it, and the plant reads green.
- The anchor on the definition of `_async_step_tail` made stale: killed.
- `_P2_ANSWERED` emptied, its kept-answer test dropped, or its pair test dropped: killed.
- The module-function arm dropped, in the fence reader or in the matcher: killed.
- `_actuate_plan` dropped from `_P2_CYCLE`, `cycle_fns=None`, the derived steps dropped from the universe, `_async_hand_back` dropped from `_P2_FENCED`, `requires` emptied: killed.
- Survivor: `async_follow_missed` dropped from `_P2_FENCED`. No plant removes that step's fence; a plant per listed step would restate the list.

The rest of this section is round 2's, whose text for these predicates is unchanged. Each arm of every predicate that round changed was broken in turn, by a scratch sweep: one `and`/`or` operand dropped, one member of a literal set or tuple dropped, or one `if` made false, with the predicate's own check run on each. The changed lines are in `tests/`, outside the line lane of `mutant_run.py`.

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

#4566's harness was run again on this round's tree. The others were run on `origin/main` `0bd38e01a525` and at round 2's head, #4550's at round 1's; what they read in this branch is unchanged since. The harnesses are the `harness_source` fields and the `N-finally-return` detector on `refs/heads/r12pre/find/D14-k2` and `refs/heads/r12pre/find/D14-k1`.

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

At the head, on Linux:

- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py` -> `ALL 18 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` -> `ALL 227 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` -> `ALL 154 FINITE BOUNDARY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=27 controls_run=25 void=1 failed=0`
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 478 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/validate.py` -> `NO ISSUES`
- `python3 dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tools/pr/ci_predict.py --base origin/main` -> no red predicted
- The sweep of the fenced-step rule and #4566's harness: as given above.

Not run at the head: `tests/entities.py` whole, `tests/features.py`, `tests/features_plan.py`, `tests/env_drift.py --all`, `tests/stress.py` and the rest of the scope. The orchestrator ruled that the long suites run in the cloud test. What was measured on the way:

- At `d7f8a4f6`, before #4855 and main's later commits came in: `tests/entities.py` -> `ALL 3294 ENTITY CHECKS PASSED`, `tests/stress.py` -> `ALL 136 STRESS CHECKS PASSED`, and each of the 40 scripts in scope exited 0, except `tests/golden.py`, for which `env_drift.py --all` stands in drift mode. No single run closed with a gate verdict: the gate was stopped once its remaining scripts had been run beside it.
- `tests/harness_headers.py` there failed 1 of 112 on its first run, `sysid_estimator_frontier.py` over its CPU bound while other processes still ran. Alone, that harness took 203.1 s of CPU at `d7f8a4f6` and 203.7 s on main, against a cap of 240 s, and the whole script then passed 112 of 112.
- At `298dc3c0`, with #4855 in: `tests/env_drift.py --all origin/main` exited 0, and the two checks of the fenced-step rule in `tests/entities.py` passed; that run was stopped before its end.
- `python3 tools/audit/archscore/score.py --diff 96442c21` at `d7f8a4f6` -> `Architecture score: dS +0.0000 NULL`, against the replacement of #4854.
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
