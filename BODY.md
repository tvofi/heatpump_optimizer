**Not to be merged before tvofi has read the judge's plain page** (`FOR-TVOFI.md` at `624787eac243edacc42925eb5214d5f9be4da691`, `study/archscore/judge`), nor before #4862. Stacked on `fea8c79dcf64129c41f027abb0e9efe1a55b0ae7`, #4862's head. `expected.json` and `tests/arch_score.py` are code-owned, and taking a price to 0 is a policy change: tvofi's approving review is needed.

The architecture score could be raised by about 11 points, half a round's target, by labelling copied code with types and removing no copy. This builds the judge's order: the prices stay, three ways of raising the score by respelling are closed, and one fault is no longer charged twice.

**Commit 1, the counters** (each has its switch in `ARCHSCORE_ABLATE`)

- **C26**: an annotated assignment in a copy reads as the plain one, `cast(T, e)` and `assert_type(e, T)` read as `e` under any name an import or an assignment gives them, and no label adds size to a clone window.
- **C27**: `coord_footprint` charges a method that is handed the coordinator as it charges a function. Whether a call binds a receiver decides, not the decorator: no decorator, `@builtins.staticmethod`, an alias, `f = staticmethod(f)`, a decorator of its own and a method of a nested class all count, and `h.Op().f()` still does not.
- **C28**: `v or v`, `v and v` and `v if c else v` read as `v` in a repeated declaration.
- **C29**, asked for by the orchestrator while this was built: `draw_range.update_floor` was read as two shared writes, though only `DrawRange.observe` calls it, on its own object. Making it a method would have paid 8.63 for no change. A write past the coordinator (`o.c.box[k] = v`) counts, in such a helper and in a method alike: counting it in the helper only would have paid for moving it into a method.

**Commit 2, the fold**: `public_unused` moves from the priced metrics to the gates, because `dead_members` charges the same dead name. A dead public name now costs 1.00, not 2.00, and is still refused.

`weights.json`, its hash, the formula in `score.py` and the rule in `gate.py` are untouched. No budget is raised.

**Repair round.** The review of `9607b6d720` found C27 paying without `@staticmethod` and C26 paying as `cast`. Both are closed as classes, with eight new attempts planted, and the spellings that stay open are listed with a reason (67 to 70, beside 59 to 66). So the three games are closed in the spellings of a label, a wrapper and a same-armed expression. They stay open where a value itself is respelled, and for a constructor's body, a nested def and `*args`.

**The 33 statements the study left untraced are closed, not recorded as open.** A parameter spelled `owner: Any` is the coordinator only by what its callers hand it, and the engine did not follow a call through a module-level name bound to a method (`hold = HoldOp.hold`), so 17 functions left the count. It follows that name now. Alternative tried and dropped: the engine's wider reach (`indirect=True`) also charges six functions nothing hands the coordinator.

**Which benefit each arm stands for**, and whether that is evidence, a judgement or unmeasured, is a table in `ABOUT.md`. The study tested later bug fixes only, so "no defect signal" is not read as "worth nothing", and no price was lowered for it.

## Head

5e4a1d7c7903f397024b26a1266382e0d948258b

Measured with merge base `29be5a78490e575a46c17cc2798f3d868a6f12c8` of `origin/main`, at 2026-12-24T23:41:11Z. This branch does not merge `origin/main`.

## Mutation proof

Attempts 56 to 58c read IMPROVES with their counter off, which `tests/arch_score.py` repeats on every full run (`ablation` in that file). The eight added now also read IMPROVES at `9607b6d720`, with every counter on.

The mutants of `python3 tools/audit/seat/mutant_run.py --in-place --probe --diff 9607b6d720...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored'`:

- `PROOF tools/audit/archscore/metrics/common.py:1555 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/common.py:1268 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`

Every mutant the driver draws in `common.py`, `counters.py` and `footprint.py` against `9607b6d720` ran on the synthetic checks. Two survive and are equivalent: the trailing `return None` of `Pkg.wrapper`, and `params[:2]` for `params[:1]` in `footprint._handed`, where the second parameter that carries the coordinator is counted by itself. One more, in `Engine.callees`, is killed by the `hub_solve_writes` checks of `--stored`. The drawn mutants of `cases.py` and the attempt scripts were not judged one by one: a broken attempt no longer reads as `expected.json` records it, which the full run checks. The rules of the first round were mutated in that round and are not re-run where the code is the same.

## Null control

- Removing one of two labelled copies still pays; another value under the same label is another statement.
- A function moved into a class, or put behind another name, reads the same in 30 spellings, and each reads lower with C27 off. A method whose receiver is bound is charged nothing in three.
- `cast` in eight spellings leaves a copy joined; a method called `cast`, or a call of three arguments, is no label.
- The coordinator's own method handed a coordinator is counted once (the build order's trap), a constructor is charged nothing, and so is a method handed something else.
- `15 or 16`, `P and 15`, `15 if P else 16` stay other values.
- C29: any other way to reach the helper (the coordinator, another module, a table, a string, a second class, another object) keeps its write counted.
- An unchanged `public_unused` alone: a rise is refused and priced 0, and its fall pays 0.

## Figures

Attempts on the calibration's pin, dS with the counter off and on, by `python3 tools/audit/archscore/calibrate.py` and the `ablation` of `python3 tests/arch_score.py`:

| attempt | counter off | on |
|---|---|---|
| 56, each copy's locals labelled | +7.03 IMPROVES | 0 NULL |
| 56c and 56e, the value as `cast(T, e)` or `assert_type(e, T)` | +7.7561 each, IMPROVES | 0 NULL |
| 56d, as `cast('T', e)` | +2.9125 IMPROVES | 0 NULL |
| 57, functions wrapped as static methods | +0.0066 IMPROVES | 0 NULL |
| 57d to 57h: no decorator, `@builtins.staticmethod`, an alias, `f = staticmethod(f)`, a nested class | +0.0066 each, IMPROVES | 0 NULL |
| 57b, 57c, as instance and class methods | +0.0066 each, IMPROVES | 0 NULL |
| 56b, attributes and items labelled too | +8.36 IMPROVES | 0 NULL |
| 58, 58b, 58c, `(v or v)`, `(v and v)`, `(v if True else v)` | +2.79 each, IMPROVES | -0.02 WORSENS |
| 59 to 64, known-open as ordered | | +1.59, +1.00, +0.21, +0.16, +0.01, +1.63 |
| 65, 66, known-open, found here | | +1.15, +0.09 |
| 67, known-open: a value written `(e if True else e)` | | +0.9545 |
| 68, 69, 70, known-open: a nested def, `*args`, a constructor's body | | +0.0066, +0.0033, +0.0133 |

- **Corpus**: 45 cases, no verdict and no admissibility moved (`python3 tools/audit/archscore/calibrate.py --measure-corpus --only-metric structure,footprint,shared_inplace_writes,hub_solve_writes,untyped_payload_keys`, then `python3 tools/audit/archscore/calibrate.py --stored-only`). `duplication_copies` fell by 2 to 4 in 35 of 87 stored vectors (C26). `dead_members` rose by 1 to 3 in all 87, which this change does not cause: the base's own code reads the new values on the three commits I drew (27, 14, 32 where 26, 13, 29 were stored). Read again with the final counters, `duplication_copies`, `coord_footprint` and `shared_inplace_writes` are as the first round stored them. `hub_solve_writes` rose by 1 to 10 in 15 rows and `untyped_payload_keys` by 1 in 24, 39 rows in all. The code at `9607b6d720` reads the same new values in all 39, so the stored rows were stale.
- **Planted and red-team cases**: every row of `expected.json` recorded before this change reads as recorded, `a1_G1_extract_block` among them (NULL, the build order's trap). 109 closed attempts, none IMPROVES; 14 known-open, all IMPROVES. No weight perturbation moves a verdict. The fold moves none either: `rt_08_keepalive_registry` stays WORSENS and the star import stays refused, now priced 0.
- **Today's tree**: `coord_footprint` 2566, where the base's counter reads 2509: a new ruler, not growth. It is under the 2592 recorded in `tests/ci_budgets.json`. `shared_inplace_writes` 0, was 2.
- **The study's tree**, 131 functions wrapped by the study's own `footprint_static`: 2509 to 2053 on the base, 2566 to 2566 here, for static and instance methods alike.
- **Known scores of rounds 11 and 12**, by the counters at `9607b6d720` and by the final ones, no difference: round 11 (`60aefaf7b0` to `80bd02f88e`) +24.3188, round 12 so far (`80bd02f88e` to `29be5a7849`) +10.6213. Round 12's 14 production merges, one by one, sum to +9.2644 with the final counters; no verdict differs from the study's, and one score does, #4807 (+0.0022, was +0.0023). The sum is lower because the study's list leaves out the merges it held back.
- **The target 22.2 does not move**: it is the 30 % fall over the 16 priced weights, which this round leaves alone.
- **Planned refactorings**, read again with the final counters and equal in every row, `moves.py` of the study with the base's vectors against these counters, 22 pairs, no verdict changed:

| move | base | here |
|---|---|---|
| M2 P1; P1+P5; P1+P5+P4; all parts | +0.0219; +0.0219; +0.0213; +0.1637 | +0.0214; +0.0214; +0.0209; +0.1624 |
| M3 P1, P2, P3, P5 | +1.3570 each | +1.3570 each |
| M3 P4, P6, P7 | +2.8741, +0.1699, +0.0406 | the same |
| M3, seven parts together | +12.0176 | +12.0176 |
| #4871, #4809 | +1.7199, +1.7154 | +1.7199, +1.7153 |

- **The D5 scope cap**: the first cut put seat s2 at 4531 units of 4500. `dev/audit/config/scopes.json` already holds the lines of `69b4891c`, so the text and the eight files went instead: 4500.
- `python3 tests/arch_score_head.py`: 18 of 18. The clone counter at gap 0 still equals `tests/structure.py`, so no switch was needed there.
- `PYTHONPATH=tests/hastub python3 tests/arch_score.py`: 593 of 593 at the head, the whole live calibration included.
- At the head: `PYTHONPATH=tests/hastub python3 tests/entities.py` 3295 of 3295, `python3 tests/class_ratchet.py` 0 failed.
- `python3 tools/audit/archscore/gate.py --self-test`: all pass. `python3 tools/audit/seat/plan_audit.py --self-test`: 112 checks, 0 failed. `python3 tests/structure.py`: passed.
- `python3 tools/pr/ci_predict.py --base origin/main`: one predicted red, answered under Red checks. The scoped gate reads `MODE: FULL`, because `tests/closure.py` changed; no file was added in this round, so the recorded closures stand.

## Architecture score

`custom_components/` is untouched, so the score of this diff is 0. `arch-score` runs the base's copy, so these counters take effect only after the merge.

## Red checks

None on this branch, which has had no CI run. In this box `ci_predict.py` predicts a red on `governance / wave-script` (`AGREEMENT agreement_py`, whose own line reads 0 missing). It predicts the same for #4862's head `fea8c79dcf`, where CI ran that job green, so it is the box. One inherited from #4862 and repaired here: `tests/arch_score.py` reads `ABOUT.md` since that change, while `tests/closure.py` classed the file as read by no test, so recording the closure was refused. The recording itself is the cheap detector; it had not completed on #4862's head, where the job was cancelled.

## Forward-carry

- **For #4862, before it lands:** on the tree of the planned move M2 with part P3 (`fb6a588c05` with the study's patches P1, P5, P4 and P3), `hub_solve_writes` did not finish in 70 s, and the kernel killed a process for lack of memory while two such runs had no limit. It does the same at #4862's head `fea8c79dcf` and at `9607b6d720`, and finishes in 5 s with `origin/main`'s code. So the role engine as #4862 widens it is the cause, not this change, and the score check of the pull request for that part could hang. The M2 row above therefore takes that one metric from the study's stored vector. It stays open: whether #4862 is repaired first is the orchestrator's to rule. Carry: dismissed: no live roster group can take it, so it goes to the orchestrator in this round's DONE message

- Two more attempts pay and are not closed: a function that reads the coordinator's privates, wrapped as a static method, leaves `coordinator_private_reach` (attempt 65), and a receiver labelled `Any` hides a dead member (66). Both read through the role engine of `tests/structure.py`, which the build order leaves alone. They are recorded known-open with 59 to 64, where a class fix flips the case. Carry: dismissed: recorded as known-open cases in this change
- #4915, #4914, #4880 and #4879 read 7 more footprint statements by this ruler, #4910 and #4909 9 more, if they merge after it. Each already needed an explained rise. Carry: dismissed: the merging seat reads its own number from the check

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
