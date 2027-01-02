# Found on R13-NZONE-VALVE-HOUSES, live design review

Sixth version, against 1597c59d6340c1b3d0609e72dbee5e6aa82e6364. Numbers as before, 17 is new.
**`Design review: revise 1597c59d6340c1b3d0609e72dbee5e6aa82e6364`**, for 17 and 13: two sentences. 15 is a correction.
Settled by that head: 1, 2, 3, 4, 5, 7, 8, 11. Found right after all: 9, and 14 with a limit. Open, heaviest first: 17, 13, 15, 6, 16, 12, 10.

17. **The start that pays is the whole last plan, not its ceilings.** [run, sunny room, w1] `from_standing` carries the pump's heat and the ceilings:
   108.2 against today's 120.1 (-11.9). Ceilings alone, the pump's heat from the plan just made: 125.5 (+5.4). "In short", test 6 and the
   last section say "the last plan's ceilings", and the room law's part 1, point 5 says the same with the pump's heat from the first plan: its
   builder would build the one that loses. Wanted: "starts from the last plan, its pump heat and its ceilings", in all three places.
   The row you call not run: today's plan with the same extra start changes nothing there (120.13 twice, 108.72 twice on the corrected
   readings). The gain is the law's.
15. **Correction: E3 lets in no room of the equal rooms either.** `_collinear` asks every room, the first too; four equal rooms are four twins. So
   the weather that alone keeps the gate shut (+4.8) is a house that never comes to it. With only room 0 set, harness of e1f06b221fcb:
   sunny room +3.2 (w0), +2.6 (w3), room at 17 -6.2 (w0). Those rows decide, run them first on your new rule 3.

What follows was written against e1f06b221fcb.

2. **Rule 6 does not say what the shadow's copy of the learner starts from, and that decides 38 and 87.** [run, harness of 0859267645, w0]
   30 days on main's readings, 7 days of shadow on the corrected ones, two days of the law. A copy of what main has learned: one room at
   17, 252.1 to 290.4 (+38.3, coldest -1.28 to -1.62); one small emitter at wanted, 1285.1 to 1372.3 (+87.2, -5.30 to -5.78). The learner
   forgets with a half-life of 365 days, so at the first write the room at 17 is still held at 0.55 of its strength, the three others of the
   small-emitter house at 0.86. An empty copy: -7.4 and 0.0, strengths 1.00 to 1.01 after the seven days. The same on your frozen harness:
   last rows below. Wanted: "the copy starts from the first figure, never from what main has learned", where it is kept over a restart
   inside the seven days, this row in the proof, a red test. Your ten days start from an empty learner: the proof shows new homes only.
1. **Rule 1, third line, never lets the gate open, also when every cell is clear.** [read, run] "`reason` empty" IS the bound of 0.30 that
   "Refused" turns down: `_update_reason` (emitter_learning.py) gives None only when every room's sd is at or under `TOTAL_ONLY_SD`, else
   `total_only`. In your rows rooms 1 to 3 stand at 0.51 to 0.82 after ten days, in mine at 0.58 after 37. It also measures the start and
   not the knowledge: from a start three times too strong the strengths come right within 4 % and the sd is 1.7 to 2.0; from one three times
   too weak the room that differs is still 14 and 16 % low, rooms 1 to 3 have been taught no day, and `reason` is None. And it is a word
   per sample, not a state: every refused sample (hot water, defrost, a missed reading) writes `collecting` (`_void_learner`); with
   "evidence lost under control: C11" each hot-water run would end control and write every thermostat back. Wanted: stored counts (days
   behind the total, the total's own sd, `states_disagree`); `total_only` shuts nothing. Tests: ten days old with sd 0.6 in three rooms
   opens; a hot-water run does not shut.
6. **On/off thermostats and actuators are let in, and there the law can lose.** [read, run] Behind them `hvac_action` IS the opening and
   clip(setpoint - air + 0.5) is not: a room that holds its setpoint reads 0.5 whatever the valve does. With the plant's band at 0.1 K, one
   room at 17, w0: learned 1.56 of the truth there, the law costs 244.1 to 256.9 (+12.8); equal rooms, w1: 1.23 to 1.26 in all four, the law
   still gains 60.8. Counting its time on, as I did it (one look each half hour), is no cure: 0.51 and +37.5. "Another band" stands under
   "not measured"; it wants a line in the table of houses: such a room keeps the gate shut until its own rows clear.
13. **The fact is stored, the figure is not.** [read] Rule 1 stores "seen open and seen regulating" as E3 and E7. The shift lives in memory
   (`ValveCurveShift()` is made in thermal_learning.py, no store) and rule 4 does not say where the offset lives. After a restart the gate
   would be open with the correction gone, the state your own rows price at up to 28. Wanted: fact, offset and its slope stored as one.
15. **The proof sets four rooms, entry admits at most one.** [read, run] The harness never passes `ctl`, so the law sets all four. E3 wants the
   verdict `separable`, and `_collinear` looks at every room, the first too: rooms 1 to 3 call as one in every cell, equal rooms are four
   twins. So the equal rooms' bad weather (+4.8) is a house E3 keeps out for good, as you say of the small emitter with open thermostats.
   The sunny room's stays: with only room 0 set, your frozen harness gives +3.2 in w0 (130.74 to 133.90) where four rooms give +2.9. So the
   gate is rightly shut, but by the sunny cell alone. Wanted: the five cells with the rooms E3 admits decide; four rooms as a yardstick.
16. **The offset is the smallest gap ever seen, so noise and layers pull it one way and nothing brings it back.** [run, your `Scale` alone on a
   made tank and curve, true offset 2 K] Noise of 0.1, 0.3, 0.5 K: 1.8, 1.1, 0.8 found after ten days, 0.4 after sixty at 0.5 K. The tank's
   top 2 K warmer than its sensor while charging: 0.0 found; 4 K: -2.0, the wrong side, and an open valve reads as regulating again. "Noise,
   lag and standing water" are named as open, layers are not. Wanted: a middle value of the open moments with the pump still, or the row.
12. **`water_moves` times the law's opening.** [read] `_nzone_vectors` sets it false when the thermostat says idle, `_open_parts` then gives 0. Rule
   5 changes only the opening: a room that reports idle at its setpoint is still read as shut. Say which of the two counts.
5. The sun in the day's balance brings the sunny strength from 1.17 to 1.03 and the law nothing: -0.1, +1.1, -1.0 in w0 to w2; your row with
   half the sun unseen moves 0.1 to 0.7. A simpler shape leaves it out until a row needs it.
10. Tests: 7 (84 rows, nine weathers, about a minute each) is no suite test, say where it runs and what the suite keeps; nothing tests the
   first write, when the copy becomes the house's learner and today's plan moves (up to +10.2 by your rows), nor what "then the same" means
   after C11: main's readings or the corrected ones. `valve_evidence` in valve_store.py asks the learner, and emitter_learning imports
   valve_store: pass values, not the module.
9. Right after all: a valve turned by hand 3 K down or up, equal rooms, w1: the law still gains 40.4 and 51.0, strengths 1.00 to 1.01.
14. The start: see 1. Right for the total; the room that differs needs more than ten days from a start three times too weak.

## Rows

J as in your harness; rise against today's code in the same house. `main`, `all`: your readings; P today's plan, R the law, W the law with the last plan as a start.

```
switch 30d one-at-17 w0 P main  J   252.068 rise   +0.000 under  26.191 coldest -1.275 held at the first write 0.58 0.95 0.95 0.95 sd 0.15 0.60 0.60 0.60 windows 884 days 0-35 cpu 13
switch 30d one-at-17 w0 R all   J   290.387 rise  +38.319 under  26.783 coldest -1.617 held at the first write 0.55 0.99 0.99 0.99 sd 0.16 0.58 0.58 0.58 windows 884 days 0-35 cpu 33
switch 30d one-at-17 w0 P all   J   244.690 rise   -7.379 under  24.955 coldest -1.275 held at the first write 0.55 0.99 0.99 0.99 sd 0.16 0.58 0.58 0.58 windows 884 days 0-35 cpu 41
switch 30d small-wanted w0 P main  J  1285.089 rise   +0.000 under  63.667 coldest -5.299 held at the first write 1.02 0.84 0.84 0.84 sd 0.15 0.68 0.68 0.68 windows 884 days 0-35 cpu 9
switch 30d small-wanted w0 R all   J  1372.324 rise  +87.235 under  62.972 coldest -5.780 held at the first write 1.04 0.86 0.86 0.86 sd 0.14 0.67 0.67 0.67 windows 884 days 0-35 cpu 32
switch 30d small-wanted w0 P all   J  1285.089 rise   +0.000 under  63.667 coldest -5.299 held at the first write 1.04 0.86 0.86 0.86 sd 0.14 0.67 0.67 0.67 windows 884 days 0-35 cpu 41
switch 30d equal w1 P main  J   211.318 rise   +0.000 under  23.250 coldest -0.837 held at the first write 0.98 0.86 0.86 0.86 sd 0.13 0.67 0.67 0.67 windows 884 days 0-35 cpu 14
switch 30d equal w1 R all   J   213.304 rise   +1.986 under  19.293 coldest -1.135 held at the first write 0.99 0.87 0.87 0.87 sd 0.13 0.66 0.66 0.66 windows 884 days 0-35 cpu 35
switch 30d equal w1 P all   J   217.640 rise   +6.322 under  24.666 coldest -0.978 held at the first write 0.99 0.87 0.87 0.87 sd 0.13 0.66 0.66 0.66 windows 884 days 0-35 cpu 45
switch 30d small-open w0 P main  J   943.617 rise   +0.000 under  42.005 coldest -4.413 held at the first write 1.42 0.91 0.91 0.91 sd 0.15 0.74 0.74 0.74 windows 884 days 0-35 cpu 8
switch 30d small-open w0 R all   J   935.406 rise   -8.211 under  42.070 coldest -4.424 held at the first write 1.32 0.93 0.93 0.93 sd 0.15 0.72 0.72 0.72 windows 884 days 0-35 cpu 31
switch 30d small-open w0 P all   J   932.473 rise  -11.144 under  42.008 coldest -4.413 held at the first write 1.32 0.93 0.93 0.93 sd 0.15 0.72 0.72 0.72 windows 884 days 0-35 cpu 49
on/off   one-at-17 w0 learned all   1.56 1.05 1.05 1.05 sd 0.16 0.55 0.55 0.55 windows 239 days 0-9 loss [1.74 0.93 0.93 0.93] reason total_only
on/off   one-at-17 w0 R all    J   256.873 rise  +12.781 under  22.262 coldest -1.389 now 1.60 1.04 1.04 1.04 sd 0.15 0.56 0.56 0.56 windows 284 days 0-10 cpu 23
on/off   equal w1 learned all   1.23 1.26 1.26 1.26 sd 0.23 0.46 0.46 0.46 windows 239 days 0-9 loss [1.02 1.04 1.04 1.04] reason total_only
on/off   equal w1 R all    J   223.139 rise  -60.809 under  19.418 coldest -1.147 now 1.22 1.22 1.22 1.22 sd 0.23 0.47 0.47 0.47 windows 284 days 0-10 cpu 25
start x3 equal w0 learned all   1.00 1.00 1.00 1.00 sd 0.26 1.72 1.72 1.72 windows 239 days 0-9 loss [1.16 1.15 1.15 1.15] reason total_only
start x3 one-at-17 w0 learned all   1.03 1.00 1.00 1.00 sd 0.28 1.72 1.72 1.72 windows 239 days 0-9 loss [1.2  1.17 1.17 1.17] reason total_only
start x3 small-open w0 learned all   1.04 0.99 0.99 0.99 sd 0.31 2.03 2.03 2.03 windows 239 days 0-9 loss [1.05 1.   1.   1.  ] reason total_only
start x0.33equal w0 learned all   0.93 0.96 0.96 0.96 sd 0.17 0.21 0.21 0.21 windows 239 days 0-9 loss [1.09 1.13 1.13 1.13] reason None
start x0.33one-at-17 w0 learned all   0.86 0.98 0.98 0.98 sd 0.19 0.20 0.20 0.20 windows 239 days 0-9 loss [1.02 1.16 1.16 1.16] reason None
start x0.33small-open w0 learned all   0.84 1.00 1.00 1.00 sd 0.23 0.23 0.23 0.23 windows 239 days 0-9 loss [0.87 1.01 1.01 1.01] reason None
start    sun w1 learned main  1.18 0.92 0.92 0.92 sd 0.21 0.74 0.74 0.74 windows 239 days 0-9 loss [1.31 1.14 1.14 1.14] reason total_only
start    sun w1 P main   J   120.132 rise   +0.000 under   1.928 coldest -0.446 now 1.17 0.92 0.92 0.92 sd 0.19 0.74 0.74 0.74 windows 284 days 0-10 cpu 11
start    sun w1 Q main   J   120.132 rise   +0.000 under   1.928 coldest -0.446 now 1.17 0.92 0.92 0.92 sd 0.19 0.74 0.74 0.74 windows 284 days 0-10 cpu 19
start    sun w1 learned all   1.04 1.00 1.00 1.00 sd 0.22 0.68 0.68 0.68 windows 239 days 0-9 loss [1.04 1.03 1.03 1.03] reason total_only
start    sun w1 P all    J   108.719 rise  -11.413 under   2.893 coldest -0.431 now 1.04 1.00 1.00 1.00 sd 0.21 0.68 0.68 0.68 windows 284 days 0-10 cpu 34
start    sun w1 Q all    J   108.719 rise  -11.413 under   2.893 coldest -0.431 now 1.04 1.00 1.00 1.00 sd 0.21 0.68 0.68 0.68 windows 284 days 0-10 cpu 43
start    sun w1 W all    J   108.247 rise  -11.884 under   1.504 coldest -0.289 now 1.04 1.00 1.00 1.00 sd 0.21 0.68 0.68 0.68 windows 284 days 0-10 cpu 71
start    sun w1 V all    J   125.544 rise   +5.413 under   1.537 coldest -0.307 now 1.04 0.99 0.99 0.99 sd 0.21 0.68 0.68 0.68 windows 284 days 0-10 cpu 101
switch 30d, learner started over one-at-17 w0 R all J   244.690 rise   -7.378 under  24.955 coldest -1.275 held at the first write 1.01 1.00 1.00 1.00 sd 0.30 0.58 0.58 0.58 windows 167 days 0-6 cpu 15
switch 30d, learner started over small-wanted w0 R all J  1285.089 rise   +0.000 under  63.667 coldest -5.299 held at the first write 1.01 1.00 1.00 1.00 sd 0.32 0.58 0.58 0.58 windows 167 days 0-6 cpu 13
hand -3K equal w1 learned main  1.38 0.88 0.88 0.88 sd 0.25 0.67 0.67 0.67 windows 239 days 0-9 loss [2.76 1.79 1.79 1.79] reason total_only
hand -3K equal w1 P main   J   384.130 rise   +0.000 under  44.420 coldest -1.110 now 1.39 0.87 0.87 0.87 sd 0.24 0.67 0.67 0.67 windows 284 days 0-10 cpu 3
hand -3K equal w1 learned all   1.01 1.00 1.00 1.00 sd 0.24 0.58 0.58 0.58 windows 239 days 0-9 loss [1.17 1.16 1.16 1.16] reason total_only
hand -3K equal w1 R all    J   343.721 rise  -40.410 under  42.174 coldest -1.106 now 1.01 1.00 1.00 1.00 sd 0.23 0.58 0.58 0.58 windows 284 days 0-10 cpu 29
hand +3K equal w1 learned main  0.83 0.91 0.91 0.91 sd 0.25 0.64 0.64 0.64 windows 239 days 0-9 loss [0.98 1.08 1.08 1.08] reason total_only
hand +3K equal w1 P main   J   235.179 rise   +0.000 under  26.435 coldest -1.213 now 0.83 0.91 0.91 0.91 sd 0.24 0.63 0.63 0.63 windows 284 days 0-10 cpu 10
hand +3K equal w1 learned all   1.00 1.00 1.00 1.00 sd 0.24 0.58 0.58 0.58 windows 239 days 0-9 loss [1.15 1.15 1.15 1.15] reason total_only
hand +3K equal w1 R all    J   184.209 rise  -50.970 under  11.375 coldest -0.812 now 1.00 1.00 1.00 1.00 sd 0.23 0.58 0.58 0.58 windows 284 days 0-10 cpu 25
hand -3K small-open w0 learned main  1.50 0.89 0.89 0.89 sd 0.28 0.76 0.76 0.76 windows 239 days 0-9 loss [2.15 1.53 1.53 1.53] reason total_only
hand -3K small-open w0 P main   J  1370.328 rise   +0.000 under  58.989 coldest -5.551 now 1.51 0.89 0.89 0.89 sd 0.27 0.76 0.76 0.76 windows 284 days 0-10 cpu 3
hand -3K small-open w0 learned all   1.02 1.00 1.00 1.00 sd 0.29 0.68 0.68 0.68 windows 239 days 0-9 loss [1.03 1.01 1.01 1.01] reason total_only
hand -3K small-open w0 R all    J  1364.257 rise   -6.071 under  58.989 coldest -5.551 now 1.02 1.00 1.00 1.00 sd 0.28 0.68 0.68 0.68 windows 284 days 0-10 cpu 23
hand +3K small-open w0 learned main  1.03 1.00 1.00 1.00 sd 0.29 0.68 0.68 0.68 windows 239 days 0-9 loss [1.06 1.04 1.04 1.04] reason total_only
hand +3K small-open w0 P main   J   749.120 rise   +0.000 under  35.913 coldest -3.876 now 1.03 1.00 1.00 1.00 sd 0.28 0.68 0.68 0.68 windows 284 days 0-10 cpu 9
hand +3K small-open w0 learned all   1.03 1.00 1.00 1.00 sd 0.29 0.68 0.68 0.68 windows 239 days 0-9 loss [1.06 1.04 1.04 1.04] reason total_only
hand +3K small-open w0 R all    J   676.898 rise  -72.222 under  34.545 coldest -3.478 now 1.03 1.00 1.00 1.00 sd 0.27 0.68 0.68 0.68 windows 284 days 0-10 cpu 26
```

Your frozen harness, only room 0 set:

```
sun w0 P main     J   130.741 under   4.785 coldest -0.413 below 0.000 cpu 12
sun w0 P scaled   J   130.487 under   4.696 coldest -0.404 below 0.000 cpu 26
sun w0 W scaled   J   133.901 under   3.795 coldest -0.404 below 0.000 cpu 54
sun w3 P main     J   133.795 under   6.612 coldest -0.545 below 0.000 cpu 7
sun w3 P scaled   J   134.877 under   5.596 coldest -0.545 below 0.000 cpu 21
sun w3 W scaled   J   136.345 under   5.030 coldest -0.545 below 0.000 cpu 48
one-at-17 w0 P main     J   250.910 under  26.009 coldest -1.275 below 0.000 cpu 5
one-at-17 w0 W scaled   J   244.690 under  24.955 coldest -1.275 below 0.000 cpu 15
```

Your frozen harness, the updating house:

```
one-at-17 w0 shadow on a copy of what main has learned: today J 252.7 law 300.0 rise +47.3 coldest -1.28 to -1.70 under the minimum 0.00 to 0.54 held0.55 0.99 0.99 0.99 sd 0.16 0.58 0.58 0.58 windows 884 days 0-35 offset 0.0
one-at-17 w0 shadow on an empty copy: today J 252.7 law 244.7 rise -8.0 coldest -1.28 to -1.28 under the minimum 0.00 to 0.00 held1.01 1.00 1.00 1.00 sd 0.30 0.58 0.58 0.58 windows 167 days 0-6 offset 0.0
small-wanted w0 shadow on a copy of what main has learned: today J 1285.1 law 1369.9 rise +84.8 coldest -5.30 to -5.77 under the minimum 32.39 to 34.24 held1.04 0.86 0.86 0.86 sd 0.14 0.67 0.67 0.67 windows 884 days 0-35 offset 0.0
small-wanted w0 shadow on an empty copy: today J 1285.1 law 1285.1 rise +0.0 coldest -5.30 to -5.30 under the minimum 32.39 to 32.39 held1.01 1.00 1.00 1.00 sd 0.32 0.58 0.58 0.58 windows 167 days 0-6 offset 0.0
```

Who calls alike (E3 refuses a correlation of 0.9 or more, and on for over 95 % of the time):

```
sun w0 ten days of calls: room 0 on 0.94 of the time, others 1.00; its correlation with them [nan, nan, nan], room 1 with room 2 nan
one-at-17 w0 ten days of calls: room 0 on 1.00 of the time, others 1.00; its correlation with them [nan, nan, nan], room 1 with room 2 nan
equal w0 ten days of calls: room 0 on 1.00 of the time, others 1.00; its correlation with them [nan, nan, nan], room 1 with room 2 nan
small-wanted w0 ten days of calls: room 0 on 1.00 of the time, others 1.00; its correlation with them [nan, nan, nan], room 1 with room 2 nan
small-open w0 ten days of calls: room 0 on 1.00 of the time, others 1.00; its correlation with them [nan, nan, nan], room 1 with room 2 nan
```
