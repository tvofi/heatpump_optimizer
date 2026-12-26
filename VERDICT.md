Fix review: merge 29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d
pending-ci: gate
bus-nonce: c688d50ab5220423b905cf26b4b3ea81

This head is 680ef8f6c0bbf4230edd09c480e871df2fccbee1 plus one new ledger file, `killed_by/sysid.py/_probe_waits.CLAMP_DROP.4c9c941d.json`. Its quoted line stands once in the code, and the check it names, tests/features_actuation.py:5741, exists and tests that clamp. The reading in it (598 checks pass, one fails with the clamp removed) is the pin runner's; I did not repeat it. A result of tests/entities.py at 680ef8f6 counts here: that script names no ledger row but the ones it plants itself.

The verdict on 680ef8f6 follows and carries. That head is 86d9a8499b08efb7b3cfc73dfe4ddc58f277fd16 plus one commit that changes two register rows in tests/entities.py, the two the verdict `probe/pre-batch-g-86d9a849-local` blocked on. Nothing else differs.

- The `_probe_waits` row is gone from `_R10_COVERING_ALLOWED`; the function has no such lookup any more.
- The `_record_accuracy` row's second token is now the fold's own condition, `pending is not None and pending.get('split') is not None`. It stands once in the function. The window is still guarded by the third token, `pairs_interval(elapsed, `, which drops the pairing before the fold.

What the verdicts on 03d37f3a and 86d9a849 say about the code and the joins carries: both joins equal the automatic merge, and no production line changed after 03d37f3a. The table batch F changed is dev/audit/config/scopes.json; the last verdict named its folder wrongly. `check_scopes.py --ref` passed at 86d9a849, and this commit cannot move it.

## Findings

None.

## Run since, read by me

- At 680ef8f6: tests/entities.py passes in full, and so do the closures derivation and check, `arch_score` and tests/features_actuation.py. The one ledger row added after it moves none of them.
- At this head: 94 of 94 instrument self-tests pass.
- At this head, on stable Home Assistant 2026.12.3, all 72 nightly checks pass. On the 2025.6.0 floor 70 of 72 pass; the two that fail are the box's own: the stack sampler has no permission there, and a library version in its setup is wrong.
- tests/stress.py fails only on the cost rows that main fails on this kind of box too. Beside main on one machine the cost ratios are 0.9922, 0.9790 and 0.9456, with equal counts.
- The replay job is red on `cycle_cost` here and on main alike: 1169 against 1188 for the CPU ratio, 0.4361 against 0.4410 for the loop share. The cause is known and is not in this batch.

The head joins main at the v11.3.0 stamp without a conflict.

## Left to GitHub's gate

features_plan, features_surface, golden and optimality in full. I saw no box run of them at this head.
