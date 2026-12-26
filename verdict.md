Fix review: merge fe7e676c978386b7284d0729b72779488c4e51a4
pending-ci: gate

Round 2, a delta review from b96f5e29. The group's own delta is the last four commits; the rest of that range is batch F3 and main. Every comparison is against b747001e, batch F3's head and this branch's base, which is still that branch's tip. The head merges with origin/main 959b258f; the ledger driver joins `tests/closures.json`, and no other file conflicts.

## The findings of round 1

| finding | now |
|---|---|
| 1, blocking: a charge whose set-point the probe never shows does not end | **resolved.** It ends at the set-point or 1 K under its highest reading, one rule for every install. In my 864 rows none reads worse on the owner's one number and none gets less space heat |
| 2, note: 39 more rows cost more | **resolved.** A run is judged once per plan step again; 0 of the 864 rows are worse |
| 3, note: the sentence on wrong flags | **resolved.** True now of my rows too: none has more wrong flags than the base |

The body is right that the old `cost` was not a cost. The new `one` prices the bill, the room's comfort and the end heat, and I used it for everything below.

## Measured here, base against head

| rows | moved | worse | better | wrong flags |
|---|---|---|---|---|
| the harness's 1008 install rows | 0 | 0 | 0 | 2148 to 1204, no row up |
| the 864 rows of round 1 | 18 | 0 | 18 | 2437 to 1324, no row up |
| 256 new rows: a second run 1 to 6 hours after a charge | 32 | 16 | 16 | 1914 to 176, no row up |
| 384 new rows: the probe unavailable for 1 to 30 minutes | 0 | 0 | 0 | 756 to 351, 19 rows up by one |

Flag cells: 172 to 19 of 476 wrong, and 10 to 7 without `later_both`; the judge's bar is 68 and 10. `--orders`: 9 with the flag up, 0 with it down, of 54. `tests/generality_matrix.py`: 73 rows, 27477 of 27477 pairs, the same at both ends.

**The two cells left to the review: not worse.** `later_both_2h` rises from 4.9491 to 4.9526 because the cell stops while the charge still runs. The 16 worse rows of my sweep, up to 0.0035, all end with the run's last step. With two more hours of plain heating behind the same plan, each of the 16 turns better, by up to 0.042, and none of the 128 longer rows is worse. For the cell itself the longer day reads 8.0399 at the base and 7.9977 here: the base opened the run early on a wrong flag and let the circuit cool to 23.7 °C, against 29.4 °C now.

## Finding

- Note: unread-tank-closed-run: where the tank probe goes unavailable inside a step whose run was judged closed, `note_charge` takes the plan's run for a charge although it has just judged that the pump will not make it. The flag then reads true while `run_open` is false, until the probe is back or the next step. The base read false there. 19 of 384 rows, one solve each, all with the plan's run crossing the start temperature. No row's energy, heat or one number moves, because the plan is fixed in this plant; a solve made in that window would be told of a charge that does not run, and in 9 of the 54 `--orders` cells that makes it buy hot water. It is short, it needs a sensor to drop out, and over all 384 rows the flag is still wrong less than half as often as before, so it does not block. The repair is one condition: an unread tank counts as a charge only where the run was not judged closed (`step is not None and rec.run_open is not False`). Tried here: 0 rows above the base, 330 wrong flags in place of 351, and `features_actuation` stays green at 600 of 600. It wants a check of its own.
  Carry: R12-SIMPLIFY-P03
- Note: scope-units: `check_scopes.py` fails at the head, D5 s2 at 4564 units against 4500. It fails at the base too, at 4552; this harness adds 12. The body names it and leaves it to the batch, which owns the split.
  Carry: dismissed: the base fails the same check and the batch owns it

## Mutation proof, by my own hand

| production code | `tests/features_actuation.py`, 600 checks |
|---|---|
| the head | all pass |
| the blocked head's code under this head's tests | 4 fail, "a charge whose probe never shows the set-point ends as the tank falls" among them |
| the 1 K fall removed | 2 fail |
| the peak replaced by the last reading | 1 fails |
| the run judged on every pass | 1 fails |
| the pump's own set-point not read when no hot water is planned | 1 fails |

## Generality and simplicity

- No constant, threshold or option is new against the base. `CHARGE_FALL_K` is the base's own value, applied to every install alike, and its comment gives the physical reason and what happens without it. The body says that values other than 1 K were not tried.
- The change removes the solve's own charge rule, `forget_closed`, `run_open` with its gap rule, and `tank_unread`. One function writes the flag and one judges a run. Nothing in the product or the tests still names what was removed.
- The matrix covers the mode select, the probe, the evidence, the set-point entity and the day. Zones, emitters, valves and the other axes are not read by the flag, and the generality matrix agrees.
- No new refusal on an actuator write: a closed run is judged again at each step, and a boost or a disinfection still serves it.

## Checked besides

- Green at the head: `features_actuation` 600, `features_inputs` 346, `features_plan` 486, `block_duty` 286, `structure`, and `env_drift.py --all`: 57 scenarios, no unclaimed drift and no stale fixture.
- `module_excess_loc` falls from 19791 to 19790. No budget is raised. `VERSION`, the manifest, the notes, the golden fixtures and the claim files are untouched by the group's own diff.
- The body names this head, and the body lint reports 0 errors in this box. The red history was not read here: UNCHECKED.

## Not run

- The architecture score: the body's dS +0.0006 is not re-derived.
- `features.py`, `entities.py`, `stress.py`, `arch_score_head.py` and the rest of the gate: left to CI. No pull request exists for this head, so there were no red checks to read.
- A closed loop of solve and pump, as the body also says.

## Reviewer's instruments

Mine, not the finder's. Both drive `r12_charge_flag.job` with other cells: the sweep takes a charge, then 4 to 24 steps of heating, 4 steps of hot water and 0 or 8 steps of heating, for two selects, two draws, two kinds of evidence and two probes; the dropout sets `sensor.probe` to `unavailable` at minute 20 for 1 or 20 minutes, at 40 for 3 or at 100 for 30, over every select, evidence and set-point row of four days.
