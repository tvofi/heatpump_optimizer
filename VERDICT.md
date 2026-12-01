Fix review: merge dae647a90a8d5f580b8d3e443379037189420051

bus-nonce: 63cea1659e00153146a8b6cb8ebbc028

Round 1 (first review; review scope full). Head dae647a90a is an automatic `ci: merge main` over the body's named head 8656f8ffb3; `review_carry.py 8656f8ffb3 dae647a90a` prints CARRY.

Note: stale-figure: the body's `lines` figures (105462 at the head, 105813 on main) predate later main merges; at this head `features_freeze.py --record`'s field reads 106526 = `wc -l tests/features.py`, against 106894 on origin/main, so it is still a cap lowering. Carry: dismissed: paperwork, the manifest equals the measured line count at this head

Note: stale-body: Carry 1's premise "#3845 is not on main at this merge base, so the script does not exist" no longer holds at this head: #3845 merged 2026-11-30T15:34Z and tests/features_surface.py is in this head's tree; the R11-OWNER-FROST-HOLD span is still in tests/features.py (line 91858). The own-group `Carry: R11-ARBITER-PLANT` rests on the design's section 6 routing the move by an orchestrator `roster_edit.py mark-carry` that has not been made (the roster on `handoff/audit-r11-roster` still lists 788ffda3 under R11-ARBITER-PLANT); read as a pending orchestrator action, so a note (C5, a carry route is paperwork), not `carry-missing: own-group`. Carry: R11-ARBITER-PLANT

## Findings

- Follow-up: three reviewer-built mutants of `_global_reads` in dev/audit/harnesses/features_freeze.py survive every copy control and the live check: M10 (parameters not treated as local), M11 (nested def/class names not treated as local), M12 (`- _binds(node)` dropped from the resolution test). Each widens the set of globals a candidate reads, so it can only un-refuse a copy (lenient direction), never refuse a sound seam script; the live tree is unaffected (0 refusals under each). No control pins the guard's strictness for a copied def whose parameter or nested-def name coincides with a top-level binding of the seam script. Carry: dismissed: lenient-direction survivors of reviewer-built mutants on a dev/ guard; each mutant can only under-refuse, and none changes the guard's result on the live tree

## Evidence

- CI: `merge_train.py classify dae647a90a… --pr 3973` printed `GREEN dae647a90a8d5f580b8d3e443379037189420051 pending: none red: none` (rc 0, ev/classify.txt). No red at this head, so no `## Red checks` answer is owed by this verdict; the body answers the earlier `gate` and `tests / closures` reds.
- Merge with main: `git merge-tree --write-tree origin/main dae647a90a…` exit 0, `LEDGER-MERGE: resolved tests/closures.json` (ev/move_identity_mergetree_carry.txt).
- Roles drift: `git diff $(merge-base)...origin/main -- dev/governance/roles/` empty.
- VERSION, manifest version, RELEASE_NOTES.md: untouched three-dot from aab57f4d16.
- `python3 dev/audit/harnesses/features_freeze.py --check` at the head: `FEATURES FREEZE: HOLDS (0 refusal(s))`; it reads every tests/features_*.py including tests/features_surface.py, so the enumeration rule returns no open seam at this head.
- `tests/structure.py`: STRUCTURE RATCHET PASSED. `tests/env_drift.py --all`: NO UNCLAIMED DRIFT (56), NO STALE FIXTURE (56); no claim file touched.
- Guard mutation proof (ev/guard_mutants.txt, driver ev/guard_controls_driver.py = the four entities.py freeze checks re-stated over the module): unmutated all PASS. M1 fails copy+tree; M2, M3, M4 fail live+copy+resolution; M5 fails resolution only; M6 copy+resolution; M7 tree only; M8 copy only; plus my M9 (no reference texts) fails copy+resolution+tree. Every body mutant M1–M8 dies on the checks the body names. Survivors M10–M12 under `## Findings`.
- The move: of tests/plants.py's 63 non-import top-level statements, 62 are byte-identical to a statement in tests/features.py or tests/features_plan.py at the merge base; the one other is the module docstring. Neither tests/features.py nor tests/features_plan.py at the head still holds any of them.
- Moved-body mutant (mine): `_ds_plan` in tests/plants.py returning an empty plan, `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: rc 1, 3 FAIL lines then `IndexError` (ev/ds_plan_mutant_features_plan_tail.log); restored. The body's `_pa_run` mutant through features_block.py and the full two-ends features.py comparison were not re-taken; CI's fast shards ran both scripts green at this head.
- Figures not re-derived: the Acceptance prelude census (design-ref spike instrument at 3a7469572f, out of tree, as the body discloses) and the import-probe null control.
- Finder's harness: none named (refactor group with no issue); the guard's controls in tests/entities.py are the committed harness.
- Architecture: `arch-score` check success; no file under custom_components/ changes; no actuator path (step 16 n/a).
