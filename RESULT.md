# ciproxy-d2-abl-bld16desc: D2 build box bld16desc

Decision: why one house takes 40 seconds to solve, which holds batch D2's head.

VERDICT: PASS

- repo: tvofi/heatpump_optimizer
- head: b823b378146273950ae099b6ad45dc79670e95f3 (detached checkout)
- argument: d636bcd7f13c142bc393c34a5f111fd8f45c24b4
- command: `bash d2_late/descents.sh d636bcd7f13c142bc393c34a5f111fd8f45c24b4 python3` (from the repository root, detached, log in descents.log)
- exit code: 0 (see exit.txt)
- python: 3.14.7
- numpy: 2.5.5
- traceback: none

The command completed with exit 0, so the box's verdict is PASS. The script wrote no errors to out/descents-head.txt; grep for Traceback, Error and FAIL over out/ and the log matched nothing.

## Rows (out/descents-rows.jsonl)

| row | status | cpu (s) | bill | limit | store_max | met |
|---|---|---|---|---|---|---|
| groups, shoulder, bath 0.1, behind it, limit 50 | suboptimal (ABNORMAL) | 49.76 | 38.8334 | 51.176 | 51.17 | true |
| groups, shoulder, bath 0.1, behind it, limit 55 | optimal | 12.14 | 33.0421 | 55.0 | 55.0 | true |

A third line in out/descents-rows.jsonl (limited: true, limit 55, status optimal, cpu 7.03, bill 41.5875) is the entry the script wrote as the final row of the run; its values are in the file as written.

The `ABNORMAL` tags in out/descents-head.txt and out/descents-join.txt are solver termination statuses from the multi-start descents, not script errors. They appear on several starts of the same solve, and the row above that carries them is marked suboptimal.

## What the timing shows

The slow row is the 50-limit solve, at 49.76 s of CPU, which is the one that ends ABNORMAL. The 55-limit solve of the same house takes 12.14 s and ends optimal. The file out/descents-head.txt holds the per-start timings (multi-start `took` lines, for example 4.23 s, 5.59 s, 6.96 s and 6.56 s across the first starts) and out/descents-join.txt the join run. The 40 seconds in the decision line is not reproduced exactly here; this box measured 49.76 s for the slow row.

Files: out/ (descents-head.txt, descents-join.txt, descents-rows.jsonl, descents-rows.jsonl.plans, and the earlier cycle and drift files that were already in d2_late/out) and descents.log, exit.txt. Host paths are replaced with `<home>`, `<repo>` and `<tmp>`.
