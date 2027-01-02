# R13-SEAM-STEP-PASS: state of the work

Written 2 Jan 2027, 01:38Z. Code: `refs/heads/handoff-wip/r13-step-pass-wip` at 573c15ac2225, three commits on `handoff-wip/r13-hold-ledger-wip` 01e5fb170141. This file and RESULT.md: `refs/heads/probe/pre-t-fix-r13-step-pass`. Work tree: `/srv/ci/fix/fsp/w` on hpo-burst2, clean.

## Next command

    cd /srv/ci/fix/fsp/w && grep -n FAIL ../out/fa_c3.txt; tail -3 ../out/fa_c3.txt; cat ../out/c3/n_circ.txt; git fetch -q origin && git merge origin/handoff-wip/r13-hold-ledger-wip

`out/fa_c3.txt` is the whole of tests/features_actuation.py at 573c15ac2225, started 01:37Z in the background. The base has moved on (b0f0e2cc516a at 01:35Z); merge it in, then run the two sections and the finders' harnesses again. Then step 4.

## Steps

| step | what | state |
|---|---|---|
| 1 | failing tests for the rows (06577f9211) | pushed |
| 2 | `Reach` and the rows, #5092 #5186 #5236 (c086d2faa25a) | pushed |
| 3 | space pump, #5103 #5104 (573c15ac2225) | pushed; not complete without step 8, see below |
| 4 | effective plan for every reader, #5083 | not begun |
| 5 | served record and its levels (frequency for the duty served) | not begun |
| 6 | one pass, #5211 #5210, carry 1 | not begun |
| 7 | text | not begun |
| 8 | coordinator.py, alone, on the lead's word | not begun |

## Measured after steps 2 and 3

| what | on | result | before, at 5be658db90f4 |
|---|---|---|---|
| D12/s1/dhw_off_writes.py | c086d2faa25a | written in 0 of 8 houses | 8 of 8 |
| D16/s1/idle_tank.py | c086d2faa25a | 0 of 90 min on all four pumps; its null controls 0 | 90, 90, 60, 60 |
| D16/s1/single_duty.py | c086d2faa25a | 0 of 180, 0 of 180, 0 of 85 min; disinfection in heating only 0; its null controls 0 | 180, 180, 85; 1 |
| kept_leg.py | c086d2faa25a | as before: b 1 write 5 min, d 1 write 10 min, h 1 write 5 min, a shown wrong 3 min, a15 8 min | the same; step 5 is to cure it |
| own section, the rows, 8 checks | c086d2faa25a | 8 pass | 7 fail on 01e5fb170141; the eighth is the null control |
| own section, the space pump, 2 checks | 573c15ac2225 | 2 pass | on 01e5fb170141 the first fails, the null control passes |
| D17/s1/n_circ.py | 573c15ac2225 | paused 24 of 24 warm idle steps without a curve output (the finder wanted 22, the number its perturbed arm gave before the change), 24 of 24 behind valve and buffer, 0 of 8 in the cold house, 0 of 24 with a curve output | paused 0 of 24, 24 of 24, cold house 0 of 8, curve output 0 of 24 |
| tests/features_actuation.py, whole | 573c15ac2225 | started 01:37Z, still running at 01:40Z; its output is buffered, so the file is empty until late | not run on the base |

Not run on any commit: the other suites, the gate, closures, pins, tests/doc_claims.py, `tests/closure.py no-copies`, architecture score, the null control over 432 houses. tests/structure.py has run on 01e5fb170141 only (`out/structure_base.txt`, not read).

## Open points in what is built

- **Step 3 must not be merged without step 8.** `circulation.SpaceFacts.served` (the heat pump serves the house now, whatever the plan books) has a default and nobody fills it. Until the coordinator hands it over, a heating leg kept over a hot-water step would leave the space pump standing while the heat pump heats the house.
- `_leased` now keeps counting while a heating leg is kept on a step that asked for hot water. That line is read for every select, not only for those without a combined mode. Its effect on the other kinds of house is not measured: the 432-house null control is owed before this stands.
- The check "D16-k2-11 domain" in tests/features_actuation.py expects 50 °C on an idle step with no power switch. Step 2 makes that the gate (30 °C) unless the tank is short of the tap. The expectation is not changed yet, so that check is expected to fail in `out/fa_c3.txt`.
- The circulation grid check was changed in step 3: it demanded that the pump behind a 500 L tank stands on an idle step. It now stands there for the tank stop alone, because the plan gives the rooms heat out of the tank on steps where it books no power. That the old rule would have cost such a house comfort is reasoned, not measured: a closed-loop run is owed.
- docs/how-it-works.md, docs/configuration.md and the option's text say that with a wood tank outside the plan the pump "pauses in idle slots only". After step 3 it does not pause there. Step 7.
- pump_arbiter.py is over 2000 lines, so its added lines count against `module_excess_loc`: to be paid, not raised.
- #5103 has no number from the finder's script (it stops on its own list of line numbers). An own harness is owed; the recipe is its lines 1362 to 1383.

## Tools in /srv/ci/fix/fsp (this server only)

`bin/run_find.sh <tree> <label> [harness...]` finders' harnesses, output in `out/<label>/`; use the tree `t1`, never `w` (it copies files in). `bin/bg.sh <tree> <label>` my section alone, in the background. `bin/dbg.sh <tree> <snippet>` a snippet on the test file's names. `bin/ed.py <tree> <spec>` exact replacements; it writes block by block, so a refused spec may be half applied. `red` is the unchanged base with my tests.

The cut as written at 00:50Z follows.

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
