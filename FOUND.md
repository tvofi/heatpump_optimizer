INCOMPLETE. Live design review of R13-SEAM-OBJECTIVE, findings for the designer, newest first. Read against the draft a38709f9a2 and the prototype 63118c3f11, on R13-SEAM-SOLVE-RECORD's head 80fbac41a8 (this group's ground, GROUPS `after`).
"Measured" = a number from your own files or a probe; "read" = from the code.

## Round 7 (01:48Z): rounds 5 and 6 on commit 3 are withdrawn; the loop itself is the finding

I wrote that two lived days turn the reading in favour of the peak smoothing. They do not: the interval between plans does. Chosen set against the base, `peak_today` fed, each day's peak charged; paid, then with the heat left settled:
  1z no tank dhw, one day, every 4 h: +15.08, +9.35
  1z no tank dhw, two days, every 6 h: +9.51, +9.11 (265.13 -> 274.64)
  1z no tank dhw, two days, every 8 h: -4.97, -4.15 (252.03 -> 247.06)
  1z no tank, two days, every 8 h: -7.52, -6.89 (212.99 -> 205.47)
At 4 and 6 h the smoothing costs more, as your table says. Leaving commit 3 out is supported; I have no case for it.
What stays is the loop [blocking: harness]. The base against itself, same house and same two days, pays 265.13 at 6 h and 252.03 at 8 h: 13.1 SEK from the interval alone. The note decides commits 2 and 3 on differences of 0.1 to 8.6 SEK at 4 h, while a home plans every 30 minutes (`DEFAULT_OPTIMIZATION_INTERVAL`). Smallest change: run the loop at the interval a home plans at, print the base's own spread beside every row, and call nothing better or worse inside it.
Possible cause, not proven: a better solver buys heat in dear hours for a peak tomorrow that the lived day does not reach. That is the price of the plan's end (#4658), not the smoothing.

## Round 6 (01:45Z), WITHDRAWN by round 7: two lived days turn the reading on commit 3

`1z no tank dhw|tariff`, 48 h lived, `peak_today` fed, each day's peak charged at 25 per kW over 3.0, re-planned every 8 h: paid 252.03 -> 247.06 SEK (-4.97), with the heat left settled as you do -4.15; the two days' peaks 4.31 and 4.21 -> 4.12 and 3.80 kW. Your table has this house at +5.40 paid, +3.52 settled. So the refusal of commit 3 rests on the loop being one day long: a day pays for the warmer house, the day after gets the lower peak. Write "not decided" and read two days or more before #5088 is left open.

## Round 5 (01:46Z): the note handed in at 79231c5831

Taken and right: F1, F3(a), F5, F6 (one list of stores, the settlement moves), F8, F9. F4 and F7 stand in your own table of what is owed.

Open:
1. (WITHDRAWN by round 7) Commit 3 is refused on a reading that cannot decide it. Your condition is "unless the one-zone houses turn". With `peak_today` fed and one more day planned from each end state by one solver, `1z no tank dhw` turns: day paid 127.91 -> 142.99, next day's score 123.76 -> 106.35, together 2.3 SEK cheaper. That is no proof for it either: the next day there is a plan's score, and your table shows what such scores are worth in a lived day. Two lived days decide, each day's peak fed and charged. Until then write "not decided"; "a dearer day at home" is more than one day can show.
2. "Commits 5 and 6 only the published saving" still stands in Shape, and is measured false for 6 (round 4, F10).
3. HOT-WATER-STEP's carries 5, 6 and 9 still have no line (round 4, F11).

## Round 4 (01:40Z)

F2, corrected: a lived day is no fair judge of the peak smoothing, yours or mine. Traced on `1z no tank dhw|tariff` with `peak_today` fed as the product feeds it: from 12:00 the chosen set's plans run flat at today's paid peak (4.37 kW), also through the dearest hours 16 to 20 (12.4 kWh against 8.4), because a warmer house lowers tomorrow's peak. The day costs 9.35 SEK more, and what it buys falls after the day's end, where the loop books heat at the mean price over a COP of 3 and a lower peak at nothing. So my +9.35, your +3.52 and the four-house sum say nothing for or against commit 3 yet.
  Smallest repair: from each end state solve one more day with ONE solver for both trees, tomorrow's peak at the month's threshold, and add its score. Reading with that added (base -> chosen set):
    1z no tank dhw|tariff: day paid 127.91->142.99, next day's score from its end 123.76->106.35, sum -2.32 SEK | peaks 4.33->4.37 kW, next day 4.03->3.55 | heat left 338.9->350.6 kWh

F10 is measured and stands: commit 6 moves plans. `1z small pump dhw`, the cold day 5 K milder: the limit alone moves 3 steps (score 57.536 -> 57.504); `2z small pump valve dhw`, the same day: 22 steps (82.996 -> 82.893). On days where the pump runs flat out nothing moves. Write "5 only the saving; 6 also the plan of a house with hot water whose pump is at its limit for part of the day" and put that row in the null control.

F11, by number. Of the seven carries HOT-WATER-STEP hands over, your table holds 13 as "R12 (a)", 14 as "(b)" and 17 under COMFORT-MONEY; 13 stays "open", which is no owner. Three are in no line:
  5: a cap round's second descent starts at 0.9 of the quiet plan, read 0.2 to 0.5 SEK cheaper in eleven ceilings of the 300 l house. That is a start of a room descent, so this stage's.
  6 and 9: two judges of missed hot water walk the tank differently where the pump is derated. HOT-WATER-STEP says "the one judgement" is yours, you say it is theirs.

## Round 3: three more, and one figure corrected

Correction to F6: seven of the twelve kinds measured are priced unlike after commit 5, not five: 35 l and 90 l behind a valve (one and two zones), and two zones without a valve at 35, 90 and 500 l.

F10 [the note's claim is wrong] "Commits 5 and 6 only the saving." Commit 6 changes `_compute_baseline_power`, and that power is also the anchor and the energy of several starts: `_solve_with_dhw` sets `anchor_power = ref.baseline_power`, and `_space_only_starts` / `_dhw_space_starts` rank starts by the reference's kWh. A house with hot water whose pump is at its limit gets other starts, so its plan can move. Smallest change: say so, name these houses in the golden claim and in the null control, or hand the starts the reference without the limit. Reading: see "Raw readings".

F11 [blocking: carries without an owner] HOT-WATER-STEP's design (760f1c82d3, line 123) hands carries 5, 6, 9, 12, 13, 14 and 17 to this group: "the rooms' descents and the one judgement of missed water". Your `carries.txt` says of the same seven "read, never written, here". Each side says the other builds them. Take each by number: built here in commit n, or back to that group with the reason, agreed with its designer.

F12 [what its builder asks on the first day] The note orders the work after six groups in `optimizer.py`, and says of SOLVE-RECORD only "read how it carries the smoothing". That head is readable now (80fbac41a8): `_descent_pair`, `_peaks_can_tie`, `_committed_ends`, no `free_batch`, no second memo, one `descent` argument. Write `_smoothed`'s signature for that head; the one in the note (`true, pair, bounds, cands, maxiter, args, descent`) belongs to a tree the builder never sees.

### Raw readings of this review
    tariff day lived, today's peak fed as the product feeds it, chosen set against the base:
    lt_set.json      1z no tank dhw|tariff        peak 4.33->4.37 kW | energy 94.78->108.73 | with peak, heat left settled -36.95->-27.60 = +9.35 | first plan's score -3.54
    one cold day's plan, reference with and without the limit beside hot water:
    1z small pump dhw cold schedule the same: True | steps moved 0 | score 401.178 401.178 | reference SEK 102.17 87.57 | saving % 8.10 2.14 | cpu 0 0
    2z small pump valve dhw cold schedule the same: True | steps moved 0 | score 3604.556 3604.556 | reference SEK 102.41 87.58 | saving % 3.23 -4.12 | cpu 1 1

## Round 2 (01:30Z): what my probes changed

F3 is NOT blocking any more; its half (b) is withdrawn, I was wrong. Measured on your prototype with `ref,refd`: a house run by the reference's own thermostat for four days, then scored as a plan (1z and 2z small pump with hot water, -20 to -4 C, daily swing x1 and x2, 36 cases). Where the pump stands at its limit the saving is 0.00. Else at most 0.22 SEK of 68 (one zone) and 0.95 of 62 (two zones, valve). Starting the held walk under the same limit moves it by 0.06 at most, so the full-pump start does no harm. What stays is (a): one function for the reference tank's flat kW, not a second copy.
  For commit 6's test: "a saving of 0" needs a tolerance. The rest is heat made in other hours, booked at the refill price; 1.5 % of the reference's bill covers the worst case above.

F6 is measured and stands [blocking: class open]. The same end state, buffer 5 K colder, your prototype with `surv`; SEK charged by the objective / by the settlement:
  500 l behind a valve, one zone 2.15 / 2.15, two zones 2.16 / 2.16 (the null control: your change is right there)
  35 l behind a valve (the default tank), one or two zones 0 / 0.10; 90 l behind a valve 0 / 0.26
  two zones without a valve: 35 l 0 / 0.10, 90 l 0 / 0.26, 500 l 0 / 1.43; one zone without a valve 0 / 0 at every size
  So "priced alike, per kind of tank" is false after commit 5 in seven of the twelve kinds above. Say which side moves. If the objective takes the row, the plans of the default tank move: name those houses in the null control. If the settlement drops it, their booked saving moves.

F2, seen: your loop now raises the threshold by the executed hours. Two points left [blocking: evidence for commit 3].
  (a) You raise the month's threshold. The product raises today's alone until three days stand above it (`peak_today`, `tariff._window_thresholds`); with the month's raised, tomorrow's peak is free in the evening's plans.
  (b) Your lived rows carry no peak charge. With 25 x (peak - 3.0) added, heat left settled as you do, the chosen set against the base:
      2z 500 l valve -3.23 | 2z 500 l valve dhw +0.90 | 2z no tank dhw -0.81 | 1z no tank dhw +3.52 SEK, sum +0.4 (no fair judge: see round 4)
      The first plan's score fell by 2.7 to 3.6 in all four. So the gain of first plans (-105 over 32 houses) is not seen in a lived day, and your `nohinge` row puts the whole +3.52 on the smoothing. Commit 3 needs the rest of this loop, or leaves the set. 1z no tank dhw with `peak_today` fed is running here; its figure comes next.

F9 [evidence] `2z gas|tariff` in your hinge0 gains 0.104 K h above the ceiling; the note names no house that gets warmer than its limit. Name it with its cost.

## Round 1 (01:15Z)

F1 [blocking: brief not met, class open] Two continuations stay. The brief: "one descent stage for both solve paths ... the second continuation is removed here and nowhere else". The draft renames `_with_continuation` to `_smoothed` and keeps `_with_group_continuation`: two before, two after. That function IS the second one: SOLVE-RECORD's STATE.md names it and leaves it to you alone.
  Who meets it: every house of zone groups with a peak tariff and no start price. Measured in your own readings: `3 groups|tariff` is the one cell of 32 the peak smoothing does not move (hinge0 = base, 102.637, same schedule), so #5088 stays open for the n-zone houses this round builds.
  Smallest change: one stage, and WHAT it smooths is a value: (corner width K, floor price scale, peak hinge), (0.1, 1, hinge) for two floors, (0, 1/K, hinge) for groups; ends kept = best 2 + best start as it stood, for both. Then `_with_group_continuation` goes and `opt._breach_width_k` / `opt._floor_l1_scale` are set in one place. Arm to run: `3 groups` with and without hot water, cold and tariff, old against new.

F2 [blocking: evidence] The deciding loop is not the home's loop on the tariff day. `kinds.py --mode loop` keeps `peak_threshold_kw=3.0` and never sets `peak_today`, so each of the six plans pays again for a peak the day has already had. The product hands both to every solve (`solve_record.py:48-52`, `PeakTracker.threshold_kw`, #4663). Your first row shows why it matters: `2z 500 l valve dhw|tariff`, first plan's score -3.64, lived day +2.10 paid, peak 4.57 -> 4.82 kW.
  Smallest change: after each executed piece set `opt.config.peak_today` and the threshold from the executed hours, as the tracker does; run the tariff day again; the cold day stands.

F3 [blocking: one fact, two owners; class open] The reference's pump limit. (a) The prototype writes the reference tank's draw a second time (`refd`: setpoint, mean COP, draw + standing loss) beside `DhwPlanner._baseline_dhw_economics`, which owns it: a copy the brief forbids ("one new copy costs 8.9"). (b) Three places ask what the reference's pump can do: `_compute_baseline_power`, `_pump_unreachable` and `rated_kw` in `_thermostat_held_state`. Only the first gets the limit beside hot water, so the reference starts from a house its own pump cannot hold, which is the finding's first sentence.
  Smallest change: one function for the reference tank's flat kW (planner), read by the economics and by one `room_kw` handed to all three.

F4 [blocking: ground] On SOLVE-RECORD `_descent_pair` already relaxes the peak term where peaks can tie (`_peaks_can_tie`, #5259), plans are ranked by the exact sum, `_committed_ends` hands on every end there, and `free_batch` and the second memo are gone. `_hinged` is a second answer to the same question, "which terms does a descent take smooth". MAX-DESIGN.md: the base is the newest heads below you. Write the shape on 80fbac41a8 with one rule for both, and read the peak row there; the prototype's numbers for it are of a descent that no longer exists.

F5 [evidence] The walk from the measured house: on SOLVE-RECORD the reference takes `step_hours` at every caller (its live review's F1: without the hour a learned profile of people's heat entered the saving by 2.2). Neither of the prototype's two walks passes it. The held walk is already in the frame (`_Reference.baseline_power`, `baseline_end`), so one more walk is enough, not two.

F6 [commit 5's test as written is red, or silent] "Objective and settlement price the same end state alike, per kind of tank." A tank that is modelled but is no store is in the settlement and not in the objective: `buffer_modelled` (two zones, or a valve) against `buffer_is_store` (a valve and 100 l or more); `_buffer_survival` answers 1.0 there. That is every valved house under 100 l, the 35 l default among them, and two zones on 500 l without a valve.
  Smallest change: one list of stores (mass x share that survives, track, ceiling) in `heat_price.py`, read by `_terminal_cost`, `_deferred_energy_cost` and `_stored_thermal_energy`. That is also what "one owner" in the draft needs: a share under a key `_kept` in a dict of temperatures is none.

F7 [evidence] `kinds.py` runs 48 half hours; a home runs 96 quarters (`time_step_minutes = 15`). From 64 unknowns `_multi_start_minimize` takes another path (one shared memo, batch scores). Add 15-minute rows, and the kinds R13-SEAM-SPEED lists above 60 s: its `tests/work_budgets.json` holds Pi 4 seconds and gradients per kind, "may only fall". A second descent adds gradients to exactly those with two zones and hot water. Say which rows rise, and what pays.

F8 [paper] #4932 (the combi tank held as one temperature) is in the group's issue list and in no line of `carries.txt`, which claims every issue.

Followed and found right so far: the source's price is never negative (`hybrid_source.cost_per_kwh` refuses it), so the clamp at 0 needs no twin there; the month row's stored heat is uncapped on purpose and must not get the surviving share (its steps telescope over plans); the hot-water tank's end is capped at what the plan owes at the horizon's end, so its start needs no settling.
