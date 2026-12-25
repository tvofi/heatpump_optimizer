VERDICT: PASS

head=091a0f22b7c51e6b68a34ced3058699c030c9941
code=5a46d174eff0c2c1911df347f34f9d8042f499b1
main=381da76e7e8f303993c2fafa6b79775b8ae1e422

Commands, each with its return code and wall-clock seconds:
- `bash d2_late/cond.sh 5a46d174eff0c2c1911df347f34f9d8042f499b1 python3`: rc=0, 1007 s
- `bash d2_late/run.sh abl python3 TI 1 new@5a46d174... nokb@5a46d174... nowalk@5a46d174... now1@5a46d174...` (base plus the four arms): rc=0, 1804 s

Both ran to their end with rc 0. No step was skipped and no FAIL line was written.
Output: d2_late/out (cond-main.jsonl, cond-head.jsonl, cond-all.jsonl, cond.txt, play-*.json, rows-*.jsonl for base, new, nokb, nowalk, now1, abl-new@5a46d174....txt). Host paths scanned: none present.

Not done in this box: the comms addendum (heartbeats and inbox) was not run; the brief's result does not depend on it.
Decision output: this run reports measured rows only; it does not judge whether the head meets the design review conditions.
