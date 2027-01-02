# R13-SEAM-STEP-PASS: state

Written 2 Jan 2027, 00:50Z. Code: `refs/heads/handoff-wip/r13-step-pass-wip`. This file and RESULT.md: `refs/heads/probe/pre-t-fix-r13-step-pass`.
Base of the work: `handoff-wip/r13-hold-ledger-wip` at 5be658db90f4 (it holds write-door-wip ef20ecc172e2; its merge base with main is 4989674191b5). Main is at 33fe6194ce6a and is not merged in yet.

## Where it stands

- Done: the code below this group is read whole (write door, hold ledger, arbiter, duty switch, supply, circulation, disinfection, legionella, the coordinator's step). The finders' harnesses have run on the unchanged base (numbers below). Nothing is built yet.
- Next: commit 1 and 2 of the order below.
- Not run: no test suite, gate, closure, pin or architecture score.

## Before-numbers, at 5be658db90f4, unchanged code

| issue | harness (on the finders' branch `dispatch/judge-r13`, folder `reports-judge-pass1`) | before | wanted |
|---|---|---|---|
| #5092 hot water off is still written | D12/s1/dhw_off_writes.py | 8 of 8 houses written; 8 h (cold) and 6 h (mild) parked at 55 °C | 0; 0 |
| #5186 idle step, no supply switch, charges the tank | D16/s1/idle_tank.py | 90 of 90 min (two pumps), 60 of 90 min (two pumps) | 0 |
| #5236 select without a combined mode is never handed back | D16/s1/single_duty.py | 180 of 180, 180 of 180, 85 of 85 min; disinfection in heating only 1 | 0; 0 |
| #5103 space pump starts on a warm hot-water step | D16/s1-twin/d16_s1_twin_full.py | no number: the script stops on its own list of line numbers of the older tree | 0 starts |
| #5104 space pump is never paused without a curve output | D17/s1/n_circ.py | 0 of 24 warm idle steps; cold house 0 of 8 | 22; 0 |
| #5083 hot-water step the pump refuses switches the supply on | D16/s2-twin/h_f2_dhw_supply_mismatch.py | 5 of 5 | 0 |
| #5210 disinfection switch comes on late | D16/s2/late_disinfection.py | 246 min over 12 cells, worst 43 | 0 |
| #5211 reason of the step before is used at the boundary | D16/s2-twin/h_f4_stale_action_race.py | 10 K, both ways, and still 10 K after the supply's tick | 0 |
| the class of tonight (#5209, frequency for the plan's step) | D16/s2/freq_split.py | 365 of 1410 min | 0 |
| the same, duty kept or held | kept_leg.py (from the review of `handoff-wip/r13-freq-split-ready`) | b 1 write, 5 min; d 1 write, 10 min; a shown wrong 3 min, a15 8 min; h (no mode select) 1 write, 5 min | 0 everywhere |

## The design in one paragraph (ADR-R13-002)

One ticker. Each minute it runs one pass in the order the cycle has: cut the action again when the step has moved, arbiter row (mode, set-points), power switch, then the tail (disinfection switch, displacement, frequency, valve target, circulation). A state change of a slot runs the same pass. Each pass starts from one frozen record of what the house can do (`Reach`: hot water on, a power switch, the modes the select offers, a driven heat curve), and ends with one frozen record of what it served (step, duty, level in kW or none, time). Every later row reads that record; none of them works the duty out again with its own clock.

## The cures

1. **#5092.** With hot water off no row sends a hot-water set-point: not the duty rows, not the idle row, not the baseline at a release. The mode is not moved while the pump's present mode heats; a space step moves it only from a mode that does not heat, and then to one with hot water in it where the select has one. So a tank the pump heats by itself is not shut out. What the integration wrote before the option went off goes back through the hold ledger.
2. **#5186.** The idle row lowers the tank's set-point to the gate also where no power switch is configured: there the pump runs through the idle step, and a tank below its set-point would start a charge nobody planned. Exception: a tank measured under the tap's minimum keeps its set-point, as today. Houses with a switch: unchanged.
3. **#5236.** A select that offers only single duties gets a stated baseline: heating; hot water only while the tank is measured under the tap's minimum and its lease runs, or a disinfection is held. Today nothing is written there, so the last duty stands for ever.
4. **#5103, #5104.** "A curve drives the pump" is asked of the configuration (`heat_curve.commanded`) together with the displacement, and "the pump is on" becomes "this step gives the house heat" (the plan's space power, a boost, a fixed mode, an experiment). The cold rails (each zone's floor, the 0 °C rail) come first as before. Null control: a house whose tank stands between the pump and the emitters keeps the pump running, as only the proven tank stop may stand it there.
5. **#5083.** Judging the run (`note_charge`, once per step, changes the record) is split from reading it. The effective plan (a refused run taken out of both the hot-water power and the on-flag, unless the house is heated in that step) is made once, where the charge is carried today, and every reader gets it: the row, the supply, the peak guard, the hold on a stop, the early cut. The booked plan stays for the ledger's `not-startable`.
6. **#5211.** The reason of a hot-water leg is read from the plan's own step. The one pass cuts the action again before the row, so the two can no longer differ.
7. **#5210.** The guard reads the mode select live when the switch is due; where the select gives no reading back, our own written mode counts after its settling time. A refusal because of the mode is answered as owed, so the same pass tries it after the mode has landed and the next minute if it has not. No try is used up while the mode is still changing (a pump that takes ON only in a hot-water mode has two).
8. **Tonight's class.** Frequency write, watchdog and card read the served record. Levels: the plan's own leg as today; a kept charge at the level it runs at; a kept heating leg at the lowest of the band; a held disinfection, a sweep that stands down and the baseline have no level, so no frequency is written for them. The learners keep a split of their own (what the plan commanded), with a control of their own: a day with a mode that follows late and one with a mode that never follows.

## What the two groups below must give

- From the write door: the answer LANDED / OWED / HELD of the mode write and of the supply write (`write_record.Sent`), read by the pass before the disinfection switch and before the supply's own memory. Present at this base.
- From the hold ledger: an exit for an option switched off. `Restorer.ours` takes the configuration, so "hot water is on" is added there for the hot-water slot; present at this base. Also needed: what the mode read before the first write (`Hold.before`) for the hand-back of the mode, and that a restored slot clears the arbiter's own record (`_slot_restored`). Present at this base.
- Nothing of theirs has to change for this group as read so far.

## Order of the commits

1. Failing tests: each finding, tonight's class, and the four facts of `Reach` in the generality matrix.
2. `Reach` and the rows (#5092, #5186, #5236): pump_arbiter.py, pump_slots.py.
3. Circulation (#5103, #5104): pump_schedule.py, circulation.py.
4. The effective plan for every reader (#5083): duty_switch.py, pump_arbiter.py, supply_hold.py.
5. The served record and its levels (tonight's class): arbiter_record.py, pump_arbiter.py.
6. One pass (#5211, #5210) and carry 1: pump_arbiter.py, legionella.py, disinfection.py, arbiter_record.py.
7. Text: the arbiter's own table, docs/configuration.md, docs/how-it-works.md, the hot-water option's text.
8. Last and alone: coordinator.py. It wires the one pass (also where the cycle has no action, is stale or off), the live mode for the guard, the circulation's facts and the learners' split. It waits for the lead's word.

## The ten carries, first answer

1. Record marked loaded before it is read: built in commit 6.
2. ECL110 read-back without an age: to be read; build if it is this pass's reader, else name the owner.
3, 4, 9. Circulation part 2 to 4: each planned or refused in one line, after a new measurement.
5, 6, 7, 8, 10. Ground of R13-SEAM-POWER-LOOP (the power loop moves to a module of its own first): refused here with that reason, or built if the cause turns out to lie in the pass.

## Harm to keep out (each gets a control)

- A pump that takes the disinfection switch only in a hot-water mode and is slow: no try used up.
- A house without the hot-water option whose pump heats a tank: nothing takes its hot water away. The option's text says that nobody guards legionella there.
- No power switch and a plan that idles long: the tank never falls under the tap's minimum because of the gate.
- Space pump newly pausing: buffer, wood tank and combi store before the pump keep it running; every zone's floor is asked; a zone without a reading does not count as warm.

## Ruled out

- A re-cut inside the supply's ticker only, or ordering the tickers by comment: the ADR refuses both, and #5211's number stays 10 K.
- Clearing only one of the two halves of a refused run: the harness still switches the supply on once with either half alone.
- Asking outside the pass whether `rec.kept_at` is this instant: true only inside the pass, so it fails on a real clock.
