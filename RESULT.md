Fix review: merge ab2cf944614283c019851b0c43e588b33e08953a

The delta judged is the one on top of #5540's head 6e0756b6259f; #5540 has its own verdict at fcb785fcfb. "Base" below is
6e0756b6259f. Rows were measured on b89565c372; after it one line reads the same power entity through the typed config, and a
test helper of `tests/layout.py` is renamed with both callers. Neither changes a row.

One row is over limit (b) and is taken as known by the coordinator's ruling (below): this verdict is the fallback while a
one-commit cure is built. That commit needs its own judgement; this verdict does not carry to it. It does carry to mutation
pins and closure recordings.

## Hysteresis not read: equal to the base

- 144 of 144 four-hour cells and 180 of 180 day-long cells plus the reporting house's 8: starts, hours, kWh, highest, writes.
- #3380's house, 3 days, 0.1, 0.5 and 1 K, mild and cold: 6 of 6 equal without events. With events 2 of 6 are equal; the other
  4 differ from the minute an unavailable set-point entity returns, which is the repaired offset. Starts equal in all 12, kWh
  within 0.1.

## Hysteresis read, against the limits

- (a) Reporting house, +0.8 K, 4 h: highest 46 (base 55). Reports on change over 0.01, 0.05, 0.1 kW: 47, 48, 48. Every 2 and 3
  min: 46, 47. Every 4 and 5 min: 51, a partial cure.
- (b) 72 four-hour cells: starts 282 -> 291, kWh 249.8 -> 239.4, none over. 180 day-long cells (totals with the reporting house's 8, unread and equal):
  starts 1174 -> 1205, kWh 5575 -> 5493. Known rows over: 5 min late with the lowest draw 0.45 kW over the plan, 20 -> 42
  starts; lowest draw 0.45 kW over, up to 7 more in one hour for 3 in the day.
- (c) None reaches 55 where the base does not; 6 of 188 are higher, at most 5 steps of 0.5 K.
- (d) None over 3 % in 24 hours.
- (e) #3380's house, its own 0.5 K read: starts equal in all 12 rows, kWh within 0.1.

## Over limit (b), known by ruling: a meter that reports rarely

0.5 K step, hysteresis read as 2 K, pump stops 0.5 K over. Starts a day, base -> head (most more in one hour):

| meter | load and plan | starts | kWh |
|---|---|---|---|
| every 10 min | day profile | 30 -> 81 (7) | 29.2 -> 29.2 |
| every 6 min | day profile | 5 -> 14 (5), highest 47 -> 52.5 | 26.8 -> 27.3 |
| every 10 min | 2.5 kW, plan 1 kW | 32 -> 40 (3) | equal |
| every 10 min | 3.5 kW, plan 1 kW | 14 -> 15 (5) | equal |

4 of 44 cells at 3, 4, 6, 8, 10 and 15 min; none at 3, 4, 8 and 15. `slow.py`.

## Typed values (104 of 188 cases done)

Reporting house, 1.5 to 5 K typed: none over, 379.8 -> 370.5 kWh each. #3380's house (really 0.5 K): typed 0.5 equals the
base; 1.5, 2, 3 and 5 are over in all four runs each, worst 64.1 -> 71.2 kWh (1 K, mild), starts 27 -> 41 over the four runs
at 1.5. The help text and the body say so.

## Code, tests, mutants

- One owner for the rule (`FeedbackRun.placed`), one for its width (`coarse_gap_k`), one persisted field with its schema
  entry. Each part moves rows by the builder's figures; nothing found that could go.
- `tests/features_actuation.py` at f87753b572: all 762 pass. The new section: 19 of 19; on the base 10 fail and most of the
  rest cannot run; on 622f26324e 4 fail.
- 39 mutants, 37 caught. Survivors: `low` not cleared on a pass (`_on_step`, `False` -> `rec.low`), and the wait clock kept
  over the plan (`placed`, `if self.low and short_kw >= 0.0` -> `if self.low`), equal in effect since the next pass resets it.
- At ab2cf944: structure, layout and no-copies pass; no caller of the old helper name is left; no conflict with main
  080843615d. `tests/features.py` has shown no failure but had not ended when this was written.

## Notes (paperwork, none blocks)

- Body: add the slow-meter rows above and the 20 -> 42 row to item 1, and the 51 of a 4 to 5 minute meter to the figures.
  Carry: R13-HOTFIX-LIVE-1
- Body: "every write is main's" with no hysteresis has the two named neighbours as its exception; the null control section
  does not repeat it. Carry: R13-HOTFIX-LIVE-1
- No check fails where `low` is not cleared on a pass that keeps nothing. Carry: R13-HOTFIX-LIVE-1

## For the release notes

First, what the user must do: "If your flow set-point moves in steps over 0.3 K and climbs with the water, enter your pump's
real heating start hysteresis under Heating start hysteresis (optional); without it nothing changes there."

On #3380: "With a 0.1 K set-point step, as on the installation in #3380, this fix leaves normal set-point control unchanged."
Simulated, not measured on that installation; its step should be confirmed before the sentence is used.
