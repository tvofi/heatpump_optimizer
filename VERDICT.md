Fix review: merge fc812189c61a66298ac9ed00e07f6d695a4d1907

bus-nonce: da3009e8df2ec712e5c1739929566277

Confirms, at the same head, the merge verdict on `probe/pre-4830-fc812189-local`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. I re-ran none of its measurements. The last posted verdict is a merge at efb26448b4d2; the earlier verdict reviews what changed since.

## GitHub at this head

Read at 2026-12-23T21:56Z: 37 check runs succeeded, `gate` and `tests / closures` among them, 18 were skipped, none failed and none is unfinished.

## The cloud test

Batch 988c80f81bb7, which contains this head (full mode, every script):

- Parts b, c, d, f (closures), g and h: PASS.
- Part a: its record reads FAIL. The one red is `tests/stress.py`, one CPU budget in one scenario (410x against 387x). Run again alone it passed 136 of 136 checks, at 0.9390x of its same-host baseline. This pull request changes no `custom_components/` file.
- Part e: no result yet.

## Against main

The head merges cleanly with main at b91f022aa323. In the merged tree all 18 classes of `class_ratchet.json` declare `reads`, so the merge-order risk below has not happened yet: #4870 and #4876 are both still open.

## Notes

- Note: merge-order: a class that #4876 adds without `reads` turns `tests/class_ratchet.py` red once this lands, and git shows no conflict. Whichever merges second needs the entry. Carry: #4876
- Note: merge-order: the same for the five classes of #4870, which #4782 carries too. Carry: #4870
- Note: #4878 conflicts with this head in `class_ratchet.json`, by the earlier verdict's measurement. Carry: #4878
