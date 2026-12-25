# Judge of the special cases round 12 added

VERDICT: DONE. Judged 2026-12-25 against the owner's bar of the same day and decision 0018.

Trees: v11.0.0 `8178ae9f` to v11.1.0 `638ef80f`; batches D1 `2a8916ad`, F `86975fcd`, D `4a44a6f3`; setup flow `3c0fa556`.
Reports read at the tips the brief names, except a2, which had moved to `a66cfac58b20` (test results only).
Since the audit, main went to v11.1.1 `381da76e` and D1 and F took it in (`32ae616b`, `f44a9095`). It rewrote `solve_gate.py` and part of `coordinator.py`; the rows were re-read there where that matters.

## In short

Most of what the round added is sound. **165 rows go, 620 fold into a rule that already exists, 127 wait for round 13, and 520 only keep a figure or a text true and stay.**
Nothing a user can see or set is lost in any group except where the group says so.

Re-measuring changed five verdicts that would have done harm or saved nothing:

| item | the part said | measured here | now |
|---|---|---|---|
| Zone learner's separability gate (a6 D1-388, 390, 395, 396) | remove: room error 0.755 to 0.013 K | that was scored only while both groups call. Scored with one group calling, the error is worse without the gate in 13 of 18 cells, and it learns ratios of 0.31 and 2.16 where the truth is 1 | KEEP |
| Learned top of the pump (a3 D-CONTRA) | replace by the second-largest sample | 41 to 44 % too low in a house that never runs hard; the shipped check books the configured maximum instead | KEEP |
| Stored receipt and day rows (a4 `store._incomplete`) | remove | a day row without its sum then stops the whole integration at setup | MERGE: a two-line filter at the readers |
| `zone_loss_*` in the store (a4) | remove: nobody writes them | batch D1 writes and reads them | KEEP |
| Descent memo `run_once` (a1 M04) | remove: 0.26 % | a1 had no branched solve. There, with neither memo, 54 to 80 descents run in place of 30 to 37, and it takes 1.3 to 2 times as long | KEEP this one, drop batch D's second memo (a7 W1) |

a1's largest claim, M08, does not hold as reported: see "Re-measured". The removal stands for another reason.

## Counts

Items per part, before and after. "After" splits their MERGE and UNPROVEN rows as shown.

| part | before: KEEP / MERGE / REMOVE / UNPROVEN | after: KEEP | KEEP-IF | LISTED | MERGE | MERGE, round 13 | REMOVE | COMBI | UNPROVEN |
|---|---|---|---|---|---|---|---|---|---|
| a1 | 225 / 109 / 31 / 18 | 208 | 0 | 34 | 109 | 0 | 23 | 0 | 9 |
| a2 | 149 / 153 / 39 / 103 | 151 | 58 | 20 | 47 | 105 | 36 | 3 | 24 |
| a3 | 290 / 42 / 17 / 15 | 297 | 0 | 0 | 37 | 0 | 17 | 0 | 13 |
| a4 | 214 / 37 / 27 / 26 | 215 | 5 | 0 | 44 | 0 | 19 | 0 | 21 |
| a5 | 995 / 384 / 23 / 21 | 574 | 0 | 461 | 344 | 0 | 23 | 0 | 21 |
| a6 | 186 / 58 / 19 / 37 | 185 | 0 | 5 | 34 | 22 | 17 | 0 | 37 |
| a7 | 300 / 5 / 20 / 167 | 300 | 143 | 0 | 5 | 0 | 30 | 0 | 14 |
| **all** | 2359 / 788 / 176 / 387 | 1930 | 206 | 520 | 620 | 127 | 165 | 3 | 139 |

Not judged: 44 rows of a4 and 470 of a6 that only moved or decide nothing.

- KEEP-IF: zone-group rows that stay on the condition under "Zone groups". COMBI: left to the rebuild of the combi store.
- `decisions.tsv` holds every REMOVE, MERGE and UNPROVEN row, every listed row, and every KEEP that rests on argument and costs more than ten lines or three branches. Smaller argued KEEPs and measured KEEPs are confirmed as a set and not listed row by row.

**What goes**, in lines the groups hold today, by the parts' own counts: P01 to P16 about 900 lines, 280 branches and 40 functions; the process view (P17) about 630 lines and 190 branches; round 13 about 600 lines. Not all of it disappears, since a merge leaves its general rule behind. Measured as patches so far: 41 and 7 lines (a1), 60 out and 10 in (a3), 48 (a7), 54 out and 10 in (a5), 38 (a2 G2), 15 (a2 G1).

**Only a figure or text (520 rows, 162 mechanisms, 155 of them in a5).** The bar does not name this ground. They are marked LISTED and nothing is ordered. The count is complete for a5, which recorded the ground per mechanism; for the other parts it is what their rows say, so a lower bound.

## Re-measured on this box

Both arms on one box with the null beside. The null (the same code again) gave the same plan in every pair. Plans do not depend on load, so plan arms ran four at a time; times were taken one job at a time, with at most one other job on the box.

| item | in | out | verdict |
|---|---|---|---|
| **M08** headroom through the derate; 24 rows, 6 price draws | hot water short 0.10 K h a day, worst gap 0.85 K | 0.08 K h, 0.85 K; objective +0.06 % on the mean of rows, -0.33 to +0.73 % per row | REMOVE |
| M01 every descent end is a candidate; 35 rows, 6 draws | | +0.04 % on the mean, median 0 | REMOVE |
| M03 descents with the ceiling lifted; 30 rows, 4 draws | | +0.02 %, best row under 1 % | REMOVE |
| M31 tie blend in the score; 14 rows, 4 draws, exact bill | | median -0.05 %, rows -1.5 to +3.6 % | MERGE, see P10 |
| M32 smooth descents; same rows | | up to +2.4 % on rows with a start price | the one that stays |
| D1-389, 393 neighbour's reading gate | room error 0.83 K | 0.75 K; equal elsewhere | REMOVE |
| F-049, F-053 the 1 K fall | 172 wrong flags of 476 | 177; energy equal in 130 of 130 cells | REMOVE |
| F-076 to 078 run judged once a step | 27.24 kWh hot water | 27.12; 4 of 130 cells move | REMOVE |
| py4-17 settle window | 0.40 K of draw nobody drew | 0.00 K; real draws the same in 32 of 32 cells | MERGE |
| S2 zone groups' own continuation; 4 rows, 3 draws | | the floors' rule: 0.1 to 1.1 % better, 11 to 22 % fewer rows | MERGE |
| S5 start anchor | | inside the null on all 11 rows | REMOVE |
| **KEEPs argued from code** | | | |
| M17 band per step on return from away, replanned hourly | return in 18 h: 121.5 and 172.8 | 148.5 and 177.6; no floor broken in either | KEEP |
| M48 parsing of stored plans | a damaged plan is dropped | the load stops on an error | KEEP |
| M46 pins in comfort and boost | "heating off" holds | ignored; a cold tank gets heating as well | KEEP |
| B-SWAP learned values belong to their sensor | a new sensor starts clean | the old sensor's loss, curve and COP stay | KEEP |
| `pump_arbiter._write` | an unavailable release stays open | counted as done; a late write overrides the restored value | KEEP |
| **KEEPs with a large effect, checked again** | | | |
| M07, M10 hot water beside heating at part load | 0.0 to 0.26 K h short | 1.4 to 13.6 K h on winter rows (M07), 3.2 to 7.1 with commanded legs (M10) | KEEP |
| M09 arms ranked at their own draw | | +20 % objective, +9 % energy in one house, nothing elsewhere | KEEP |
| S3 starts side by side (242 lines) | 13.7 and 12.7 s | 16.2 and 19.5 s, runs within 0.4 to 4 s; nothing on small rows | KEEP |

**M08.** The reported 798.80 to 97.48 is one or two steps about 0.6 K short of the window, counted at the shortfall price of about 1000 units a kelvin and step. The drop of the lowest tank temperature is real but lies outside the windows: under the window's floor both arms miss the same worst 0.85 K, and without the item slightly less in total. One row (two-zone, derate 0.3) goes from 0.05 to 0.11 K h. So the item is no fault and no gain; it goes because about 14 lines approximate what the walk already does exactly.

**Voids.** None by the control rule: every harness above moves under its own planted or known arm. a6's rows on the separability gate were valid for the case they drove and did not drive the case the gate is for. a1's M04 row had no case that branches.

**Taken from the parts, not re-measured:** the three sysid terms, the 992 drawings, the switch-back scenarios, the plant-model patches.

## One question, one owner

| question | answered today by | owner and form that remain |
|---|---|---|
| How does a zone move and give heat? | one-zone, two-zone and zone-group code, each with a step, a batch and a valve law | `zone_physics.py` with a list of zones; one and two zones are lists made by `legacy_zone_groups`. Round 13 |
| How short is the hot water? | three forms: over 0.05 K on a walk without heating beside it, over 0.05 K on the plan's own walk, and every gap without a dead band (`_store_short`, `_dhw_shortfall_k`). With a part-load derate the published path is under the window's floor while the solver books no shortfall in 62 of 216 solves here; without a derate never (138 solves) | `dhw_planner.hot_water_gaps` with `SHORTFALL_K`, given one path. The separate walk stays an argument of that call, since M09 needs it, and the published figure uses the same band. Goes to P09, the combi part to the rebuild |
| Does a charge run? | in batch F: `note_charge`, `_class_charge`, `_charge_kept`, `run_open`, `charge_open`, `charge_lasts`, `with_dhw_under_way` | `duty_switch.note_charge` writes the flag once per pass, all others read it. P03 |
| What is the grid fee now? | an unreadable fee is zero for the plan and missing for the shown price; two rules for an interval | `grid_fee.interval_fee`; an unreadable fee has one answer for plan and price. P07 |
| How hot may a store get? | buffer limit, pump outlet, everyday limit and flow, in nine functions | `ThermalParameters` holds two: what the store may reach and where the pump stops. Everything else calls them. Goes to the combi rebuild |
| Is a stored time ahead of the clock? | five places | `drift.stored_age_seconds`. P05, P06 |
| How long may a cycle be? | four constants | one rule, 1.25 times the interval with a floor. P06 |
| Is the step the arbiter's own? | `recut_late` and `in_step` | `in_step` alone. P04 |

## Zone groups

Judged as if the setup flow had landed. a2 calls the engine MERGE and UNPROVEN, a6 MERGE, a7 UNPROVEN; they agree on the facts and differ only on whether it has a user.

- **The groups' record, parser and engine stay (KEEP-IF, 206 rows).** They serve every install the flow can then complete.
- **The condition is a test that does not exist yet:** groups saved by the flow, read by the coordinator, one plan published and one cycle written. The trees have the flow alone, and the coordinator with a typed-in list alone. Without it the engine reaches users unproven end to end.
- **One engine for every house belongs in round 13.** Measured here: plans within -0.09 to +0.72 % of today's, comfort equal, CPU 1.19 to 1.97 times (a2: 1.05 to 2.12). It moves every golden plan and needs D1, D and the flow merged first. The CPU has to come down first: the bar allows no solve-time loss of one percent without a gain.
- **Safe now:** remove `actuation_slot` before the flow lands (P02); one store law for one plan and the batch (P11); the floors' continuation for groups too (P08).
- **Hold the line meanwhile:** no new rule goes into only one of the engines.

## Combi store: for the reviewer of the rebuild

No removal is ordered here. The rebuild must have deleted, or must justify with a number:

- C7b: `dhw_combi_tank_enabled` asked beside `combi_tank_active`, three sites.
- C1 and C2 as two walks after the solve: one pass that corrects the plan.
- C6: the number of exchange rounds. Four are 10 to 14 % cheaper on two rows and 4 and 75 % dearer on two others. The count needs a rule or a measurement.
- The outlet asked three times (a2: taper, `outlet_bounded_kw`, rating) and the combi floor asked at three call sites.
- `_store_short` without the dead band the other forms have.
- C4b: the repair's work limit is never reached. P08 removes it if the rebuild has not.
- That a plan never asks more than the pump gives. Two parts saw 10.7 kW on a 6 kW pump at main.

What it must still show, because it was measured: heat a full store refuses comes off the plan (C2, 19 to 42 %), missed hot water is priced in the space solve (C5), the charge stops at the user's limit (C7, 51 to 55 against 58 to 70 °C, seen again here) and a disinfection cycle completes (C9).

## Removal groups, in order

Rows by part and id are in `decisions.tsv`, column `group`. "Holds" is lines and branches today, by the parts' counts. Tests that pin a removed rule are changed with it and named in the pull request.

| # | group and files | what | patch | user loses | holds | wait for | seat |
|---|---|---|---|---|---|---|---|
| P01 | Phantom hot-water draw: `dhw_learning.py` | plain 30-minute settle, no falling test (a5 py4-17). A fault: up to 0.55 to 1.01 K in single cells | none, two edits | nothing | 9 / 2 | main now | sonnet |
| P02 | Zone records and learner: `zone_groups.py`, `zone_learning.py` | `actuation_slot` (a2 G2); neighbour gate, `_in_order`, `_PAIR_R` and its list, a doubled filter (a6 G4) | a2 `removal-G2.patch`; the rest one-line cuts. **Leave the separability gate** | nothing; it must land before the setup flow, or a stored list may hold the key | 52 / 13 | D1, and before the flow | sonnet |
| P03 | Hot-water run: `duty_switch.py`, `dhw_start.py`, `cycle_draw.py`, one row in `pump_arbiter.py` | F-049, 053, 076 to 078, 041 go; one flag for "a charge runs", one start rule | missing: the single flag. a6 `arms/fall`, `latch`, `meanq` | nothing seen; 0.03 kWh where a charge crosses a step | 27 / 13 | F | opus |
| P04 | Arbiter: `pump_arbiter.py`, one call in `coordinator.py` | `_send_again`, `recut_late`, two idle arms, two None tests; served duty leased once on every path | a4 `logs/e1`; missing: the lease | a set-point the pump reset while off is written up to a minute later | 40 / 20 | F, then P03 | opus |
| P05 | Stored data and worker pipe: `store.py`, `worker_pipe.py`, `price_tiles.py` | reply size cap, two arms without descriptor; `_incomplete` becomes a filter where rows are read; draw rows ahead of the clock dropped by their owner. **Leave `zone_loss_*`** | a4 `logs/e1`; the filter in `logs/stored_data` | nothing | 45 / 12 | D1; `price_tiles.py` also in D | sonnet |
| P06 | Experiment gate and cycle length: `sysid.py`, `accuracy.py`, `fabric_learning.py`, `coordinator.py` (two functions) | three terms and the skip arm (a3 R1); seed from the plant; one longest-cycle rule; predict over the interval in force | a3 `exact/takeout.diff` for the terms | nothing; a 60-minute install gets its pairs back | 50 / 15 | D1 | opus |
| P07 | Grid fee and ledger: `grid_fee.py`, `ledger.py`, `scenario_savings.py`, `price_model.py`, `coordinator.py` (fee) | a walk over minutes in place of `coverage` and helpers, **first and last minute weighed by overlap**; one answer for an unreadable fee; rounding arms, **keeping the test for no value** | a1 `removal-small-guards.patch` in part; missing: the walk | nothing; the shown price and the plan agree when a fee cannot be read | 90 / 35 | main now | opus |
| P08 | Batch D solver: `optimizer.py`, `dhw_charges.py`, `zone_solver.py`, `fd_gradient.py` | `known_build`, `walk_to_shortfall`, work limit, `_start_anchor`, second memo (W1), forms for old digits, one continuation | a7 `apply_cuts.py` for about a third | nothing | 140 / 20 | D2, best inside it | sonnet |
| P09 | Solver leftovers: `optimizer.py`, `dhw_planner.py`, `duty_legs.py`, `dhw_charges.py` | M01, M03, M05b, M08, M11, M15, M22, the COP column cache and `sleep(0)`; one shortfall reading. **Leave `run_once`** | the arms in a1 `bench5.py` spell each edit | nothing | 95 / 17 | P08 | sonnet; opus for the shortfall |
| P10 | Peak tariff: `tariff.py` | exact in the score, smooth in the descents; M30 | a1 arm `exact_score` | nothing certain, see the check | 25 / 4 | D2 | opus |
| P11 | Plant model: `thermal_model.py`, `valve_store.py`, `heat_energy.py`, `zone_physics.py`, `away.py` and small rows beside them | idle tests and defaults, one store law, `tank_law`, the buffer question as a property (a1 M14) | a2 `removal-G1.patch`, `removal-G3.patch`, plus `fully_metered` and the scalar `wood_share` | nothing | 55 / 38 | D2 | sonnet |
| P12 | Power switch: `off_restore.py` | one rule for when a hold is over, one stop hook, one closing test, names carried by the registration | missing | nothing; scenarios 8 and 9 of a6 come right | 36 / 9 | F | opus |
| P13 | Arms only tests reach: `coordinator.py`, `inputs.py`, `freq_control.py`, `entry_tasks.py`, `solve_gate.py` | seven arms, two "no task" arms, one overflow test, `SOLVING_MODES` for the literal pairs | a4 `logs/e1`; test doubles first | nothing | 45 / 25 | F, P04, P06 | sonnet |
| P14 | Setup and services: `config_flow.py`, `entry_config.py`, `settings_index.py`, `services.py`, `scenario_offer.py`, `entity.py` | copies held once; the debug button's default; `inputs` kept entity helper | a5 `patches/P2`, `P5` and `removals.patch` in part | the debug button can be used after a collection starts later | 170 / 38 | the setup flow | opus |
| P15 | Plan record: `plan_breach.py`, `issued_forecasts.py`, `debugger.py`, `manual_plan.py` | encode once and validate with the reader; one tolerance; duty written once. A new check for the quiet-window floor (a5 py4-62, a3 Q-FLOOR) | missing | nothing | 75 / 40 | main now | sonnet |
| P16 | Card lists: `heatpump-optimizer-card.js` outside the process view, two rows of `fuse_advisor.py` | rows and texts held once; a stored day end of 0 read as 24 once | missing | nothing | 80 / 28 | F | sonnet |
| P17 | Process view, **last and alone**: the card's drawing, `process_plant.py` | dead parts, then the 133 routing parts, then one split rule and one shape rule, the backend's plan for both inlet answers, a pipe table for the 18 drawn rows | a5 `removals.patch`, `routing_table_reduced.patch` | a frame round one pump and a figure that always reads 0.00 | 630 / 190 | P16, and the owner's word on pictures before and after | opus |

### The check that proves each

- P01: `dhw_settle.py` books 0.00 K, and the real draws in `logs/learners` stay equal.
- P02: a6 `eff_zone.py`, `eff_zone2.py`, and `logs/zone_gate/heldout.py`: no cell worse. A stored list with the key is refused by name.
- P03: a6 `eff_charge.py` and `m4_drop.py`: at most 68 wrong flags of 476, **and** at most 10 without the `later_both` cells. Each of the two writers passes only one of these.
- P04: the arbiter's probes of a4, plus an Off after a frost hold.
- P05: the four damaged files in `logs/stored_data`: setup completes and the receipt stays.
- P06: a3 `sysid/harness.py`: no more than 27 of 512 fits over 10 % wrong, and 11 pairs on a 60-minute install turned into right ones.
- P07: 2000 random intervals with second-level ends, both clock changes, difference under 1e-9.
- P08, P09, P11: plans equal on a1's and a2's rows where the row says equal; else the figures above within the null. P09 also a branched solve: at most 37 descents.
- P10: `capacity_tariff` and the rows with a peak of today, ten price draws, on the exact bill: mean under +0.5 %. If not, the tie blend stays and M32 is asked again.
- P12: a6 `eff_switch.py`: 13 of 13 right.
- P13, P14, P15, P16: the behaviour scripts green with only the named pins changed.
- P17: the card's own drawing checks on 992 plants, then the pictures.

### Side by side

- **Now, on main:** P01, P07, P15. No file in common.
- **After D1:** P02 and P05, and P06 once P07 has merged (both touch `coordinator.py`).
- **After F:** P03 then P04; P12 and P16 beside them.
- **After D2:** P08 then P09; P10 and P11 beside them.
- **Then:** P13 after P04 and P06, P14 after the flow, P17 at the end.

F and D also touch lines near P07 (`ledger.py`) and P15 (`debugger.py`, `manual_plan.py`), by one to four lines each: a join, not a conflict of rules.

### What can wait for round 13 at no loss

P11, P13, P14 and P16. They change no plan, no write and no figure, and four batches are still moving the same files. P09 without the shortfall row can wait too: every item in it is worth under 0.1 %. **P01 to P06 should not wait:** they mend a fault, precede a stored format, or sit in code that has not shipped.
Round 13 in any case: one engine (a2 G5, a6 G5), on the CPU condition above.

## Overturned merges, small

Each would have changed behaviour: a5 py2-11, py3-24 (two entries may share an entity), py3-23, py3-31, py3-37, py4-46, py4-57, py4-62, py4-65. Reasons in `decisions.tsv`.

## Limits

- Workers of this seat ran part of the arms and read the code for part of the rows; the runs, tables and verdicts were checked here, not each line of code.
- Everything is simulation on plants that share the model's physics. The zone learner has no recorded house; none was needed to keep the gate.
- MERGE rows marked `read` were judged by reading: the merged form is written for none of them. The fixer proves it.
- M17 was run on one price and weather day. S3's times come from three runs, the engine's CPU from three.
- "Holds" is a count from the tables, partly by mechanism, and approximate. No architecture score was taken; two parts reported that it runs out of memory.
- No full test suite was run on any joint removal.

## Carry

Carry: P01 to P17 as named above, one roster group each.
Carry: R13 one engine for every house.
Carry: COMBI list, to the review of the combi store rebuild.
Carry: FLOW condition (a plan from groups the flow stored), to the setup flow's review.
Carry: dismissed: a6 separability removal, harmful when the calling pattern changes.
Carry: dismissed: a3 second-largest sample, too low in low-draw houses.
Carry: dismissed: a4 zone_loss removal, batch D1 uses it.
Carry: dismissed: a1 M04 removal, needed by branched solves.

## Files

`decisions.tsv` one line per judged row. `tools/` this seat's scripts. `logs/`: `m08_headroom`, `derate_arms`, `winner_only`, `lifted_ceiling`, `exact_score`, `engine_cpu`, `lanes`, and the folders `away_pins`, `stored_data`, `learners`, `zone_gate`, `batch_d`. Box paths in them are replaced by `<box>`, `<trees>` and `<parts>`.
