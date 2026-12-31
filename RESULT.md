Trial: seat, time ratio 0.27, token ratio 0.52

By the rule as fixed, the script does not win. Time and tokens pass by a wide margin. The third condition fails:
the script half leaves one later fault and the seat half none. That rests on pair 5 alone.

## Ratios, script/seat, median of five (smallest, largest)

| Measure | Median | Min | Max | Halves swapped |
|---|---|---|---|---|
| Time, seat = author + review, each active time | 0.27 | 0.22 | 0.52 | 3.66 |
| Time, seat = author only (to accepted body, no review) | 0.58 | 0.40 | 1.28 | 1.72 |
| Time, seat = author start to review end (includes waiting) | 0.16 | 0.12 | 0.44 | 6.17 |
| Tokens, four kinds summed, script lead counted, seat lead `not recorded` | 0.52 | 0.40 | 0.63 | 1.92 |
| Tokens, four kinds summed, no lead on either side | 0.26 | 0.21 | 0.28 | 3.82 |

| Kind | with script lead: median (min, max) | no lead: median (min, max) |
|---|---|---|
| input, uncached | 0.53 (0.47, 0.67) | 0.41 (0.34, 0.51) |
| cache written | 0.99 (0.78, 1.13) | 0.89 (0.72, 1.10) |
| cache read | 0.50 (0.36, 0.63) | 0.22 (0.17, 0.26) |
| output | 0.55 (0.27, 0.63) | 0.38 (0.20, 0.48) |

Null control: with the halves swapped every summed median is above 1.0, so the swapped table does not also win.
The seat half recorded no lead share. With it added, every ratio with the script lead counted could only fall.
Script time includes the lead's share; it cannot be taken out of a wall time.
## Pairs (as the trial's pairs.json sets them; per-pair figures: `python3 compare.py tokens.tsv`)

1 compact-plugin-root / compact-state-dir: 188 s / 616 s. 2 probe-dismiss-message / probe-log-line: 193 / 858.
3 plan-measurement / plan-score-diff: 211 / 777. 4 plan-open-cards / plan-replan: 168 / 615.
5 lint-policy-symbols / lint-brief-symbols: 1928 / 3693.

## Later faults (what the merge gate would send back)

- Script, pair 5 `lint-policy-symbols`: no test in the tree fails with the change taken out (fix-review.md step 1).
- Seat: none. All five independent reviews say `merge`; `lint-brief-symbols` has a check in the tree that fails by name.
- Both sides, not counted: control bodies name no enumeration rule; step 6 read literally would block them alike.

Judged differently: script by its lead (repair, test, scope), seat by its reviews. This job re-ran no test.
## One pair more or less

- Without any one pair, the time and token medians stay under 0.80 (drop-one ranges: time 0.27-0.29, tokens 0.48-0.57).
- Without pair 5 the faults are 0 against 0 and the verdict turns to `script`. Without any other pair it stays `seat`.
- One added pair, at any ratio, moves no median across 0.80. It turns the verdict only if its seat half leaves a fault
  and its script half none (1 against 1 is "no more").
## Limits

- Five pairs, and the two changes of a pair are alike, not the same.
- Pair 1, script: agents from an earlier trial, the lead's share for that run `not recorded`, so its tokens are too low.
- One lead response of 154,831 tokens is counted in both script pairs 2 and 4.
- Seat token counts stop before publishing, so they are too low (ratios too high).
- Seat times are likely too long for a fair comparison: the five authors ran at once, and pair 5's review ran the full
  tests/entities.py beside other runs. The script left that test to CI and its later run is not in its time.
- A test in the tree for pair 5 is missing from the script's time and tokens.

## What would decide it for the script

The fault is one the script's prompts let through: the reviewer blocks only on a "fault in code, test or harness",
and pair 5's task text asks for no test in the tree. Both halves had that task text; the seat author added one anyway.
With the script asking for a tree test, pair 5 run again (both halves) would settle the third condition.
