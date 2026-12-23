Fix review: merge da0af879aff715bdaaa1bde8ac81a7a55f14ddb0

bus-nonce: ca9ffb4153762a4411f68bfab2edafff

Confirms, at the same head, the merge verdict on `probe/pre-4782-da0af879`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks. I re-ran none of its measurements. Its one condition, a green full run at this head, is met. Both blocks of the first review, at 7ace3c5ad8c6, are resolved: Dependabot recreated the branch with one commit of its own, two lock files.

## GitHub at this head

Read at 2026-12-23T23:08Z: 36 check runs succeeded, 18 were skipped, none is unfinished and 1 failed.

- The code run passed: its `gate` at 23:04Z, the four `tests / fast` lanes, `tests / closures`, `tests / coverage` and `tests / typing`.
- The one failure is `gate` on an earlier body-edit run. Its log says only that the code run was still being judged and that run's gate decides: a deferral, not a finding.

The cloud test at this head was still running when I read it. GitHub's own run decides.

## Against main

The head merges cleanly with main at 957fc661c1da. It needs no `reads` entry in `class_ratchet.json`: it adds no class, and no class of the merged tree is without one (read on main ebace039ed00).

## Notes

- Note: lock-header: four pins pass a limit that the old pin met, and the typing lock's header names none of them. Carry: dismissed: header text only, no measured effect
- Note: this pull request does not merge by itself: habluetooth 7.3.0 to 9.0.0 is a major bump, which `dependabot_merge.py` leaves for a seat. Carry: dismissed: a seat merges it
- Note: merge only the Dependabot commit. Any commit added to this branch by a seat makes the Dependabot contract refuse it. Carry: dismissed: the contract refuses it itself
