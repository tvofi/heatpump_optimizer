**Not to be merged before tvofi has read the judge's plain page** (`FOR-TVOFI.md` at `624787eac243edacc42925eb5214d5f9be4da691`, `study/archscore/judge`), nor before #4862. Stacked on `fea8c79dcf64129c41f027abb0e9efe1a55b0ae7`, #4862's head. `expected.json` and `tests/arch_score.py` are code-owned, and taking a price to 0 is a policy change: tvofi's approving review is needed.

The architecture score could be raised by about 11 points, half a round's target, by labelling copied code with types and removing no copy. This builds the judge's order: the prices stay, three ways of raising the score by respelling are closed, and one fault is no longer charged twice.

**Commit 1, the counters** (each has its switch in `ARCHSCORE_ABLATE`)

- **C26**: an annotated assignment in a copy reads as the plain one, and annotations add no size to a clone window.
- **C27**: `coord_footprint` charges a method that is handed the coordinator as it charges a function.
- **C28**: `v or v`, `v and v` and `v if c else v` read as `v` in a repeated declaration.
- **C29**, asked for by the orchestrator while this was built: `draw_range.update_floor` was read as two shared writes, though only `DrawRange.observe` calls it, on its own object. Making it a method would have paid 8.63 for no change.

**Commit 2, the fold**: `public_unused` moves from the priced metrics to the gates, because `dead_members` charges the same dead name. A dead public name now costs 1.00, not 2.00, and is still refused.

`weights.json`, its hash, the formula in `score.py` and the rule in `gate.py` are untouched. No budget is raised.

**The 33 statements the study left untraced are closed, not recorded as open.** A parameter spelled `owner: Any` is the coordinator only by what its callers hand it, and the engine did not follow a call through a module-level name bound to a method (`hold = HoldOp.hold`), so 17 functions left the count. It follows that name now. Alternative tried and dropped: the engine's wider reach (`indirect=True`) also charges six functions nothing hands the coordinator.

**Which benefit each arm stands for**, and whether that is evidence, a judgement or unmeasured, is a table in `ABOUT.md`. The study tested later bug fixes only, so "no defect signal" is not read as "worth nothing", and no price was lowered for it.

## Head

9607b6d7208e3d35e027687c5d8c01ae4be3c6ff

Measured with merge base `29be5a78490e575a46c17cc2798f3d868a6f12c8` of `origin/main`, at 2026-12-24T17:51:20Z. This branch does not merge `origin/main`.

## Mutation proof

Attempts 56 to 58c were written against the old counters and pay there. `tests/arch_score.py` repeats that on every full run by switching each counter off (`ablation` in that file).

`tools/audit/seat/mutant_run.py --in-place --probe --diff fea8c79dcf...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored'`:

- `PROOF tools/audit/archscore/counters.py:190 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/shared_inplace_writes.py:142 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`

Every mutant the driver draws in the six rule files (`counters.py`, `common.py`, `footprint.py`, `literal_clones.py`, `shared_inplace_writes.py`, `vector.py`) ran against the synthetic checks. These were run at `c67cc9c414`, the commit before the last, which only moves code and comments. The first pass left 25 alive; new checks kill them, and one guard that could never fire is deleted. Three survive and are equivalent: two trailing `return None` in `common.py` (`instance_of`, `bound_function`), and `n.values[1]` for `n.values[0]` where both are equal (`literal_clones.py`, `visit_BoolOp`). The drawn mutants of `calibrate.py`, `cases.py` and the attempt scripts were not run: a broken attempt no longer reads as `expected.json` records it, which the full run checks.

By hand, 19 single breaks of the new rules, each run on the synthetic checks (`footprint_methods`, `annotated_clones`, `literal_same_arms`, `shared_helpers`, `dead_public_names`): 19 turn a check red, and an inert edit none. The first pass left C26's main rule alive: the check's sample had a third statement whose window joined the copies anyway. The sample is two statements now.

## Null control

- Removing one of two labelled copies still pays; another value under the same label is another statement.
- A function moved into a class, or put behind another name, reads the same in eight spellings, and each reads lower with C27 off.
- The coordinator's own method handed a coordinator is counted once (the build order's trap), a constructor is charged nothing, and so is a method handed something else.
- `15 or 16`, `P and 15`, `15 if P else 16` stay other values.
- C29: any other way to reach the helper (the coordinator, another module, a table, a string, a second class, another object) keeps its write counted.
- An unchanged `public_unused` alone: a rise is refused and priced 0, and its fall pays 0.

## Figures

Attempts on the calibration's pin, dS with the counter off and on, by `python3 tools/audit/archscore/calibrate.py` and the `ablation` of `python3 tests/arch_score.py`:

| attempt | counter off | on |
|---|---|---|
| 56, each copy's locals labelled | +7.03 IMPROVES | 0 NULL |
| 57, functions wrapped as static methods | +0.0066 IMPROVES | 0 NULL |
| 57b, 57c, as instance and class methods | +0.0066 each, IMPROVES | 0 NULL |
| 56b, attributes and items labelled too | +8.36 IMPROVES | 0 NULL |
| 58, 58b, 58c, `(v or v)`, `(v and v)`, `(v if True else v)` | +2.79 each, IMPROVES | -0.02 WORSENS |
| 59 to 64, known-open as ordered | | +1.59, +1.00, +0.21, +0.16, +0.01, +1.63 |
| 65, 66, known-open, found here | | +1.15, +0.09 |

- **Corpus**: 45 cases, no verdict and no admissibility moved (`python3 tools/audit/archscore/calibrate.py --measure-corpus --only-metric structure,footprint,literal_clone_copies,shared_inplace_writes`, then `python3 tools/audit/archscore/calibrate.py --stored-only`). `duplication_copies` fell by 2 to 4 in 35 of 87 stored vectors (C26). `dead_members` rose by 1 to 3 in all 87, which this change does not cause: the base's own code reads the new values on the three commits I drew (27, 14, 32 where 26, 13, 29 were stored).
- **Planted and red-team cases**: every row of `expected.json` recorded before this change reads as recorded, `a1_G1_extract_block` among them (NULL, the build order's trap). 101 closed attempts, none IMPROVES; 10 known-open, all IMPROVES. No weight perturbation moves a verdict. The fold moves none either: `rt_08_keepalive_registry` stays WORSENS and the star import stays refused, now priced 0.
- **Today's tree**: `coord_footprint` 2566, where the base's counter reads 2509: a new ruler, not growth. It is under the 2592 recorded in `tests/ci_budgets.json`. `shared_inplace_writes` 0, was 2.
- **The study's tree**, 131 functions wrapped by the study's own `footprint_static`: 2509 to 2053 on the base, 2566 to 2566 here, for static and instance methods alike.
- **Planned refactorings**, `moves.py` of the study with the base's vectors against these counters, 22 pairs, no verdict changed:

| move | base | here |
|---|---|---|
| M2 P1; P1+P5; P1+P5+P4; all parts | +0.0219; +0.0219; +0.0213; +0.1637 | +0.0214; +0.0214; +0.0209; +0.1624 |
| M3 P1, P2, P3, P5 | +1.3570 each | +1.3570 each |
| M3 P4, P6, P7 | +2.8741, +0.1699, +0.0406 | the same |
| M3, seven parts together | +12.0176 | +12.0176 |
| #4871, #4809 | +1.7199, +1.7154 | +1.7199, +1.7153 |

- **The D5 scope cap**: the first cut put seat s2 at 4531 units of 4500. `dev/audit/config/scopes.json` already holds the lines of `69b4891c`, so the text and the eight files went instead: 4500.
- `python3 tests/arch_score_head.py`: 18 of 18. The clone counter at gap 0 still equals `tests/structure.py`, so no switch was needed there.
- `PYTHONPATH=tests/hastub python3 tests/arch_score.py`: 562 of 562 at `09526b6831`, the second commit. After it came the closure recording, more synthetic checks, the deleted guard, and eight variant attempts turned from files into rows of a table in `cases.py`. That full run was not repeated. At the head's code: `--stored` passes, the list of 204 cases is the same, and all 16 new cases, `a1_G1`, `a1_B8` and `rt_08` read as recorded, counters on and off. CI runs the whole again.
- At the head: `PYTHONPATH=tests/hastub python3 tests/entities.py` 3295 of 3295, `python3 tests/class_ratchet.py` 0 failed, `python3 tests/harness_headers.py` 112 of 112. The last failed once, on the CPU bound of `sysid_estimator_frontier.py` (283.6 s against 240 s) while the host ran three suites at once; idle, it passes here and at the base.
- `python3 tools/audit/archscore/gate.py --self-test`: all pass. `python3 tools/audit/seat/plan_audit.py --self-test`: 112 checks, 0 failed. `python3 tests/structure.py`: passed.
- `python3 tools/pr/ci_predict.py --base origin/main`: no red predicted. The scoped gate read `MODE: FULL` while the new case files had no recorded closure; `tests/derive_closures.sh --single tests/arch_score.py` recorded them.

## Architecture score

`custom_components/` is untouched, so the score of this diff is 0. `arch-score` runs the base's copy, so these counters take effect only after the merge.

## Red checks

None on this branch, which has had no CI run. One inherited from #4862 and repaired here: `tests/arch_score.py` reads `ABOUT.md` since that change, while `tests/closure.py` classed the file as read by no test, so recording the closure was refused. The recording itself is the cheap detector; it had not completed on #4862's head, where the job was cancelled.

## Forward-carry

- Two more attempts pay and are not closed: a function that reads the coordinator's privates, wrapped as a static method, leaves `coordinator_private_reach` (attempt 65), and a receiver labelled `Any` hides a dead member (66). Both read through the role engine of `tests/structure.py`, which the build order leaves alone. They are recorded known-open with 59 to 64, where a class fix flips the case. Carry: dismissed: recorded as known-open cases in this change
- #4915, #4914, #4880 and #4879 read 7 more footprint statements by this ruler, #4910 and #4909 9 more, if they merge after it. Each already needed an explained rise. Carry: dismissed: the merging seat reads its own number from the check

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
