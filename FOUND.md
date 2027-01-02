# FOUND: live design review of R13-NZONE-VALVE-HOUSES, for the designer

Second version, 01:30Z, against the note at 0859267645 (the first was against the spike alone). Heaviest first.
Marks: [rows] from your own out/; [read] from main's code; [run] my probe on a copy of valve_houses.py, rows at the end.

1. **Rule 1 never opens: `reason` empty IS the 0.30 bound the note refuses.** [read, run] `_update_reason` (emitter_learning.py) gives None
   only when every room's sd is at or under `TOTAL_ONLY_SD` 0.30, else `total_only`. In all your rows rooms 1 to 3 stand at 0.56 to 0.78;
   after 30 days in my run still 0.60, `total_only`. And `reason` is a word per sample, not a state: every refused sample (hot water,
   defrost, a missed reading) writes `collecting` (`_void_learner`), a pump without a heat meter flips it with the pump. With "evidence
   lost: C11 writes the setpoints back" each hot-water run would end control and rewrite every thermostat. Wanted: a condition on
   stored counts (the total's own sd, `count`, `states_disagree`), and what it says about a room whose split was never taught (see 3).
2. **The house that updates is not in the proof.** [read, run] Rule 6 puts the learner right from the day control is chosen. The learner
   forgets with a half-life of 365 days. A home that has run a month or a winter on main's readings keeps those figures; E7 opens after
   7 days of shadow. Your ten warm days start from an EMPTY learner on rules 3 to 5, which is a new home only. My rows: 30 days on
   main's readings, 7 on yours, then the law. Wanted: the learner starts over when control is chosen (with what today's plan then
   does said aloud), or every valve house with groups gets the right readings from the update, claimed by name.
3. **"Within 5 % of the truth" holds only where all rooms are wrong alike.** [rows] out/split.txt, which the note does not name: one small
   emitter, open, one emitter -40 %: learned 1.42 / 0.93 / 0.93 / 0.93 on rules 3 to 5, the same as on main's. There R - P main is +0.88
   (null 0.43), 1.2 Kh more under, the coldest room -6.88 against -6.62: it fails your own rule. In the five cells one common error
   makes the split right before the first day, and your budget says what 10 % in three rooms costs: up to 105. So the split does need
   a gate or a row of its own. Put split.txt in the table.
4. **The sunny room clears on the readings, not on the law.** [rows] Same readings on both sides, W all - P all: +3.2, +1.0, -2.5, +1.8, +2.4,
   -2.8, +2.9 (w0,1,2,3,4,5,7): mean +0.8, 5 of 7 worse. P all - P main is -2.7. So that home does best with rules 2 to 5 and no
   ceiling. And W restarts from the last plan's PUMP too, which today's arm does not get: run P with the same extra start.
5. **Rule 5 (the sun) pays nothing in your rows.** [rows] R all - R shift in the sunny cell: -0.12, +1.07, -0.97; in the other four cells
   equal to the last figure. In a real home the sun per room is a guess from window shares, in yours it is the plant's own. Simpler
   shape: strike rule 5 and test 3, or show the row where it pays, with the share wrong by half and by two.
6. **Rule 4 replaces a measured state by a modelled one.** [read, run] Behind an on/off thermostat or actuator `hvac_action` IS the
   opening, and clip(setpoint - air + 0.5) is not: a room that holds its setpoint reads 0.5 whatever the valve does. In your plant the
   thermostat is the law, so rule 4 cannot lose there. Rows with band 0.1 follow.
7. **Rule 6 and the failure table disagree.** [read] "A cell fails: today's plan for every house behind a valve, rules 2 to 5 land." But they
   act where control is CHOSEN. A home that ticked the box and is held by `throttled_valve` then gets another plan (your worst
   weather +10.2) and no control in return. Tie rules 2 to 5 to rule 1's answer, or say so. C13's "until the first write bit for bit" is a
   clause of the approved umbrella; changing it is the orchestrator's decision, to be named as one.
8. **"No room is colder" is not what table.py measures.** [rows] It averages Kh over the house. Your `coldest` column: one room at 17
   -0.63 to -0.78 (w1), -0.77 to -0.92 (w4), -1.04 to -1.14 (w7); equal rooms -1.29 to -1.37 (w7), -1.33 to -1.39 (w5). Print Kh per room.
9. **Every valve in the proof is set exactly right.** [read] The plant's curve is the house's own loss over its emitters, its shift 0. Mode
   `manual` means a person set it. Your budget says a curve 3 K too low in the plan costs 48 to 173, and the reading lapses after an
   hour and waits while one room is over target. Rows with the real curve 3 K up and 3 K down follow.
10. **First-day questions of the builder.** [read] `valve_evidence` in valve_store.py needs `_plan_stay_reason` from emitter_learning.py, which
   imports valve_store: a cycle. Put it beside E1 to E7 in room_alloc.py. Test 7 (84 rows, nine weathers) is no test of a suite: where
   does the harness live, and which row runs in the gate, so that a later change of the law cannot undo the five cells unseen? The
   standing start is a neighbour's line; this group needs a red test on it.
11. From the first version, still open: the null arm is a gift of 0.05 K, below P in 15 of 15 rows, and is read as an allowed RISE; cells
   judged by the mean while single weathers rise (equal rooms +4.8 in w0); R13-EMITTER-KNOWN moves the learner's start (rows follow).

## Rows from my probes (rise is against today's code in the same house)
```
switch 30d one-at-17 w0 on main's readings 0.58 0.95 0.95 0.95 sd 0.16 0.60 0.60 0.60 windows 719 days 0-29 reason total_only
switch 30d one-at-17 w0 P main  J   252.068 rise   +0.000 under  26.191 coldest -1.275 held at the first write 0.58 0.95 0.95 0.95 sd 0.15 0.60 0.60 0.60 windows 884 days 0-35 cpu 13
switch 30d one-at-17 w0 R all   J   290.387 rise  +38.319 under  26.783 coldest -1.617 held at the first write 0.55 0.99 0.99 0.99 sd 0.16 0.58 0.58 0.58 windows 884 days 0-35 cpu 33
```
