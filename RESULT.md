Fix review: merge 64d42d0142ffeef6452381b25372636d72e0adf8

# review-records-v12-4

Fourth round, the delta only: `657b24be6a..64d42d0142`, less main. Nothing blocks. O1, O2 and O3 are answered. **The body's cause for the slow harness is not supported by the logs (B1); correct that sentence before the merge if the body is touched again.** The checks here are mine; the finder has no harness for records.

## Notes

**Note: body: B1. "The cause is pull request 5033's dearer simulation step" does not hold as written.** The readings of `sysid_estimator_frontier.py` in CI, seconds of processor time:

| processor | main before 5033, or the same model code | 5033's branch or later |
|---|---|---|
| EPYC 9V45 | 139.1 (run 52807026589) | 134.2, 127.5 (runs 52882564973, 52898259586) |
| EPYC 9V74 | 199.8, 196.8 (runs 52854710161, 52876219373) | 204.4 (run 52906850103) |
| EPYC 7763 | no reading found | 352.1, 350.8 (runs 52912209828, 52925902383) |

- On the two processors that ran both, the time moved by -8 % to +4 %. The dispatcher's own pair on one computer, 262.4 and 265.3 s, differs by 1.1 % (its trees are not named in my brief; I did not repeat it).
- The roster already held 246.7 to 352.5 s on five earlier pull requests' runs, and 278.3 and 289.5 s on plain main elsewhere (R12-GOV-scan-coverage, first carry, moved to R12-CLASS-CLOSE-GOV). It says the check "fails with the machine and not with the code". So "only that processor shows it" is too narrow too.
- Against a pure machine effect: an EPYC 7763 took 138.6 s at `820242c65b`, an earlier commit of 5033's own branch with other model code (run 52749029538). One reading; I did not trace it. The cause is therefore open, not shown to be the machine alone.
- Suggested text: "the cause is not established; the grade is known to straddle its limit by machine". The carry belongs with R12-CLASS-CLOSE-GOV, which holds the request for a grade relative to the machine; R12-ONE-ENGINE holds only the cost of the step.
Carry: R12-CLASS-CLOSE-GOV

**Note: record: B2. The `injected` line is right at the recorded tree and changes with this merge.** `loop_ledger.py --roster-ref 1f1cea284f` prints `7 of 370 (... unread 363)` when run from a checkout of main at `b0e2612e2a`, as recorded. Run from a checkout of this head, on the same roster, it prints `bugs injected 361 of 370 (confirmed 361, proposed-unconfirmed 0; original 9, external 0, unread 0)`. The reason: a cause confirmed by `rca:<id>` counts only if that file is in the checkout the script runs from, and this pull request adds those files. So 363 unread is not a gap in the round's work. One sentence in the record would say so; the term has no value either way.
Carry: #3394

**Note: record: R1 stands** from the last review: the archive tags that the roster cites must be made and read back soon after the merge. Not looked at again.
Carry: #3394

## 1. The last review's O1, O2, O3

Run at this head with every head and tag of origin fetched.

| item | recorded now | printed here |
|---|---|---|
| O1 `flow_metrics.py` | 0.878; 108/123, no bus verdict 38 | the same |
| O1 `review_strength.py` | 0.8705; 121/139, 195 verdicts, 13 real, 10 book | the same |
| O2 `injected` | 7 of 370, unread 363 | the same from main's checkout; see B2 |
| O3 `FLOW-BOARD.md` | first pass 1/1, blocked mix none | regenerated with `merge_throughput.py flow`: identical to the byte |

**The cause given, a clone that held only main, fits O1** and I did not reproduce it. It does not explain the difference in B2, which is the checkout and not the refs.

## 2. Nothing else moved

- The delta is four files, 19 lines added and 18 removed, all under `dev/`. `delivery/5032.md` is main's own row, taken in by the merge of main.
- Main is still `b0e2612e2a`, an ancestor of this head, so no file of main goes back.
- `OBJECTIVE.json` moves its tree and window end to `b0e2612e2a`. Read back: 179 merges, 69 production, 92 machinery, 18 record; 240 levels, 28425 pairs. No other term's value moved.
- `cancelled 185` (was 184) in `product_green` was not run again; its value stays 0.6207.
- `HANDOVER.md` is `updated-for` main's last merge.

## 3. The `harness_headers.py` line, against the logs

| the body says | the logs say |
|---|---|
| 352 s at `db46806189`, 351 s at `657b24be6a`, against 240 s | 352.1 and 350.8 s; 240 s is half of the 480 s limit |
| both on an EPYC 7763 | true; speed probe 41.077 and 41.049 s |
| the slowest of five processors | true in these four runs: 9V45 21 to 22 s, 6973P-C 25 s, 9V74 30 s, 8573C 37 s, 7763 41 s |
| 204 s on a 9V74 at 5034, 213 s on an 8573C at 5033 | 204.4 and 212.9 s; the second is main at 5033's merge, `3e0d92eee2` |
| no file of this diff is read by it | true: the diff touches no product code and not the harness |
| the cause is 5033 | not supported, B1 |

## 4. For the merge

At my last reading this head's main CI run, 52930275652, was still running. The red `gate` (run 52930276720) says only that it waits for that run. `tests / nightly-status` is red and the body answers it. The new head can draw an EPYC 7763 again and turn red on the same harness line; that would not be this diff's doing.

Not read here: the red history of the commits, and everything the earlier rounds settled.
