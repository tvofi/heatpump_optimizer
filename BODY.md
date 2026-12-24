Seven of the nine round-12 test-barrier findings had no owner on main: each barrier now recognises every spelling its finding names. The other two are owned by main's class ratchet, so this branch drops its own copies of them.

This lands after #4843 (on main), #4907, #4855, #4845 and #4908, which it is stacked on as `1a9285d3d9af805f185e58afab0afbb2e6dfa2af`. #4907 replaces #4854. Until those merge, the diff against main also shows their changes; this group's own change is the diff against `1a9285d3`, 11 files.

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
| #4566 fenced cycle steps | no | kept; the room-history step takes main's new name, `room_record.async_note_and_refresh`; the hand-back #4907 adds, `_async_hand_back`, joins the list |
| #4567 floor spellings | no | kept; the R9-P3 source census moves from the frozen `tests/features.py` to `tests/features_cycle.py`, the seam script the freeze names for it; a conditional expression is read as the `max` it spells |
| #4568 guard tokens | no | kept in `tests/entities.py` |
| #4572 latch words | no | kept in `tests/entities.py` |
| #4578 deferred imports | no | kept in `tests/entities.py` |

The one production edit is a comment in `thermal_model.py` that names the census's file. No budget is raised over either parent: the line cap of the frozen `tests/features.py` is 105977, from 106190 on main and 106011 on the first round's head.

## Head

`7ed69ac4560c43b224eb30004fe4e8be448f05da`, measured 2026-12-24 with `origin/main` at `29be5a78490e575a46c17cc2798f3d868a6f12c8`, which it holds. It is one merge, never a rebase: round 3's head `fc4124b0e7dc37838b9ccd157b661994821e228b` with `1a9285d3d9af805f185e58afab0afbb2e6dfa2af`, which is #4908 on #4845 and main.

Round 4 answers one thing: round 3's head conflicted with main in `tests/structure_budgets.json` and could not be opened. The review of that head (`probe/pre-test-barriers-r3-fc4124b0`) found nothing blocking.

- The merge drivers resolved `tests/closures.json` and `tests/structure_budgets.json`; nothing was edited by hand. `tests/structure.py` then read every metric equal to its record, so no budget is raised.
- This group's own change is the same before and after the merge: the added and removed lines against its stack parent are the same 1509, three of them listed in another order. No rule, plant or check was touched.
- Two reds the last body did not name, `arch-score` and `mutation`, are answered under `## Architecture score`, `## Unpinned sites` and `## Red checks`. Neither comes from this group's change.

Round 3 re-anchored the fenced-step rule (#4566) on the lines #4854's replacement leaves: two plants stand on new lines, every plant's anchor must occur exactly once, and `_async_hand_back`, the step that change adds in the `finally` of `_async_update_data`, is in `_P2_FENCED`. `_apply_action` also calls it bare, by design: it keeps the answer to stop on a stale plan, and a raise there reaches the fenced call in the `finally`. `_P2_ANSWERED` passes that one pair, and only where the answer is kept.

Round 2 answered the review of `ca3d7afbc651caed20b9ce8ee6d01361cb14429a`:

- class-open on #4562: the alias fixpoint is gone. The reviewer's probe of 16 routes lists all 16 and missed 13 at the reviewed head.
- Four unchecked arms: each has a plant and dies alone. Every arm of the predicates they sit in was then broken in turn, below.
- Unbuilt ids: named under Forward-carry.

## Mutation proof

Failing test first: the reviewed head's `_boundary_sites` under this head's plants misses 25 raw routes, among them every one the review names; this head's misses none.

No mutant was run again in round 4: the mutated lines and their checks are unchanged by the merge. Round 3 changed only the fenced-step rule (#4566); its proof comes first.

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

Every harness was run again on this round's tree and on `origin/main` `29be5a78`. The harnesses are the `harness_source` fields and the `N-finally-return` detector on `refs/heads/r12pre/find/D14-k2` and `refs/heads/r12pre/find/D14-k1`.

| issue | harness (sha1) | main | head |
|---|---|---|---|
| #4550 | N-finally-return detector (`f26ec8a2`) | instances=1 of 1995 | instances=0 of 2017 |
| #4561 | D14-k2-A2, ported (`1939aa6d`) | escaped_plants=4, control_flagged=1 | escaped_plants=0, control_flagged=1 |
| #4562 | D14-k2-A3 (`cd1c29e0`) | escaped_spellings=3, null_raw=0 | escaped_spellings=0, null_raw=0 |
| #4566 | D14-k2-B3 (`853a0d32`) | valve 0, follow 0, unlisted steps 3; unplanted tree 0 | valve 1, follow 1, unlisted steps 0; unplanted tree 0 |
| #4567 | D14-k2-B4, ported (`11cc3467`) | keyed=2 of 8 | keyed=7 of 8 |
| #4568 | D14-k2-B5 (`a4cd1a30`) | gutted=0, base=0 | gutted=1, base=0 |
| #4572 | D14-k2-C4 (`a284720f`) | 81 sites, 81 with the plant | 77 sites, 78 with the plant |
| #4578 | D14-k2-D6 (`e11ce1b6`) | planted_in_function_faults=0, planted_null_faults=0 | planted_in_function_faults=1, planted_null_faults=0 |

The reviewer's route probe (`ev/probes/store_probe.py`, sha1 `65d935ad`) on `_boundary_sites`: 15 of 16 routes missed on main, 0 of 16 here. The unplanted package reads 0 raw and 23 quarantined sites at both ends.

Two harnesses needed a port, because main or this branch moved what they read; the reviewer's ports, under `ev/probes/` on `refs/heads/probe/pre-test-barriers-ca3d7afb`, are the ones run. A2 gives its planted module a package for main's relative imports. B4 reads the census from its new file. Neither port touches a plant or a count. B4's eighth plant uses a local floor it never assigns; the in-tree check assigns one and keys it.

## Figures

At the head, on Linux. Each script ran whole, with `PYTHONPATH=tests/hastub`:

- `python3 tests/entities.py` -> `ALL 3296 ENTITY CHECKS PASSED`
- `python3 tests/features.py` -> `ALL 6484 FEATURE CHECKS PASSED`
- `python3 tests/features_plan.py` -> `ALL 383 FEATURE CHECKS (PLAN SEAM) PASSED`
- `python3 tests/harness_headers.py` -> `ALL 112 HARNESS HEADER CHECKS PASSED`
- `python3 tests/finite_boundary.py` -> `ALL 154 FINITE BOUNDARY CHECKS PASSED`
- `python3 tests/features_cycle.py` -> `ALL 18 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `python3 tests/features_actuation.py` -> `ALL 231 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `python3 tests/features_model.py` -> `ALL 479 FEATURE CHECKS (MODEL SEAM) PASSED`
- `python3 tests/class_ratchet.py` -> `RESULT classes=27 controls_run=25 void=1 failed=0`
- `python3 tests/doc_claims.py` -> `ALL 478 checks PASSED`
- `python3 tests/validate.py` -> `NO ISSUES`
- `tests/features_dhw.py`, `tests/features_inputs.py`, `tests/features_surface.py`, `tests/typing_ruler.py`, `tests/guard_pins.py`, `tests/arch_score_head.py`: exit 0.
Without it:

- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 tools/audit/check_scopes.py --repo . --ref HEAD` exits 0: D5 `s2` reads 4168 units, so no scope line was taken from another branch.
- `python3 tools/audit/archscore/gate.py --base <base> --head HEAD --body <empty file>`: against `1a9285d3`, `dS +0.0000 NULL, no gate metric rose`; against main, `dS -0.0040 WORSENS`, `coord_footprint 2509->2516`; `1a9285d3` against main, the same.
- `python3 tools/pr/ci_predict.py --base <base>`: against `1a9285d3`, no red and no unpinned site; against main, the 17 sites under `## Unpinned sites` and no other red.
- `git diff -U0`, added and removed lines only: 1509 against the stack parent before the merge, 1509 after it, equal as sets.
- `python3 tools/audit/classes/n_finally_return.py` -> `RESULT seams=0 seams`; `--null` 0, `--reintroduce` 1, `--js` 14 of 14 planted. On main `--js` reads 0.

Not run at the head: `tests/stress.py`, `tests/env_drift.py --all`, `tests/golden.py`, the card scripts and the rest of the scope, which the orchestrator ruled run in the cloud test. This group's one package edit is a comment, so no fixture can move by it.

Taken in earlier rounds, on text the merge leaves unchanged:

- At round 1, the JavaScript scan was compared with acorn's syntax tree, one-off and outside the tree. The input was every tracked JavaScript file, each with a jump planted in each `finally`, plus 6000 generated blocks. It disagreed on 0 of the 5715 sources acorn could parse (6330 in all); 4645 of those hold an escaping jump.
- At round 3, `tests/closures.json`: `tests/closure.py record` on Linux, then `merge --partial`, adds 24 package modules to `tests/features_cycle.py`; none is dropped. The JavaScript `tests/class_ratchet.py` reads is already in main's recording.
- The rule for #4562 states its residue: reflection that writes neither the class's name nor its module's (`__mro__`, a name joined at run time, source text handed to `exec`).

## Architecture score

- coord_footprint: 2509 on main to 2516 here, dS -0.0040, all of it inherited from the stack this change lands on: `1a9285d3` alone scores the same 2509 to 2516, and this group's own change against it scores dS +0.0000 with no metric risen. It is #4907's ten statements, which hand a failed cycle's writes back, report a failed or refused write to the tick and keep a release to an absent entity owed, less the three #4845 removes. #4907's and #4845's own bodies answer it, and the rise leaves this diff once they are on main.

## Unpinned sites

None is this group's: its one production line is a comment, and `python3 tools/pr/ci_predict.py --base 1a9285d3d9af805f185e58afab0afbb2e6dfa2af` names no site. Against main, the 17 sites of #4908 show, disposed of in its body and pinned there:

- `custom_components/heatpump_optimizer/thermal_model.py:660 CLAMP_DROP`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:660 RETURN_DEL`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2235 RETURN_DEL`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2244 GUARD_OFF`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 CLAMP_DROP*3`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 RETURN_DEL`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:3695 GUARD_OFF`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:191 CLAMP_DROP`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:192 CLAMP_DROP`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:193 GUARD_OFF`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:195 CLAMP_DROP*2`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP*2`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 RETURN_DEL`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:355 RETURN_DEL`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:410 CLAMP_DROP`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:423 RETURN_DEL`: #4908's; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:444 CLAMP_DROP*2`: #4908's; pinned by mutation-autofix

## Red checks

- `arch-score / arch-score`: red without a line for `coord_footprint`. Cause: the statements #4907 adds to the actuation, below this change in the stack; answered under `## Architecture score`, nothing to repair in this diff. The cheaper detector exists: `python3 tools/audit/archscore/score.py --diff <merge base>`, in under a minute, before the handoff. The last handoff did not run it against main.
- `tests / mutation`: red on the 17 sites above. Cause: #4908's new lines in `thermal_model.py` and `valve_store.py`, whose ledger rows are not on its head yet; this diff adds no site, so it is green once #4908 is merged with its pins. The cheaper detector exists: `python3 tools/pr/ci_predict.py --base origin/main`, which lists the same 17 in about a minute.

Reds at commits of the pull requests below this one, which this head holds. None is raised by this group's change; the answers are those pull requests' own:

- `governance / wave-script`: `UNRECORDED-BARRIER: N-instrument-locator` came from `main` with #4870 and #4904 repaired it there, as #4845's body records; this head holds #4904. The cheaper detector is the script itself, run locally.
- `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`: `tests/entities.py` and `tests/class_ratchet.py`, repaired in #4907, #4855 and main. Both scripts pass whole at this head; they are the cheaper detectors.
- `tests / closures` at `f57c260316` (job 159247140488): `UNDER-SCOPED` for `tests/features_model.py`, one file, `tests/hastub/homeassistant/components/button.py`. `tests/closures.json` lists it at this head. The cheaper detector exists: `./tests/derive_closures.sh --single tests/features_model.py`.
- `tests / replay` at `a12036a496` (job 159264189784): `install-away.json` reads `loop_cpu_ratio` 0.2724 over its budget 0.2503, on #4908's head. It is a CPU-time bound on #4908's tree and is #4908's to answer. Not re-measured here; no cheaper detector exists than the run that measures it.
- `tests / mutation-autofix`: it reports the unpinned sites of `tests / mutation` on those heads and has no cause of its own.
- `tests / typing`: one error on a commit of #4842's batch, as #4845's body records; `tests/typing_ruler.py` passes at this head and is the cheaper detector.

## Forward-carry

- #4557 stays open for one shape. The ratchet's count skips a synchronous handler for a named operational error, such as `except OSError:` with no record. The finder's detector lists 4 such sites at round 3's head: `_read_reply`, `_read_stores`, `_bootstrap` and `run_worker`. Counting them lifts the recorded 54 in `dev/audit/config/class_ratchet.json`, a raise this group was told not to make. Carry: dismissed: kept on the open issue #4557 for the orchestrator's ruling
- Not built, no text of theirs being found on origin: D3-s1-01, D3-s3-02, D3-s3-03, D3-s3-04, D3-s3-05 and D9-s3-03, which the plan of record lists for this group. Carry: dismissed: no text on origin to build from

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
