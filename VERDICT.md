Fix review: merge 794b5d7880cf409bc5202d30ff9c673d15663294

bus-nonce: 4038416268f229210ae10975eb8c6771

**Condition: once #4830 is on main, this head does not land as it is.** Its class `N-untracked-task` has no `reads` in `class_ratchet.json`, which #4830 makes mandatory, and git merges the two without a conflict. It lands either before #4830, or with `"reads": ["pkg_py"]` added to that class. If the entry comes as a commit on this branch, the head changes and needs its own short verdict.

Confirms, at the same head, the merge verdict on `probe/pre-4876-794b5d78`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. My own measurement is the condition below; I re-ran none of the earlier ones.

## The condition, measured

The tree of #4830 at fc812189c61a merged with this head, `tests/class_ratchet.py N-untracked-task`:

| tree | result |
|---|---|
| as merged | exit 1, `FAIL N-untracked-task: its entry in class_ratchet.json declares no reads` |
| with `"reads": ["pkg_py"]` added | exit 0, failed=0 |

At this check #4830 was not yet on main (b91f022aa323), and this head merges cleanly with that main.

## GitHub at this head

Read at 2026-12-23T22:03Z: 29 check runs succeeded, 9 were cancelled, 16 were skipped and 1 failed. The failure is `gate` on the body-edit run; its log says only that the code run was still being judged and that run's gate decides. The code run was then cancelled with its `tests / closures`, coverage and `gate` unfinished, so the cloud test stands in for those.

## The cloud test

Batch 988c80f81bb7, which contains this head and #4830 (full mode, every script). Its merge commit 0d1c6250ddc9 added the `reads` entry above by hand, so the batch tested this head with the entry, not without it.

- Parts b, c, d, f (closures), g and h: PASS.
- Part a: its record reads FAIL. The one red is `tests/stress.py`, one CPU budget in one scenario (410x against 387x). Run again alone it passed 136 of 136 checks, at 0.9390x of its same-host baseline. This pull request changes no `custom_components/` file.
- Part e: no result yet.

## Notes

- Note: carry-gap: the brief of the cycle-lifecycle group should name the coroutine timer `_due` in `off_restore.py`. Carry: R12-SEAM-cycle-lifecycle
- Note: the earlier verdict's other notes stand unchanged. Carry: dismissed: each was dismissed there with its reason
