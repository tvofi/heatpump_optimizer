# Evidence, second round

Trees: base `ec1084575a6c`; prototype = base + `prototype.patch`. Run each command at the root of a tree with `spike/` in it and `PYTHONPATH=tests:tests/hastub`. `track.py`, `track_charge.py` and `idle.py` need `spike/h17` (`rig.py`, `ctx.py`, `ctx2.py` of `seats/D17-s1` on `handoff-wip/finder-r13-D17-s1`); `kinds.py` needs `spike/h8` (`d8common.py` of `seats/D8-s1` on `handoff-wip/finder-r13-D8-s1`).

| what | command | output | null control |
|---|---|---|---|
| the charge's table, commit 2's test | `test_charge.py`, `--old` | 10 ok; the first 4 red with the first round's wording | the last two rows, and the two real charges |
| the coordinator around a charge | `track_charge.py [house] [track] [--old]` | `out/track-charge-new.txt`, `-old.txt` | house `none`; track `own` is caught by both |
| the coordinator through a source that falls and returns | `track.py` | `out/track-round2.txt` | the option off |
| 30 days of one tank | `tank30.py` | `out/tank30.txt`, `out/tank30-try.txt` | arm `today` never trusts |
| 24 kinds of house | `kinds.py`, `--diff` | `out/kinds24-base.txt`, `out/kinds24-new.txt` | 13 rows the same |
| the idle row | `idle.py` | `out/idle-round2.txt` | option off, source unavailable |
| the hand-back's readings | `answers.py` | `out/answers.txt`, unchanged by this round | its first row |

## How long a handed-back source may try (`tank30.py`, no supply switch, out for day 10; dead from day 2)

| the gate while handed back | out: trusted, K h a day | dead: pump kWh, K h a day |
|---|---|---|
| never (first round) | 34 %, 0.09 | 4.58, 0.03 |
| outside the use windows | 34 %, 0.09 | 4.58, 0.03 |
| one try a day (the design) | 92 %, 0.09 | 4.65, 0.31 |
| while 3 K above the minimum | 92 %, 0.13 | 4.73, 0.82 |
| while 2 K above | 92 %, 0.13 | 4.75, 0.91 |
| at or above the minimum | 92 %, 0.13 | 4.77, 0.97 |

`out/tank30.txt` was run before the limit of one try; its `new` rows never hand back, so the limit does not enter them, and its handed-back rows are marked `newfree*`, or have a supply switch, where the gate does not enter. In that file `newfree*` read the minimum at each half hour only, `newfree` at each quarter: 1.36 and 0.97 K h.

The tank's pump heats with 6 kW at COP 3 from 5 K under the written set-point; the source with 12 kW. The pump starts first when a draw passes both start temperatures. The order matters: with the source first the old rule looks healthy (99 %), which no house can count on.

The first round's tables (`spike/NOTE-1.md`, section 4) were made with an idle step without a thermostat; they stand for what they compare there. `out/` files not named here belong to them.
