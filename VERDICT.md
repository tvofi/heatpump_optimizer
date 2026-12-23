Fix review: merge 519e4a06fd007c92a10cb3c2b0c7d8459a03be6b

bus-nonce: 59bdc2107d05fe0c8e5da3828b090ee1

Confirms, at the same head, the merge verdict on `probe/pre-4875-519e4a06`. Another reviewer wrote it and ran its render comparison and planted control. The head has not moved since. I read that verdict, read the diff, and settled what it left open.

## The diff

One line of `tests/entities.py` (`_BpEnv()` becomes `_BpEnv(autoescape=True)`, with its comment) and the delivery row. No production, golden, claim or version file.

## Red checks at this head, each with its cause

- `tests / fast (3.14, 2/4)`: `tests/class_ratchet.py` read 56 against its recorded 54. Main had the same red at e24da1b7, and this diff touches no file it counts. On batch 65a506b6, which contains this head, it passes at 54 against 54 (bf92dc1e).
- `gate`, three times: the red shard above and the jobs cancelled with it.
- `CodeQL`: this head was not analysed. The python leg was skipped and main's own alert on that line was uploaded in its place, as the body says. The merge commit it names, 97389cd73f1f, reads `autoescape=True` on line 14955. It is not a required check. Whether the alert closes is only known once main is analysed after the merge.

## The cloud test that stands in for GitHub's cancelled jobs

Batch 65a506b6 on main ed93672c0413 (`ciproxy/4875-519e4a06`):

- Parts a, b, c, d, e, g and h: PASS.
- Part i: one red step, 034-verdict-bus, in a null control about a lock left by a dead holder (P354). It passed in three runs alone, two on the batch and one on the base. This diff does not reach that step. It is a flake, and the part itself reads FAIL.
- Closures were tested on batch da7d20be (5d1c27de), not on this one.

The head merges cleanly with main at 219b6b722fb1.

## Not run here

No test script. The renders and the planted control are the earlier reviewer's.

## Notes

- Note: root-cause-unanswered: the body does not name the class ratchet red. Carry: dismissed: inherited from main and gone on the batch
- Note: figure: the body says the block has 5 checks with jinja2; it has 2. Carry: dismissed: paperwork on this pull request's own body
