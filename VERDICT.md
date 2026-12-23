Fix review: merge 9bfc028271c739cdf97a50d877bfb152881ce754

bus-nonce: 1db494e37d4a9d06f393b6e570512a8c

Confirms, at the same head, the merge verdict on `probe/pre-4883-9bfc0282`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. My own check is the policy budget below; I re-ran none of the earlier measurements. That verdict shows all four findings of the first review, F1 to F4, resolved at this head, with 34 of 34 mutants killed.

## GitHub at this head

Read at 2026-12-23T22:34Z: 35 check runs succeeded, `tests / closures` among them, 17 were skipped and 1 failed. The failure is `gate` on the body-edit run; the earlier verdict read its log, which says only that the code run was still being judged. The code run's `gate` is still queued.

## The cloud test

`ciproxy/4883-9bfc0282` (35360519c0fc): PASS on this head merged with main 1f27f2b04431. It is the scoped gate: 6 scripts ran and passed, 40 were scoped out. `tests/structure.py`, `policy_lint.mjs`, `brief_lint.mjs` and `tests/closure.py no-copies` returned 0.

## Against main

The head merges cleanly with main at 114a0cb4cb6b; `tests/closures.json` is resolved by its merge driver. On that merged tree `checkBudgets` returns 0 findings.

## Notes

- Note: definition: a `skipped` or `neutral` run at the parent counts as green. Carry: dismissed: no effect on the class count in the measured window
- Note: narrower-reading: an open pull request at the topic's fix branch that lacks the tip does not discharge the handoff. Carry: dismissed: disclosed in the body and sound
- Note: `dev/governance/dimensions/D14.md` is policy, so the owner's approving review is owed at the merge. Carry: dismissed: the code-owner rule asks for it
