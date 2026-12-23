Fix review: merge c13ba7ea31f5d6084e2b9c70264e98cc4acc64f8
pending-ci: gate

Round 2 of this pull request, delta scope: `git diff 211b9612 c13ba7ea`, which is a merge of main at ed93672c04 plus three authored commits (6923f294d1, 6339f3a233, c13ba7ea31). The head was re-read before publishing and had not moved.

## The prior block

1. **A breach notice never ends once the mode stops solving: resolved.** `plan_breach.breach_of`, the one reader behind both sensors and both notices, takes the published payload and answers `None` outside `const.SOLVING_MODES`.
   The reviewer's `release_modes.py`, unchanged, at both ends:

   | mode | notices before | after, at 211b9612 | after, at the head | space figure at the head |
   |---|---|---|---|---|
   | off | 2 | 2 | 0 | absent |
   | comfort | 2 | 2 | 0 | absent |
   | boost | 2 | 2 | 0 | absent |
   | economy (null control) | 2 | 0 | 0 | 0.0 K |
   | auto (null control) | 2 | 0 | 0 | 0.0 K |

   All three asks of the block are met: the notices clear, the attributes go with them, and a check in `tests/features_surface.py` drives a raised notice through every member of `const.OPERATION_MODES` with the limit still set. The body's null control has the mode row.
   Carry: dismissed: resolved at this head

## Verified

- RESULT matrix (the fixer's harness): 80 cells, 0 bad, 56 with a notice; 30 mode cells, 0 bad. With `--every-mode`, 18 bad: every cell of off, comfort and boost, none of auto or economy.
- RESULT mutation, my own mutants, `tests/features_surface.py`: the head passes all 894. The mode gate removed from `breach_of` fails 2; `coordinator.py:2275` deleted fails 5; `optimizer.py:4999` with its result dropped fails 3.
- RESULT finder v_fuse (sha1 dc5e6dff39): cells_where_a_surface_names_it 4 of 4 at the head. RESULT finder fuse_breach_surface (sha1 3693d0c4ed): entities_differing_total 1 at the head. Both 0 at the base, from round 1, not re-taken.
- The five coordinator sites that spelled the two modes read a constant of the same two values; no behaviour moves there. Both callers of `breach_of` (`issues.py`, `sensor.py`) pass the payload, and the unload path still passes `None`.
- RESULT env_drift --all against ed93672c04: 57 scenarios, no unclaimed drift, no stale fixture.
- RESULT at the head, exit 0: `doc_claims.py` 478 checks (the red of the reviewed head, repaired by typing `entry`), `entities.py` 3259, `typing_ruler.py`, `class_ratchet.py`, `structure.py`.
- Budgets: class_excess_loc, max_class_loc and module_excess_loc each equal their measured value. The class rows fall because a rationale repeated in comments at two mode gates is now stated once at the constant. The merge's own rows already held without that, so it hides no growth.
- `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` are untouched. `git merge-tree` onto main d92805c868 exits 0.

## Notes

- Note: ledger: three `GUARD_OFF` rows (`async_set_mode`, `_file_lead_predictions`, `_predicted_next_room_temp`) were removed because their line text changed, and are not re-pinned here. The body names them and leaves them to `mutation-autofix`. I did not drive them. The `mutation` lane is therefore expected red until that commit lands, and the merge waits for it.
  Carry: dismissed: mutation-autofix pins them on this pull request
- Note: text: the notices still say only "clears when the plan recovers". That is true but not complete, since leaving Auto or Economy clears them too; the README says both.
  Carry: dismissed: the sentence is true and the README is complete

## Not covered

No CI run existed at this head when this was written, and I did not run `tests/features.py` or the full gate.
