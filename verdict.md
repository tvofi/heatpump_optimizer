Fix review: merge 0eccfb377e2cdc5733d5462735bac680ea743da0

pending-ci: gate

Round 1. Reviewed: 18316ac139aae34ba22847e37cf577de8c60dd02..0eccfb377e2cdc5733d5462735bac680ea743da0, one commit, three files. Nothing blocks on code, tests or harness.

## D0-s3-04 at both ends

The finder's harness is not on the finder refs I searched (`r12pre/find/D0-k1` to `-k3`, `r12pre/judge/D0`); the finding text gives the metric only. The numbers below come from a harness I wrote: one executed plan per cell, scored by the base's and the head's `Loop.score`, beside a separate step-by-step sum of the warmer zone's degree-hours above the ceiling that the colder zone does not show. In all 30 readings the head minus the base equals that sum, so what the head leaves out is 0.

| cell, `plain` | plant error, days | base | head | left out at base |
|---|---|---|---|---|
| summer_typical/summer_warm, two zones, hot water on or off, 6h | 1.0, 1 | 32.2215 | 39.0214 | 6.7999 |
| the same, hot water, 24h | 1.0, 1 | 32.2287 | 39.0286 | 6.7999 |
| the same, hot water, 6h | 0.8, 1 | 36.2977 | 44.4231 | 8.1254 |
| the same, hot water, 6h | 1.25, 1 | 27.4904 | 33.0246 | 5.5342 |
| the same, hot water, 6h | 1.0, 2 | 134.6858 | 147.5565 | 12.8706 |
| null control: summer_typical/summer_warm, single zone | 1.0, 1 | 27.3863 | 27.3863 | 0 |
| null control: winter_cold, winter_mild and shoulder, one and two zones, hot water on and off | 1.0, 1 | equal | equal | 0 |

## What it changes in the oracle's own figure

The body's eight cells show no regret moving. I ran all 40 price and weather pairs of the plane with two zones, no hot water, 6h. The set of admitted candidates changes on six, and regret on two of them (`regret_oracle.py grid`, both ends):

- summer_negative/shoulder: 1.3137 at the base, 0.0634 at the head
- summer_negative/winter_mild: 0.3023 at the base, 0.0000 at the head
- winter_extreme, winter_moderate, winter_narrow and winter_typical, each on shoulder: greedy is admitted at the base and refused at the head; regret is 0.0000 at both

The base admitted greedy plans that overheat the warmer zone, and so overstated regret. The default plane is single-zone, where the score is unchanged, so its recorded figure does not move.

## Checks

- Self-test: 71 arms pass at the base, 77 at the head.
- Mutants of the changed line, each by `--self-test`: both bounds on the colder zone (the revert), both on the warmer, the upper zone only. Each exits 1 with three red arms, the ones the body names.
- `tests/rolling.py` at the head: all 33 pass. The body's runaway example re-derives: 34.92 in the colder zone, 35.17 in the warmer.
- Siblings, by the body's rule: a two-zone minimum meets a ceiling only at the two sites this diff closes. `tests/backtest.py` and `tests/stress.py` read a floor only. Production scores overshoot per zone.
- `tests/structure.py` passes. `VERSION`, production code, goldens, claim files, budgets and closures are untouched.
- Merging the head into main 6f2a57ea02 conflicts in `tests/structure.py`. The base alone conflicts there too and this diff does not touch the file, so it is batch C's to resolve.

- `tests/doc_claims.py` at the head: all 487 pass.

Not run by me: `entities.py`, `class_ratchet.py`, `harness_headers.py` and the gate; the body's inherited reds in the first and third are unverified. No pull request exists, so there are no check runs to read.

## Notes

- Note: figure: the registered readings, 9.7245 and 2.9439, are not reproduced; every shoulder/shoulder cell I ran reads 0. The defect and its removal are. Carry: dismissed: finder's cell settings are unrecorded
- Note: figure: the body's "no regret figure on these cells moved" holds for its eight cells only; the two cells above move. Carry: dismissed: recorded in this verdict
- Note: test: reverting the runaway line in `tests/rolling.py` turns nothing red, as no run in that suite nears 35 °C. The body shows the line's effect on a constructed run. Carry: dismissed: a sanity bound inside a test
