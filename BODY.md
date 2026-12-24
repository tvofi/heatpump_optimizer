Part P2 of R12-MOVE-M2-SOLVE-PIPELINE (design approved at `32d7aaa00049c78598d5377cca436ce3d920af26`): the fuse guard's wiring into the scheduled solve is pinned (D3-s1-02, round 12). Tests only; no production line changes and no coordinator slot is held.

Three checks in `tests/features_cycle.py` drive the real `_solve_record` with a 22 A one-phase fuse (5.06 kW) and read the lowest per-step ceiling handed to the solver: 8 kW and 2 kW of house load with the guard on, 8 kW with it off.

No issue closes here: a search of the issues for the finding id, and the members of the class roll-up, name no round-12 issue for it.
Refs #4731: the class roll-up; its members stay open.

When P3 moves the ceiling into its solve record, both ledger pins move with it: a condition the design verdict already sets on P3 (its item 7).

## Head

`274e7467c4f6aadbfc99977efcae0aebb680da4c`, on the round-12 stack `740a5e5f5e578543ec35194c3b8c7b0c1f1e7742` (`handoff-wip/r12-stack-next`), the base of every reading below. Taken 2026-12-24.

The branch was cut from `fb6a588c058e4b158c722fd3b3b536848c872b94`, an earlier form of a commit the stack holds rewritten. The merge conflicted where the two forms differ (`hold` in `pump_arbiter.py`, its check in `tests/features_actuation.py`, three ledger pins of lines that are gone); the stack's form stands in each. `git diff --stat 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742 HEAD` lists this group's three files and nothing else.

## Mutation proof

The finding is a gap in the tests, so each check is proven against a mutant of `_solve_record`. By hand, one exact replacement per copy of the tree, then `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`:

| mutant | over the fuse, want 0.0 | below it, want 3.06 | guard off, want None | red |
|---|---|---|---|---|
| none | 0.0 | 3.06 | None | 0 of 17 |
| clamp removed | **-2.94** | 3.06 | None | 1 of 17 |
| flag negated | **None** | **None** | **0.0** | 3 of 17 |
| house load dropped | **5.06** | **5.06** | None | 2 of 17 |

Two ledger pins under `tests/mutation_ledger/killed_by/coordinator.py/`, each re-verified by `python3 tests/mutation_table.py --anchor '<anchor>' --scripts tests/features_cycle.py`, which reads `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced`:

- `HeatPumpOptimizerCoordinator._solve_record CLAMP_DROP 78aeaf6a`: the clamp removed.
- `HeatPumpOptimizerCoordinator._solve_record BOOLOP e811d77f`: `and` becomes `or`, so the flag no longer decides. The inventory has no operator that negates the flag, and the ledger refuses a pin for a site it does not draw, so the flag's pin is this mutant; the negation itself is the by-hand row above.

## Null control

The unmutated row: all three checks pass on the base's production code, which this diff leaves byte-identical (`git diff --quiet 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742 HEAD -- custom_components` exits 0). The ledger's own null control, a comment-only edit, survives `tests/features_cycle.py`.

## Figures

- Ceilings, reds and check counts above: `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`
- Unpinned mutation sites, 534 with the two pins, under the ratchet base's 539: `python3 tests/mutation_table.py --anchor '<anchor>' --scripts tests/features_cycle.py`, first line.
- Scope against the base: `python3 tests/closure.py select --diff 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742 --workdir <dir>` selects `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py` and `tests/features_cycle.py`. Run at this head: 27 classes with 0 failed; 1 of 485 failed (answered under `## Red checks`); all 3301 passed; all 17 passed. `python3 tests/structure.py` passes.

## Red checks

- `tests / mutation`: red at earlier commits of the stack below this diff, whose sites have since been pinned. No cheaper detector is owed: the pre-PR check predicts it before the push.
- `governance / wave-script`: red at the stack's commit `81a35b0c` only (`UNRECORDED-BARRIER: N-instrument-locator`, a register row of another group). This diff touches no register file. The cheaper detector exists: `fold_ledger.py check`, run before the push.
- `tests / closures`: red at the stack's commit `f57c260316` only (`UNDER-SCOPED: tests/features_model.py`), which `closures-autofix` repairs. This diff adds no file that a closure must list. No cheaper detector is owed: the lane is the measurement.
- `python3 tests/doc_claims.py`, run here: one failure of 485, the comment ratchet on a sentence in `tests/features_plan.py` ("What the live half never reads, so a move of it must"). The sentence stands on `main` at `b3809bfe`, and this diff does not touch the file. At this branch's earlier base the same script passed whole. The ratchet is itself the cheapest detector.
- `arch-score / arch-score`: red on the rise of `coord_footprint` that `r12-fix-actuation-step`'s body answers, until the stack merges. This diff has no production line, so it moves no metric.

## Forward-carry

none

## Friction

none

## Approval

None is claimed or asked here. This group changes no policy file; the `dev/governance/dimensions/D15.md` edit in the range against `main` is #4909's, and its approval is the owner's review there.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
