VERDICT: PASS

# ciproxy-d2-abl-bld20-due: D2 late box, due

Decision: whether batch D2's corrected code holds, so that its head can be named.

- Command: `bash d2_late/late.sh due`, run detached, log in d2_late/out/late-due.log
- Exit code: the script's own rc was not captured separately. Evidence of completion: all five trees (main, group, old, head, with) ran through `due.py`, 24 rows each in d2_late/out/due.txt; the loop is `|| exit 1` per tree, so reaching the last tree means every earlier call returned 0. No Traceback, no Error line in the log (120 lines).
- Python: 3.14.7; numpy: 2.5.5
- Checkout: detached at c7515960f2e0c15becce9f06bc27105095d38124 (head 9fc65257 is an ancestor; main ab7f45c2 is an ancestor; old d636bcd7 is an ancestor)
- The `with` tree is archived from adc05bd88624d4e9d86f4012f8f5abaad72af029, as the brief names it. Note: the ref `probe/d2-abl-withr4` now points at 4be1f7465b, and neither commit is an ancestor of the other, so the ref moved since the brief was written. The archived commit is the one named in the brief.
- The disinfection group commit 2a6d5846 is not an ancestor of the head, as expected; it is archived separately by the script.
- Printed table: d2_late/out/due.txt

No repair, no re-recording, no pull request. Output paths are relative to the repository.
