# FOUND: live design review of R13-NZONE-VALVE-HOUSES, for the designer

Fourth version, against the note at 0859267645. Numbers as in the second version; 1, 2, 6 and 14 have new rows.
Marks: [rows] from your own out/; [read] from main's code; [run] my probe on a copy of valve_houses.py, rows at the end.
Heaviest: 2, 1, 3, 12, 4.

1. **Rule 1 never opens: `reason` empty IS the 0.30 bound the note refuses.** [read, run] `_update_reason` (emitter_learning.py) gives None
   only when every room's sd is at or under `TOTAL_ONLY_SD` 0.30, else `total_only`. In all your rows rooms 1 to 3 stand at 0.56 to 0.78;
   after 37 days in my run still 0.58, `total_only`. And it measures the start, not the knowledge: from a start three times too strong
   the strengths are right within 4 % after ten days and the sd is 1.7 to 2.0; from one three times too weak they are 4 to 7 % off and
   `reason` is None. Besides, `reason` is a word per sample, not a state: every refused sample (hot water, defrost, a missed reading)
   writes `collecting` (`_void_learner`), a pump without a heat meter flips it with the pump. With "evidence lost: C11 writes the
   setpoints back" each hot-water run would end control and rewrite every thermostat. Wanted: a condition on stored counts (`count`,
   the total's own sd, `states_disagree`), and what it says about a room whose split was never taught (see 3).
2. **The house that updates gets clearly worse, and it is not in the proof.** [run] 30 days on main's readings, control chosen, 7 days of
   shadow on rules 3 to 5 (E7), then two days of the law, against today's code in the same house:
   one room at 17, w0: 252.1 to **290.4, +38.3 (15 %)**, coldest room -1.28 to -1.62; one small emitter at wanted, w0: 1285.1 to **1372.3,
   +87.2 (7 %)**, coldest -5.30 to -5.78; equal rooms, w1: +2.0, coldest -0.84 to -1.14; small emitter, open, w0: -8.2. The same readings
   WITHOUT the law: -7.4, 0.0, +6.3, -11.1. Your rows for the first two cells say -6.2 and 0.0. Cause: the learner forgets with a
   half-life of 365 days, so at the first write the room at 17 is still held at 0.55 of its strength, the three others of the small-emitter
   house at 0.86. Your ten warm days start from an EMPTY learner on rules 3 to 5: a new home only. Wanted: the learner starts over when
   control is chosen (say what today's plan does meanwhile; rows follow), or every valve house with groups gets the right readings
   from the update, claimed by name; and "a month on main's readings, then chosen" as a row of the proof and a red test.
3. **"Within 5 % of the truth" holds only where all rooms are wrong alike.** [rows] out/split.txt, which the note does not name: one small
   emitter, open, one emitter -40 %: learned 1.42 / 0.93 / 0.93 / 0.93 on rules 3 to 5, the same as on main's. There R - P main is +0.88
   (null 0.43), 1.2 Kh more under, the coldest room -6.88 against -6.62: it fails your own rule. In the five cells one common error
   makes the split right before the first day, and your budget says what 10 % in three rooms costs: up to 105. So the split does need
   a gate or a row of its own. Put split.txt in the table.
4. **The sunny room clears on the readings, not on the law.** [rows] Same readings on both sides, W all - P all: +3.2, +1.0, -2.5, +1.8, +2.4,
   -2.8, +2.9 (w0,1,2,3,4,5,7): mean +0.8, 5 of 7 worse. P all - P main is -2.7. So that home does best with rules 2 to 5 and no
   ceiling. And your W restarts from the last plan's PUMP as well as its ceilings; part 1 point 5 names the ceilings alone, with the
   first plan's heat held, and today's arm gets no such start. Rows with the ceilings alone, and with today's plan restarted, follow.
5. **Rule 5 (the sun) pays nothing in your rows.** [rows] R all - R shift in the sunny cell: -0.12, +1.07, -0.97; in the other four cells
   equal to the last figure. In a real home the sun per room is a configured share, in yours it is the plant's own. Simpler shape:
   strike rule 5 and test 3, or show the row where it pays, with the share wrong by half and by two.
6. **Rule 4 replaces a measured state by a modelled one, and an on/off house gets worse.** [read, run] Behind an on/off thermostat or actuator
   `hvac_action` IS the opening, and clip(setpoint - air + 0.5) is not: a room that holds its setpoint reads 0.5 whatever the valve
   does. In your plant the thermostat is the law, so rule 4 cannot lose there. With the plant's band at 0.1 K (the umbrella's on/off),
   one room at 17, w0: learned 1.56 of the truth in that room, and the law costs +12.8 (244.1 to 256.9); equal rooms, w1: learned 1.23 to
   1.26 in all four (the law still gains there). Wanted: on a thermostat that only says on or off, its own share of time on.
7. **Rule 6 and the failure table disagree.** [read] "A cell fails: today's plan for every house behind a valve, rules 2 to 5 land." But they
   act where control is CHOSEN. A home that ticked the box and is held by `throttled_valve` then gets another plan (your worst
   weather +10.2) and no control in return. Tie rules 2 to 5 to rule 1's answer, or say so. C13's "until the first write bit for bit" is a
   clause of the approved umbrella; changing it is the orchestrator's decision, to be named as one.
8. **"No room is colder" is not what table.py measures.** [rows] It averages Kh over the house. Your `coldest` column: one room at 17
   -0.63 to -0.78 (w1), -0.77 to -0.92 (w4), -1.04 to -1.14 (w7); equal rooms -1.29 to -1.37 (w7), -1.33 to -1.39 (w5). Print Kh per room.
9. **Every valve in the proof is set exactly right.** [read] The plant's curve is the house's own loss over its emitters, its shift 0. Mode
   `manual` means a person set it. Your budget says a curve 3 K too low in the plan costs 48 to 173, and the reading lapses after an
   hour and waits while one room is over target. Owed: the real curve 3 K up and 3 K down.
10. **First-day questions of the builder.** [read] `valve_evidence` in valve_store.py needs `_plan_stay_reason` from emitter_learning.py, which
   imports valve_store: a cycle. Put it beside E1 to E7 in room_alloc.py. Test 7 (84 rows, nine weathers) is no test of a suite: where
   does the harness live, and which row runs in the gate, so that a later change of the law cannot undo the five cells unseen? The
   standing start is a neighbour's line; this group needs a red test on it.
11. **Equal rooms lose in w0 with everything known exactly.** [rows] budget.txt, equal, w0: law 414.7, today 409.9, first plan 409.9, with loss,
   emitters and curve right. So the +4.8 is the ceilings' own, in the house where the umbrella says a ceiling can earn nothing; what is
   left wrong there is the mass (the cell is "leaky, light"), which nothing learns. The mean over weathers hides it. Part 1 (Evidence) asks
   for another floor than yours: the spread of rule(no-op, equal rooms) - today, "any repeatable rise above that floor fails the row".
   Your null arm is a gift of 0.05 K, below P in 15 of 15 rows, read as an allowed RISE. Use the umbrella's floor, print every weather.
12. **Rule 4 meets a second reader of the same thermostat.** [read] `_nzone_vectors` sets `water_moves` false when `hvac_action` says idle, and
   `_open_parts` then gives 0 whatever `thermostat_open` holds. With rule 4 an on/off room is read as its on-share TIMES the law's
   opening, about half the truth, and a radiator valve that reports idle while half open is read as shut. In your harness both come from
   the same number. Say which wins, set both in the one place that builds the sample, and test the pair "idle, 0.2 K under".
13. **The valve's reading is not stored, only the fact that it was read.** [read] `ValveCurveShift` lives in memory (thermal_learning.py:426). "A
   restart does not end control" then means: controlled, with shift 0, until the valve regulates again with every room under target.
   By your budget that costs 48 to 173 where the curve is 3 K low. No new ceilings while `current()` has no live reading, or store it.
14. R13-EMITTER-KNOWN moves the learner's start to the weaker of first figure and nameplate. [run] Found right where all rooms are wrong
   alike: from a start three times too strong or too weak the strengths are within 7 % after ten days. What the start does change is the
   sd, so any bound on it (1). The note should still say that the five cells are run on that base before the gate lands.

## Rows from my probes (rise is against today's code in the same house and weather)
```
switch 30d one-at-17 w0 on main's readings 0.58 0.95 0.95 0.95 sd 0.16 0.60 0.60 0.60 windows 719 days 0-29 reason total_only
switch 30d one-at-17 w0 P main  J   252.068 rise   +0.000 under  26.191 coldest -1.275 held at the first write 0.58 0.95 0.95 0.95 sd 0.15 0.60 0.60 0.60 windows 884 days 0-35 cpu 13
switch 30d one-at-17 w0 R all   J   290.387 rise  +38.319 under  26.783 coldest -1.617 held at the first write 0.55 0.99 0.99 0.99 sd 0.16 0.58 0.58 0.58 windows 884 days 0-35 cpu 33
switch 30d one-at-17 w0 P all   J   244.690 rise   -7.379 under  24.955 coldest -1.275 held at the first write 0.55 0.99 0.99 0.99 sd 0.16 0.58 0.58 0.58 windows 884 days 0-35 cpu 41
switch 30d small-wanted w0 on main's readings 1.02 0.84 0.84 0.84 sd 0.16 0.68 0.68 0.68 windows 719 days 0-29 reason total_only
switch 30d small-wanted w0 P main  J  1285.089 rise   +0.000 under  63.667 coldest -5.299 held at the first write 1.02 0.84 0.84 0.84 sd 0.15 0.68 0.68 0.68 windows 884 days 0-35 cpu 9
switch 30d small-wanted w0 R all   J  1372.324 rise  +87.235 under  62.972 coldest -5.780 held at the first write 1.04 0.86 0.86 0.86 sd 0.14 0.67 0.67 0.67 windows 884 days 0-35 cpu 32
switch 30d small-wanted w0 P all   J  1285.089 rise   +0.000 under  63.667 coldest -5.299 held at the first write 1.04 0.86 0.86 0.86 sd 0.14 0.67 0.67 0.67 windows 884 days 0-35 cpu 41
switch 30d equal w1 on main's readings 1.01 0.84 0.84 0.84 sd 0.15 0.68 0.68 0.68 windows 719 days 0-29 reason total_only
switch 30d equal w1 P main  J   211.318 rise   +0.000 under  23.250 coldest -0.837 held at the first write 0.98 0.86 0.86 0.86 sd 0.13 0.67 0.67 0.67 windows 884 days 0-35 cpu 14
switch 30d equal w1 R all   J   213.304 rise   +1.986 under  19.293 coldest -1.135 held at the first write 0.99 0.87 0.87 0.87 sd 0.13 0.66 0.66 0.66 windows 884 days 0-35 cpu 35
switch 30d equal w1 P all   J   217.640 rise   +6.322 under  24.666 coldest -0.978 held at the first write 0.99 0.87 0.87 0.87 sd 0.13 0.66 0.66 0.66 windows 884 days 0-35 cpu 45
switch 30d small-open w0 on main's readings 1.42 0.91 0.91 0.91 sd 0.16 0.74 0.74 0.74 windows 719 days 0-29 reason total_only
switch 30d small-open w0 P main  J   943.617 rise   +0.000 under  42.005 coldest -4.413 held at the first write 1.42 0.91 0.91 0.91 sd 0.15 0.74 0.74 0.74 windows 884 days 0-35 cpu 8
switch 30d small-open w0 R all   J   935.406 rise   -8.211 under  42.070 coldest -4.424 held at the first write 1.32 0.93 0.93 0.93 sd 0.15 0.72 0.72 0.72 windows 884 days 0-35 cpu 31
switch 30d small-open w0 P all   J   932.473 rise  -11.144 under  42.008 coldest -4.413 held at the first write 1.32 0.93 0.93 0.93 sd 0.15 0.72 0.72 0.72 windows 884 days 0-35 cpu 49
on/off   one-at-17 w0 learned main  duty 0.55 1.03 1.03 1.03 sd 0.29 0.56 0.56 0.56 windows 239 days 0-9 loss [0.77 1.03 1.03 1.03] reason total_only
on/off   one-at-17 w0 P main  duty  J   244.092 rise   +0.000 under  21.212 coldest -1.344 now 0.55 1.03 1.03 1.03 sd 0.27 0.56 0.56 0.56 windows 284 days 0-10 cpu 9
on/off   one-at-17 w0 learned all   duty 0.51 1.10 1.10 1.10 sd 0.33 0.53 0.53 0.53 windows 239 days 0-9 loss [0.67 1.02 1.02 1.02] reason total_only
on/off   one-at-17 w0 learned all   1.56 1.05 1.05 1.05 sd 0.16 0.55 0.55 0.55 windows 239 days 0-9 loss [1.74 0.93 0.93 0.93] reason total_only
on/off   one-at-17 w0 R all    J   256.873 rise  +12.781 under  22.262 coldest -1.389 now 1.60 1.04 1.04 1.04 sd 0.15 0.56 0.56 0.56 windows 284 days 0-10 cpu 23
on/off   equal w1 learned main  duty 0.93 1.01 1.01 1.01 sd 0.24 0.57 0.57 0.57 windows 239 days 0-9 loss [0.95 1.03 1.03 1.03] reason total_only
on/off   equal w1 P main  duty  J   283.948 rise   +0.000 under  29.718 coldest -1.558 now 0.92 1.01 1.01 1.01 sd 0.24 0.57 0.57 0.57 windows 284 days 0-10 cpu 9
on/off   equal w1 learned all   duty 0.94 1.02 1.02 1.02 sd 0.24 0.57 0.57 0.57 windows 239 days 0-9 loss [0.89 0.98 0.98 0.98] reason total_only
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
```
