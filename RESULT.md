VERDICT: PASS

Job: ciproxy-d2-abl-bld18-due (D2 late box, the due cycles)
Decision: whether batch D2's head serves a due cycle.
head=a1a8e3fd79f93720b652af5f0d086d8c29c579d0 (detached checkout, as pinned)
archived commits present: ab7f45c2, d636bcd7, 0573c6b6, 2a6d5846
python=3.14.7 numpy=2.5.5
command: bash d2_late/late.sh due (run detached, log at d2_late/out/late-due.log)
exit code: not captured (late.sh ends in tee); VERDICT PASS rests on completion: all five trees (main, group, old, head, with) ran their 24 rows each, and the done marker was written after the command. No traceback, no FAIL line, all lines valid JSON.

Per-tree summary (from d2_late/out/due.txt; "due served" = rows with due in >= 0, a count only, not a verdict):

| tree | rows | due served (due in >= 0) | status | mean bill | max tap missed | min at 59.5 |
|---|---|---|---|---|---|---|
| main  | 24 | 16 | optimal x24 | 9.3373 | 90.98 | 0 |
| group | 24 | 16 | optimal x24 | 9.5205 | 90.62 | 0 |
| old   | 24 | 16 | optimal x24 | 9.7975 | 1.77  | 0 |
| head  | 24 | 16 | optimal x24 | 9.7789 | 1.77  | 0 |
| with  | 24 | 16 | optimal x24 | 9.9249 | 3.34  | 0 |

Reading for the decision: head matches old on the due-cycle count (16 of 24 rows, same as main, group and with), and head's max tap missed equals old's (1.77), against 90.98 on main. Whether head serves a due cycle in the sense the decision needs is the owner's reading of the printed rows; this record gives the numbers only.

Not read here: the red-history check of the body lint (boxlint skipped it in this box, per the brief).
