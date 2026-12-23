Fix review: merge 19aaa981c9fcacf3961a2dead26633559e700869

bus-nonce: 00bb0f8d528184481b4befadd4726679

Confirms my own merge verdict at this commit, on `probe/pre-4881-19aaa981-local2`. That one was published while the pull request still stood at an older commit; the live head is now exactly this one. Both findings of the earlier block at 69d561b4f427 are resolved, as that verdict shows: restarts outside the window are no longer replayed, and a check now guards the print in `main()`. 5 of 5 mutants died. I re-ran none of it; the head has not changed.

## GitHub at this head

Read at 2026-12-23T22:08Z: 36 check runs succeeded, the four `tests / fast` lanes and `tests / closures` among them, 16 were skipped and 1 failed. The failure is `gate` on the body-edit run; its log says only that the code run was still being judged and that run's gate decides. The code run's `gate` is still queued.

## The cloud test

Batch 988c80f81bb7, which contains this head (full mode, every script):

- Parts b, c, d, f (closures), g and h: PASS.
- Part a: its record reads FAIL. The one red is `tests/stress.py`, one CPU budget in one scenario (410x against 387x). Run again alone it passed 136 of 136 checks, at 0.9390x of its same-host baseline. This pull request changes no `custom_components/` file.
- Part e: no result yet.

The head merges cleanly with main at 6d0241c58fda.

## Notes

- Note: round 11's row scan needs a real bundle, which is not in the tree, so it was not run here. Carry: dismissed: the bundle stays with the D15 local seats, as the body says
- Note: `dev/governance/dimensions/D15.md` is policy, so the owner's approving review is owed at the merge. Carry: dismissed: the body states it
