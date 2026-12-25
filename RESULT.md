# ciproxy-d2-abl-pricex-again: D2 ablation `pricex`

- head: c158aae3f4da39f8004b8ca97910cedf7f108eb4 (detached, no merge)
- probe fetched: probe/r12-d2-abl at 5b3849d4adf67e2b28244bf2f596b2a112cb62be
- command (from the repository root, detached, one run): `bash d2_late/run.sh abl python3 X 3 price_b price_c`
- exit code: 0
- python: 3.14.7
- numpy: 2.5.5
- output: d2_late/out/ (rows-base.jsonl, rows-price_b.jsonl, rows-price_c.jsonl, abl-price_b.txt) and the run log d2_late/out/abl-pricex.log (76 lines, no traceback, no FAIL lines)
- run ran to completion within one invocation; the partial output was pushed at the 25-minute mark and this is the final push.

Headline lines of the log (before -> after for the ablated price terms):

```
### rows-price_b against rows-base: rows 135
   X row 2 | price 95963.76..95963.937 -> 50529.345..50529.522
   X row 7 | price 18.024..18.427 -> 10.362..10.764
   ...
   X 980 | price 39133.653..39133.663 -> 35782.231..35782.241
   moved 34 | sums bill 5091.73 -> 5090.04; over 1544.86 -> 1544.86; under 2100.04 -> 2100.04; missed 34.20 -> 34.20; price 4986058.28 -> 4924263.28; cpu 279.38 -> 273.19; evals 38693.33 -> 38394.67 | longest solve 32.39
```

Checks: the branch-diff host-path scan and the scan of d2_late/out/ both had no matches (run by a read-only scout agent, rc 1 each). The scout read only the log's first and last lines; the full log is in the repository.

Not run: nothing beyond the one named command.

VERDICT: PASS
