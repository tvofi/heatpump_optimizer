Fix review: merge dce744d5af288d2049d784925cfcc224fd717e95

Delta review of #4841 from a6a0a90d2398abd0a46930b789c4ddd263dbe36f, which has a merge verdict (`probe/pre-4841-a6a0a90d`). The only new commit is the merge of main ed93672c04138000de371b57df5c5c09f228bab3. Its hand resolution in `tests/entities.py` is sound.

pending-ci: gate. The cloud run at this head was queued or in progress when this was written.

## The resolution

- One conflict, in `tests/entities.py`: both sides added checks at the same anchor. The resolution keeps the branch's block (`_rerec_drive`, its two checks) and main's block (`_CLOSURES_CAP` and its check from #4840), both whole. Apart from the three conflict markers, the merge adds one line, the `)` that closes the branch's last check, which the two sides had shared (`ev/remerge_diff.txt`). Nothing is lost from either side and no logic is added.
- `tests/closures.json` was resolved by the ledger merge driver; its part of the pull request's patch is unchanged.
- The pull request's own diff, compared before (merge base 7aaeca63f471) and after (ed93672c0413) with index and hunk-position lines left out, differs in three lines of trailing context in `tests/entities.py`: main's new block now follows the branch's. No added or removed line differs.
- `git range-diff` prints every non-merge commit as unchanged (`ev/range_diff.txt`). `review_carry.py` answers FRESH-REVIEW because the merge is not git's automatic one, which is what this delta review answers (`ev/review_carry.txt`).

## Findings

None new. The findings of the earlier rounds were resolved at a6a0a90d, and no line they concern moved.

Note: ratchet-red: the red `code-ratchet` of the last cloud test came from main and was repaired there by #4874, whose merge 0c3dbf01df4c is an ancestor of this head. This seat did not confirm the ratchet itself: see "not run". Carry: dismissed: repaired on main and judged by the cloud test at this head

## Evidence

- RESULT 12 checks of `tests/entities.py` selected, 0 failed, at this head: the 11 of the last round and main's `the closures job's limit clears its longest projected re-record` (`ev/lazy_head.txt`). The instrument is the earlier reviewer's; I added that one label.
- RESULT `git merge-tree --write-tree` against main ed93672c0413: exit 0.
- `VERSION`, the manifest, `RELEASE_NOTES.md`, budgets and goldens are not in the pull request's diff.
- Main's changes since the reviewed base do not touch `tools/ci/prelude.py`, `tools/pr/merge_main_bot.py`, `ci.yml`, `main-cancel.yml` or `merge-main.yml`, so the mutation and self-test results at a6a0a90d stand; they were not repeated.
- Not run: `tests/structure.py` (cut at 100 s on a loaded machine, no result), a full `tests/entities.py`, the gate.
