Fix review: merge 517410fc8fe15f92ed50c49b35715d6ae8eb7867

bus-nonce: 4426fefdcd54d9855ca66d2d70d67919
pending-ci: gate

Delta review of 2ad32b993aa3..168acf8e0e21, on top of this reviewer's signed merge verdict at 2ad32b99 (`probe/rev-4897-e53f33f1`), whose content is carried. The delta is two merges: main b91f022a, then #4853 at 27de281a.

## The live head 517410fc is that head with main merged in (`ev/delta_517410fc.txt`)

- It adds two merge commits. The first brings 168acf8e into the branch and has the same tree. The second merges main 957fc661 and is exactly git's automatic merge, without a conflict.
- **The pull request's own patch is unchanged**: its patch-id is the same at 168acf8e merged with main 5edddfc2 and at this head against its merge base, ledger rows and budget file included.
- `review_carry.py` answers FRESH-REVIEW because #4853's change counts as this branch's own at 168acf8e, where main did not have it yet, and as main's here.
- Everything below was measured at 168acf8e or on its trial merge with main 5edddfc2, and carries.

## The resolution keeps both sides (`ev/merge.txt`)

- **`store.py` combines the two changes in the one line that needed it.** The duty ledger's row now carries this pull request's `ahead_told=True` on its start time and main's `STORED_VERDICTS` for its verdict. The imports follow: `stored_instant` and `STORED_VERDICTS` are in, the unused `VERDICTS` is out.
- **The four test files keep both blocks whole.** The hand edit in them is only the removal of the conflict markers.
- **Nothing else changed.** Measured against today's main 5edddfc2, the pull request's own product change is the reviewed one, line for line, but for that one schema line. Its test change differs from the reviewed one by a single blank line.
- The budget file ends one below main in `class_excess_loc` and equal in `module_excess_loc`. No row is raised.
- It merges with main 5edddfc2 without a conflict. #4853 is on main with one more merge commit than the one merged here; that brings no conflict either.

## Run by this reviewer, on that trial merge with main 5edddfc2

- `tests/finite_boundary.py`: rc 0. It drives the store's block, the peek and the solver's prices, so both sides' arms ran together.
- `tests/structure.py`: rc 0. `closure.py no-copies`: see `ev/merge.txt`.
- Mutation pins: 559 unpinned sites on main and on the trial merge, none added.

## Cloud tests

All on 168acf8e merged with main, so on the tree of this head (3b251de98836) or on that with a newer main (0bd38e01).

- **Passed:** `tests/stress.py` in full (`ciproxy/4897-168acf8e-d`; 63.70x against a budget of 68.54x). Its twin run on plain main failed 7 checks; those lines are main's own.
- **Passed:** `tests/finite_boundary.py` in full, 153 checks (`-c3`); `class_ratchet.py` and `deployment_shape.py` (`-c2`); eleven scripts of group 2 and `structure.py` (`-b`, `-e`); the pin check with `--max 0` (`-e`).
- **No result:** `arch_score_head.py`, `boost_drift_replay.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs` and `harness_headers.py`. The cloud machine could not import homeassistant (`-c2`). Their rcs are reported separately.
- The `golden.py` red of the older run at 465a35b9 was shown not to be this pull request's (`ev/golden_control.txt`).

## Not run

- `tests/features_inputs.py`, `tests/features_model.py` and `tests/features_surface.py`, three of the four merged test files; `tests/entities.py` and the full gate. No cloud result for them was on origin when this was written. The fixer reports the scoped scripts green; this reviewer did not run them. pending-ci: gate

## Findings

- Note: test-gap, from the verdict at 2ad32b99: taking the in-flight mark off `async_peek` leaves the checks green. `ev/peek_migration_arm.py` is a working check for it. Carry: R12-SEAM-store
