Fix review: merge 8cb88dbb2f0d8e06a1123d45e187c3822b801a20

Round 5 of the records, a delta on `d9aef6a22e`: one commit, `HANDOVER.md` and `RULINGS.md` under `dev/programme/`, 7 lines in and 8 out. No code, test or harness moves. From the fourth round `fix-review.md` owes a re-cut; none is asked here, since this delta only answers notes and leaves none open.
The brief gives no bus nonce, so there is no `bus-nonce:` line.

No new finding, and no note.

## The three notes it answers

- Earlier note 1, #5042 and #5048: resolved. GitHub has both as merged, each with merge commit `9b111749ab`, which is on `main`; #5042's head `8c190ab5ae` reached `main` with that merge and was not there before it, so "together" is right. #5041 is merged as `f0bc7a277d`. The comment of 18:37Z on #5048 opens `Fix review: merge 52fc2a7f85...` and replaces the carried verdict, so "stands on its own delta review" is right. The statement that automatic merging waits for its trial run was there before and is kept; I did not check it against the repository's settings.
- Earlier note 4, `seat_comms.sh`: resolved. No file of that name is tracked at this head or on `main` at `0d0f03a973`, and the script's own header reads "PROTOTYPE (out of tree". The words stand inside the orchestrator's reading, outside the owner's quote.
- Earlier note 5, the one-source-of-truth entry: resolved. It now says that all three changes are still to be merged. No commit on `main` since the merge base `112bd310b5` touches `fixer.md`, `D7.md` or `architect-planner.md`, and no open pull request names the work in its title or branch. For the card test I looked at those titles and branches only.

Earlier notes 2, 3 and 6 were not in this commit's scope and stand as recorded, with their carries. Nothing else moved in the delta. No owner quote changed.

## Checks at the head

| check | result |
|---|---|
| `policy_lint.mjs` | 0 errors, exit 0 |
| `closure.py no-copies` | exit 0 |
| `tests/entities.py` | 3498 checks passed, exit 0 |
| `git merge-tree --write-tree` against main `0d0f03a973` | exit 0, no conflict |
| `git diff --check` on the delta | clean |
| added lines of the whole branch: machine path, mail address, session link | none |

No opinion on a person is in the delta. Not read here: the red history (boxlint). No mutation proof or finder's harness applies: the diff changes no behaviour.
