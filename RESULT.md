Fix review: merge 34f4e108b4a771d5041502b6da7d62cbda77ea13

# review-r13-ci-time-closures-delta

Delta only, on the `merge` given at a2d563d0244d7c64c81a17beaae706b260087edb.

- **The diff is that comment and nothing else.** One commit on a2d563d024, one file, `tests/entities.py`, 3 lines for 3. Both versions parse to the same syntax tree, so no code moved.
- **The comment is true of `.github/workflows/tests.yml` at this head.**
  - `closures-shard` queries the artifacts API by name (`closure-recordings-tree-$TREE`), with `actions: read`.
  - `closures` makes no API query and has no permissions block of its own. It downloads the shards' artifacts and joins them.
  - At the base `9fdad610b6` the same query stood in `closures`, so "did so before it only joined them" holds.
  - `ci-ratchet` reads its window by name through the same API (`ARTIFACTS_URL` in `tests/ci_ratchet.py`), with `actions: read`.
- **`tests/doc_claims.py`, run whole at both heads:**
  - 34f4e108b4: exit 0, all 493 checks pass.
  - a2d563d024: exit 1, 1 of 493 fails. It is the 40-word check, and it names this sentence ("Round 9 added two READ-ONLY widenings, each argued where it is used: ...").
- `git merge-tree` against main `1a7fac2950` is clean.

Not done here: `tests/entities.py` was not run again, because its code is unchanged. The checks on GitHub were not read. When I looked, PR 5053 still stood at a2d563d024, so this head has yet to be pushed to it.

## Notes

1. `comment`: the line that starts with `ci-ratchet` is 119 characters long, because the text was not wrapped again. No check refuses it.
   Carry: dismissed: layout only
