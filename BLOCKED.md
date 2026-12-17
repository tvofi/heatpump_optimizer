Question: part 2 of R11-CLOSEOUT-CLEANUP has nothing to build inside its file scope at origin/main 1a50e099de. Close part 2 with this evidence, and allow `tests/nightly_ha.py` for carry 43 (or route 43 to another group)?

Seat fixer-r11-closeout-cleanup-p2-1217, base 1a50e099de2c2955cd79d06721002e18b7d9e1fc, roster handoff/audit-r11-roster read 2026-12-17.

## What main already answers
- Brief item 1 (SELF_GROUP): `tools/audit/seat/closeout.py` `self_group_for(roster_file)` already derives `R<N>-CLOSEOUT-CLEANUP` from the roster's round (`roster_lib.roster_round`). It landed in #3942, merge 66464081cb, which is an ancestor of origin/main (`git merge-base --is-ancestor 66464081cb origin/main`, rc 0). `Ctx.self_group` reads it; the only literal round-10 name left is the self-test fixture's `SELF_GROUP = self_group_for("wave-r10-groups.json")`. The self-test already has the arm "self_group_for names the round's own closeout group" (r11 -> R11, r10 -> R10).
  - `python3 tools/audit/seat/closeout.py --self-test` at base: `48 checks, 0 failed`.
  - Dry run, no --apply, no writes to origin, on the r11 roster copied as `wave-r11-groups.json`: `DRY: --apply would REFUSE: 23 group(s) other than R11-CLOSEOUT-CLEANUP not done: ...`, then `REFUSED: the pull requests cannot be read` (this container cannot read PRs).
  - Null control: the same roster bytes saved as `wave-r10-groups.json` print `other than R10-CLOSEOUT-CLEANUP` and list R11-CLOSEOUT-CLEANUP among the blockers. Had the derivation been a constant, both runs would have named the same group.
- Carry 22 (prune_refs `tip_ages` with a missing sha) is a copy of carry 2, which is marked `[implemented: 66464081cb]`. The fix is on main: the `tip_ages` docstring names the exit-128 batch case.
- Carry 23 (`--orch-root` default) is a copy of carry 3, marked `[implemented: 66464081cb]`. At base, `main()` refuses rc 2 with `--orch-root is required`; there are self-test arms for the refusal and for its null control.

## Pending carries that are not code or tests (stay with part 3 / round end)
16 (HANDOVER.md enumerator text), 20 (HANDOVER state and evaluation correction), 21, 40 and 41 (class-issue enumerator re-runs at round end; 40 waits on an owner ruling), 24 (train benchmark on the train-log host), 25 and 26 (wait on the Friction-vocabulary ruling, #3766), 30 (a constraint statement), 31 (live-state `roster_queue.py stats`).

## The one code/test carry outside the file scope
Carry 43 (#4329 item 0a7807da): `tests/nightly_ha.py` `_async_check_a9` samples `asyncio.all_tasks` after `hass.async_block_till_done()`, which does not wait for background tasks, so the reloaded entry's first solve is counted. The proposed change is `async_block_till_done(wait_background_tasks=True)` at the a9 samples. The control to keep: a9 must still go red under a planted per-reload task leak. `tests/nightly_ha.py` is not in the group's files list, and it pins none of them, so dispatch item 4 forbids it here. `git grep wait_background_tasks -- tests` finds nothing at base, so the carry still reproduces textually; the lane is nightly-only and I have not run it.

No code was changed and no pull request is owed for part 2 as dispatched.
