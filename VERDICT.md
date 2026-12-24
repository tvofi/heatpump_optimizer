Fix review: merge f0120c095dea2917121b03e7d61af60ac6f88adf

bus-nonce: 7103d6d774a4e6d01bf98edc18d59c23

pending-ci: gate

A delta from 84d758181f660e157d983181df6d8ce2400ad6d0, the head of the last verdict (merge, `probe/pre-4872-84d75818`). Another reviewer wrote that one; I read it and re-ran none of it except `tests/structure.py`.

## What changed

- 5851acdeecc8 brings the reviewed head onto the branch: tree for tree that same commit.
- f0120c095dea merges main f9d635d981b8. It is git's automatic merge, tree for tree, with no hand edit.
- The pull request's own patch is unchanged, line for line, but for one recorded figure in `tests/structure_budgets.json`: `class_excess_loc` reads 16306, not 16307. Main's own figure moved from 16326 to 16325 in the same step, so this pull request still lowers it by 19.
- It merges cleanly with main 9e8d9ab5f87b.

## Checked on this head

- Main's step (#4851, #4782, #4897) also edits `coordinator.py`, in four places: the factory reset's store reads and writes, and the fuse advisor's read. This pull request's added lines call no store method, so the changed store reads do not reach them.
- `tests/structure.py`: STRUCTURE RATCHET PASSED. It measures 16306, 7381, 21452 and 24 for the four recorded rows this pull request lowers, each equal to its record.

## GitHub at this head

Read at 2026-12-24T01:24Z: 19 check runs succeeded, 11 were skipped, 13 were unfinished and one, `gate`, failed. Its only failure line says that another run at this head is still being judged and that its gate decides. That is a deferral, not a finding. The fast shards, `replay`, `coverage`, `mutation` and `closures` were among the unfinished.

Not run: `tests/entities.py`, `tests/features.py`, `tests/features_model.py`, `tests/stress.py`, the mutation table, the closure derivation, the full gate.

## Notes

None.
