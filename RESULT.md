VERDICT: PASS

# ciproxy-d2-abl-bld18-rows: D2 late box, the rows

head=a1a8e3fd79f93720b652af5f0d086d8c29c579d0 (detached checkout)
archives present: ab7f45c2, d636bcd7, 0573c6b6, 2a6d5846
command: `bash d2_late/late.sh rows` (detached, log published as d2_late/out/late-rows.log)
exit code: 0
python: 3.14.7, numpy: 2.5.5
trees run by the command: main, old (d636bcd7), head (0573c6b6)

Printed output (rows.txt, the abltab/bits tables) is the log above the `rc=0` line in d2_late/out/late-rows.log.
Output files: d2_late/out/rows-main.jsonl, d2_late/out/rows-old.jsonl, d2_late/out/rows-head.jsonl, d2_late/out/rows.txt.

Note: the run took about 40 minutes, not the seconds the brief estimated. No partial output was pushed before completion.

Decision: whether batch D2's head holds the rows. The table in d2_late/out/late-rows.log is the measurement; this seat does not interpret it.

Not read here: GitHub red history (boxlint: in place, nothing to do).
