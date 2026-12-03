Fix review: merge 90939dd0922f6ba5515c8f9c0aa18dfbed133a51

bus-nonce: 61aea011305b3f5303db30b701fcaaf7

## Evidence

- Re-fire scope: the earlier verdict on `probe/rev-4031-rev4031-` (tip 9edf38210bdf, `ev/prior-verdict.md`) reviewed head 90939dd0922f6ba5515c8f9c0aa18dfbed133a51. That head is still the PR head per the API, so `git diff <reviewed head> <this head>` is empty (`ev/delta.txt`). There's no new code to review, so the earlier evidence for steps 1-16 carries over unchanged.
- Merge with main: `git merge-tree --write-tree origin/main 90939dd0922f6ba5515c8f9c0aa18dfbed133a51` gives rc=0 and no conflict. Main is at 1951a954a9f0 (`ev/merge-tree.txt`).
- CI at this head: `GREEN 90939dd0922f6ba5515c8f9c0aa18dfbed133a51 pending: none red: none` (rc=0, 02:15:38Z, `ev/classify-log.txt`). Between 01:57 and 02:14Z classify printed `WAIT ... pending: gate red: none`. The cause: the edit run's deferral red from `gate` (check run 143866712978) was held by `_sweep_busy` while gate-sweep runs were queued after the code run's green `gate` (check run 143912918493, 00:53:12Z). The prior verdict's `pending-ci: gate` is now resolved.
- Red checks: `tests / nightly-status` fails in run 46985103473. It's not in the `owed-reds` set, so it is owed no answer and is not a block (`ev/checks-head.txt`).

## Findings

- Note: figure: the earlier verdict found the body's pre-payment "CLAUDE.md ~3659" irreproducible (re-derived 3650; the direction over cap 3616 holds). The diff is unchanged at this head, so that finding stands as it was dismissed. Carry: dismissed: the pre-payment draft is not in the tree and the over-cap direction is reproduced
- Note: class: the earlier verdict read `DX0.md:13-14` and `COMMON.md:32` as binding audit evidence, not the owner-decided fix that the new exception routes to a private fork. With the diff unchanged that reading still holds, and nothing is unresolved. Carry: dismissed: the two seams bind audit evidence, not the owner-decided fix the ruling routes
