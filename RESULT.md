COMPLETE

# fix-r13-ha-deps-2

**The decision.** Every finding of `review-r13-ha-deps-2` (`2ac74fe485`) is repaired: F1 to F5, N1 to N3 and P4. The switch still waits for a second review and the dry run of that review's part 5. No pull request was opened and the repository variable was not touched.

| line | ref | head |
|---|---|---|
| PR 1 | `handoff-wip/r13-ha-deps-pr1` | `b1b9164b92` (one commit on `bcf4edc21f`) |
| PR 2 | `handoff-wip/r13-ha-deps-pr2` | `0774e16136` (on `d1e272d047`, holds PR 1's new commit by a merge) |

The brief said not to touch PR 1. NOTE 1 of the inbox changed that, and the final review confirms its reason: PR 1 is blocked by P4.

## What changed

| finding | repair |
|---|---|
| F1 | A pin whose version stays must carry main's own lines; the compile step keeps them, so a new wheel elsewhere stops nothing. A changed pin's hashes must be exactly the digests PyPI lists. Its age is that of its newest file, and one file without a readable time leaves it without an age. |
| F2 | The lock's body is matched whole: pins, each once, with their hashes, and nothing else. Comments, options, markers, blank lines and carriage returns are refused because they are not that form, not because they are recognised. |
| F3 | `land` withdraws, reads the conditions, reads `gate`, approves, merges at that sha, and withdraws again on every answer but a merge. A new job, `withdraw`, does the first step in every run on main, whatever `prepare` finds; `publish` does not start unless it succeeded. All pages of reviews are read. |
| F4 | One check for each of the three survivors. The two the review called harmless now have one too. |
| F5 | `tools/pr/dependabot_merge.py` is in `INERT_EXCEPT` and in both closures. `tools/pr/app_mint.sh` too, for `tests/entities.py`, which now sources it. |
| N1 | `mint_token` takes the permissions to ask for. Author: contents and pull requests; in `withdraw`, pull requests alone. Approver: pull requests, minted only after `land` says ready (rc 3); `land` then reads everything again before it approves. |
| N2 | The pull request's body says that closing it stops nothing, and what does. |
| N3 | `::warning::` when `gate` is green and GitHub answers 405 or 409. |
| P4 | The sentence is split as the review says. |

Taken out on the way: the second set of lock conditions (one function now serves compile, `verify-bundle` and `verify-automerge`), the shell copy of the dismissal, and the rule that took any manylinux x86_64 wheel, for whatever Python, as a file for this one.

## The reviewer's harnesses, before (`d1e272d047`) and after

| row | before | after |
|---|---|---|
| A1 option line behind a comment | rc 0, no refusal | rc 1 |
| A2 new hash on an unchanged pin | rc 0, no refusal | rc 1, by name |
| A3 file 6 minutes old beside one 80 h old | cooldown met | not met |
| A4 every hash replaced | rc 0, no refusal | rc 1 |
| S1, S2, S3 approval left standing | yes, all three | none |
| S1 another head could be merged on it | yes | no |
| S4 all good | merged | merged |
| recompile, uv 0.14.0 and PyPI live, 1 of aiohttp's 161 hashes in the old lock | 161 after (the review's figure) | 1 after; homeassistant alone changed, rc 0 |
| mutate | 57, 5 survive (the review's figure) | 61, 0 survive |

`attack.py`, `state.py` and `recompile.py` ran unchanged; the other rows of `attack.py` read as before. `mutate.py` is changed, copy in `harness/`: it takes the tree as an argument, also covers the new shared function, and has 13 rows for the new code. Its row "approval any head" is dropped, since a standing approval is now withdrawn and never reused.

## Checks

Joined with main `dfbf802919` (`git merge-tree`, no conflict):

| check | PR 2 (`0774e16136`, holds PR 1) | PR 1 (`b1b9164b92`) |
|---|---|---|
| `tests/entities.py` | rc 0, all 3520 | rc 0 while recorded |
| `tests/doc_claims.py` | rc 0 | rc 0 while recorded |
| `tests/typing_ruler.py`, `tests/structure.py`, `policy_lint.mjs` | rc 0 | the first two rc 0 while recorded; lint not run alone |
| every script recorded anew | rc 0, every script exits 0 | rc 0, every script exits 0 |
| `closure.py check` over that | rc 0 | rc 0, after one script was recorded again |
| `closure.py canonical` | in the layout | not run; its closures are not touched |

- **PR 2's recording** was made at `534b4f245c` and refused one line: `tests/class_ratchet.py` reads `app_mint.sh`. That line is the last commit, the only difference between the two trees, and the check over the same recording then gives rc 0. Entities and doc claims were run again at the last commit.
- **PR 1's first recording was refused.** In it `tests/entities.py` had opened 10280 files that count as unread; PR 2's recording has 13. Two entities runs overlapped then. Recorded again alone, the check gives rc 0. I did not find the cause.
- **On its own older base** the PR 2 line fails 2 entity checks (`zone_rows.py` neither skipped nor run; the arch pair of `RUN_PART`). The unchanged `d1e272d047` fails the same two, and both pass once joined with main.
- **Self-tests:** `app_push.sh` 261, `body_patch.sh` 109, `app_comment.sh` 92, `bus.sh` 314, none failed.
- **Check scopes (step 3f10): red, and not repaired.** It does not refuse D5 s2, and `69b4891c`'s lines are already in the base. It refuses s9 and s10, over the cap of 4500: s10 at 4552, the same at `bcf4edc21f`; s9 at 4548 there, 4559 at `d1e272d047` and 4560 at `247816e273`, not counted again since. Main alone holds 4688 and 4847. The brief allows no other scope edit.

## To know before the next review

- `bus.sh` exempts the pull request only while the approval stands, which is now seconds. A waiting one may be sent a reviewer. Its comment says so.
- The withdrawal takes every approval of `hpo-approver` on this pull request, one a seat gave through that App too. So with the switch off, such an approval lasts until the next run at most.
- An approval can still outlive its run in two cases: the run is killed between approval and merge, or the withdrawal itself fails, which turns the run red. The next run's first job takes it back.
- A file added to a changed release while its pull request waits makes the hashes differ from PyPI's. The merge is then refused on every run, and a seat must act. The same holds for a release with a file type that uv leaves out of the lock.
- A PyPI answer that cannot be read now stops `publish` before it pushes; before, the pull request was opened and held by the cooldown.
- GitHub may need a moment after an approval before it allows the merge. This was not tried. It would show as the 405 warning.

## Not run

The workflow itself and the live Apps' permissions. The scoped gate and `prepr.sh` were not run whole; the red history was not read here.
