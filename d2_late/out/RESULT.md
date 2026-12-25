# ciproxy-d2-abl-pipe: D2 ablation `pipe`

Command: `bash d2_late/run.sh abl python3 IS 3 piping a18` (run from repository root, detached, log at d2_late/out/run.log)
Checkout: detached at c158aae3f4da39f8004b8ca97910cedf7f108eb4 (probe/r12-d2-abl at 5b3849d4adf67e2b28244bf2f596b2a112cb62be fetched)
Exit code: 0 (RC=0)
Python: 3.14.7
numpy: 2.5.5
Run time: about 23 minutes; finished before the 25-minute partial-push point, so no partial push was made.
Tracebacks / FAIL lines: none.

Outputs: d2_late/out/abl-piping.txt, d2_late/out/rows-base.jsonl, d2_late/out/rows-piping.jsonl, d2_late/out/rows-a18.jsonl, d2_late/out/run.log

Summary of the final block ("rows-a18 against rows-base", 29 rows):
- moved 0; bill 981.01 -> 984.41; over 1065.46 -> 1065.46; missed 2379.49 -> 2379.49; price 31130445.49 -> 31130339.03; cpu 90.28 -> 131.22; evals 6502.67 -> 8589.00; longest solve 71.74

The piping block ("rows-piping against rows-base") reports moved 12 across the listed scenarios, with price 31130445.49 -> 5079386.11 and longest solve 32.86.

VERDICT: PASS
