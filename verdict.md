Fix review: merge 5f7bda8815c4a592924f1a22be037e35e1dc8f90

bus-nonce: 3bb17dea6b3997dc5ebe2a26c451dc7f
pending-ci: gate

## Scope

This is a delta round from the last merge verdict, `Fix review: merge 1d64b7fbfd4e596e8408f60dd902849c3da48ec7` (probe/rev-3897-fc82353f). It is this PR's tenth dispatched review: nine probe returns precede it. `review_carry.py 1d64b7fbf 5f7bda881` prints `FRESH-REVIEW`, because `d992f5d0a32ad1a83063549300770a15567e3ffd is not the automatic merge of its parents`. Its conflict was `pump_arbiter.py`. So I reviewed the delta (fix-review.md step 12): the PR's own three-dot diff at 1d64b7fb (base b34a7a2386) against the one at 5f7bda88 (base 7a9d34db47), plus the merge resolution `d992f5d0a`.

## Evidence

- Delta of the PR's own diff, file by file (diff of the two three-dot diffs): `arbiter_record.py` gains main's #3883-part-2 field `swaps: flow_anchor.SwapLog = field(default_factory=flow_anchor.SwapLog)` and main's comment; `pump_arbiter.py`'s removed `ArbiterState` carries the same field. `tests/structure_budgets.json` `module_excess_loc` is 21589 -> 21575, with `recorded_at` left at main's value. `tests/closures.json` adds `arbiter_record.py` to `tests/features_surface.py`'s closure (b094e2873) and changes timings. `tests/case_closures.json` is re-indexed. No other file's PR diff changed, and no `coordinator.py` line changed.
- Merge resolution `d992f5d0a` (ev/merge_d992f5d0a_resolution.diff): the merged `pump_arbiter.py` against its branch parent is exactly main's base..main change to that file (docstrings, plus `held.swaps.take(...)` in `_note_pass`), with the field moved into `arbiter_record.ArbiterState`, which `pump_arbiter` re-exports. `git grep 'pump_arbiter.ArbiterState|.swaps'` finds no reader that the move breaks: `diagnostics.py:380` reads `pump_arbiter.state_for(c).swaps`.
- Mutation proof on the resolution: R11-OWNER-STEP-KICK block of `tests/features.py`, run with `features_block.py` and an emitted prelude, from `# --- R11-OWNER-STEP-KICK` to `# --- R11-SEAM-learners`. At the head: `ALL 13 FEATURES BLOCK PASSED`. M1, the `swaps` field deleted from `arbiter_record.ArbiterState`: rc 1, `AttributeError: 'ArbiterState' object has no attribute 'swaps'`. M2, `held.swaps.take(...)` -> `pass`: `1 of 13 FEATURES BLOCK FAILED` (`STEP-KICK swap log: ...`). Both were restored, and the tree was clean afterwards (ev/stepkick_block_*.txt). Main's `dev/audit/harnesses/r11_owner_step_kick.py` reads identically at the head and under M1, so it does not drive the record. The features block is that resolution's pin (ev/step_kick_harness_*.txt).
- `tests/case_closures.json`: I decoded both index tables (`files` plus the indices of each script's header and spans) at main 7a9d34db47 and at the head. 317 of 320 entries are identical as file sets. The three that differ are all `tests/features_plan.py`: this PR's span (head only, 104 files), its header (+41 files), and main's MODE-LEGS span (+`arbiter_record.py`, `coordinator.py`, `frost_hold.py`, `supply_hold.py`). The 899-line textual diff is the re-ordered index list, not a change of meaning.
- `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`, rc 0 (ev/structure.txt). The raise rows are unchanged from the reviewed head: `class_excess_loc` 17187 -> 17201 and `max_class_loc` 7754 -> 7767. `module_excess_loc` 21589 -> 21575 and `seam_cut_total` 413 -> 412 fall.
- `python3 tools/audit/archscore/score.py --diff 7a9d34db47`: `Architecture score: dS +0.0011 IMPROVES`, `coord_footprint 2533 -> 2531`, matching the body.
- `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `env_drift.py --all` against origin/main: no fixture moved. Every non-may-drift fixture is byte-identical, every may-drift fixture `did not move here`, and the three-dot diff of both claim files is empty.
- `VERSION`, `manifest.json` and `RELEASE_NOTES.md`: the three-dot diff is empty.
- `git merge-tree --write-tree origin/main 5f7bda88` (main at 7a9d34db47): rc 0, tree 7bc7178b29 (ev/merge_tree.txt).
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- The steps 1-11 and 13-16 findings of the full review carry from the 1d64b7fb verdict: the production delta is main's field and its one call, both pinned above. No reviewed functionality is put at a risk that CI would miss.
- The rest of the CI state, the Raise justification under mandate 6893738184 and the earlier rounds' figures are cited from the prior verdicts and CI, not re-run (tvofi 2026-09-30).
- CI on this head: `merge_train.py classify 5f7bda88 --pr 3897` printed `WAIT 5f7bda8815c4a592924f1a22be037e35e1dc8f90 pending: gate red: none` on every run from 03:45 to 04:22 UTC (ev/classify_poll.txt), so no required check is red. The relay posts this verdict once `gate` is green at this head. The budget-raise-gate red is the raise's owed approval (`## Raise justification`, mandate 6893738184). Owed reds: none were red when classify last read the head, so no `## Red checks` answer is owed by this verdict.

## Findings

- Note: round-count: this is the tenth review dispatch of #3897, and fix-review.md owes a re-cut from the fourth. Rounds two to ten each followed a main merge's conflict, or the repair of one found at review, on an unchanged design. None was a revision of the fix. The re-cut is the orchestrator's call, not a block (C5). Carry: dismissed: the rounds are merge-train churn on an approved design, not fix revisions; the orchestrator holds the re-cut decision
