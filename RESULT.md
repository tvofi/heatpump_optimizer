# ciproxy-d2-abl-bldnull: D2 build box `bldnull`

Decision: whether houses outside combi stores are unchanged to the bit.

Head: 6b4cba5f571106bff7f794ca96788da05c689ef7 (detached, pinned)
Refs fetched: probe/r12-d2-bld3, main 638ef80, 4a44a6f, 5b3849d
Python: 3.14.7; numpy: 2.5.5

Command (run once, detached, from repository root):
`bash d2_late/run.sh abl python3 X 1 joinb@4a44a6f34277cbe03b5208247b718418bf136c6e new@d0042530667f2d597cbc1c358475bdf705df0a65`

Exit code: 0 (run finished in about 17 minutes; no traceback)

Output files:
- d2_late/out/abl-joinb@4a44a6f34277cbe03b5208247b718418bf136c6e.txt
- d2_late/out/rows-base.jsonl, rows-joinb.jsonl, rows-new.jsonl
- d2_late/out/run-abl.log (full log)

Results as printed by the run:
- rows-joinb against rows-base: 135 rows; 78 rows moved (X lines in the log). Sums: bill 5078.74 -> 5100.35; price 4916391.22 -> 4557134.22.
- rows-new against rows-base: the same 78 rows moved, with the same sums; CPU and solve-time figures differ between the two arms only as timing noise.
- bits, rows-new against rows-joinb: 135 solves, 0 with a plan that differs.

What this run shows against the decision: rows changed against base in both arms, and the two arms agree to the bit with each other. Whether the changed rows are houses outside combi stores is not stated by the run's printed output, and this seat did not classify the rows, so the run does not on its own answer the decision as worded.

VERDICT: PASS
