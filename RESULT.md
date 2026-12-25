# ciproxy-d2-late-e0c7baf4-installs: D2 final-head candidate, installs

head=e0c7baf4370512a44e056419027df402feb91a89
target=tvofi/heatpump_optimizer, detached checkout at head, no merge
tree=clean apart from d2_late/out

## Commands

| command | rc | seconds |
|---|---|---|
| `bash d2_late/run.sh installs` (run 1, wrapper did not capture rc) | not captured | ~330 |
| `bash d2_late/run.sh installs` (run 2, rc captured, output published) | 0 | ~320 |

Run 2 printed the table for 27 installs rows on main, before and head, and the q231 probe for rows 231 and 271. No line starting with `FAIL` appeared in either run, and no traceback. The planted controls (`FAIL a<N>:`, `FAIL hb:`) did not appear in the output at all, so the controls did not fire.

Summary from the table script:
- longest-row cpu: main 13.33 s, before 68.19 s, head 27.18 s
- sum cpu: main 85.5, before 139.1, head 84.4
- largest head/main ratio 4.53 (row 271); on main's longest row (13.33 s) the ratio is 2.04

Published output: d2_late/out (installs-main/before/head.jsonl, installs.txt, q.jsonl, q231.txt) and d2_late/out/installs-run.log. The cpu times differ between the two runs; the plans and figures in the tables are the same.

VERDICT: PASS
