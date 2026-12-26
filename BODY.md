The arbiter writes a set-point the pump reset while it was off on the next pass after the pump has settled, and a cycle that writes past a step boundary leaves that step to the one-minute tick. The hot-water lease is judged once per pass, on the duty the pass serves, and the ledger reads that judgement. Arms that only tests reached are gone (groups R12-SIMPLIFY-P04 and R12-SIMPLIFY-P13, from R12-OWNER-SPECIAL-CASE-AUDIT, the owner's order of 25 December).

Built on `handoff/r12-simplify-p03`, whose repair `fe7e676c9783` is merged in; the named base `b96f5e294d8b` is below it. It cannot merge before that branch. Closes no issue.

**Out of the arbiter** (rows of the judge's `decisions.tsv` at `b752a0e03207`, group P04):

- r143 to r145, the resend at a switch-on (`_send_again`). `hold` finds the same difference once the pump has settled.
- r161, r162, D1-228, D1-229, the late re-cut (`recut_late`), with the second round of writers it fed. `in_step` alone says whether the step is the arbiter's own. The writers already refuse a value of an ended step, so the old value is not sent either: the tick cuts and writes.
- r127, r139, two arms no caller reaches: no coordinator in `_blocks`, no reading in the night register.
- D1-222, D1-223, the two None tests in `_band_kw`.
- r155, r157, the lease: `_leased` is called once in `_arbitrate`, frost hold included, and `_lapsed` is part of it.

**Arms only tests reached** (group P13):

- r25, r26, r39, r47, r75, r111, r121, r196: a missing reader, snapshot, midnight or fourth price series, and a lone settled part.
- r220, r234: a task that is None. The test doubles now answer an ended task.
- r63: twelve literal pairs read `SOLVING_MODES`.
- r84: `thermal_model.store_short_of_tap` answers "too cold for the tap" in three places.
- r11: `_store_admitted` is the learner's own freeze call.
- r323 to r325: the coordinator names a price failure on the gate as it raises it; `_fetch_failure` is gone.
- r327, r333, r343 to r345: an overflow in a unit conversion is judged once per read, by `finite_float` or one test past the conversion.
- r337, r338: one class in place of two for a state lookup. r346: `_begin` records its own refusals.
- D1-128, D1-129, D1-135, D1-254, D1-265, D1-268, D1-317, D1-319: the problem list reads `details`; one table of quiet keys, one of the secondary reads; one whole-day test; one reading of the frequency sensor; the schedule sensor asks the rows it shows; one mold cap for the live plan and a what-if.

**Rows not taken, and why:**

- r18, r19 (`_apply_split` through `_refuses_non_finite`): that wrapper takes one number, and a split has several fields. Going through it adds an inner function to save one `if`.
- r326 (`step_bounds` and `on_entity_grid`): both already round through `_on_step`. Built and taken back: with a minimum and no maximum, 10 on an entity that starts at 22 was sent as 10 in place of 25 (`tests/features.py`, "the range ends land on the step the entity accepts").
- r339, r340 (the log latch of `StateLookupHass`): keying it on `hass` adds a parameter at three call sites. It removes nothing.
- D1-129 asked for an unlimited age for the quiet keys. That would let a solar meter dead for a day into the plan. Only the two lists became one.
- D1-136 (one property for the frequency entity): it would have one caller.

**Seen by a user.** After a switch-on the pump keeps its own number for 45 to 60 s before the plan's returns. A cycle that crosses a quarter hour sends the new step's displace, frequency and valve up to 60 s later. In the duty ledger a Heating + DHW step whose hot-water leg outlived its lease reads `baseline`, as a hot-water step did already.

No constant, threshold, option or gate is added.

## Head

6b75d3c366d0ee9e184fd24ca472318bad797254, measured against `fe7e676c978386b7284d0729b72779488c4e51a4` (P03 as repaired). The branch was written on `85caacabb058`; the figures below, the install rows, the probes, the score, `entities` and the behaviour scripts were taken again after the merge. What was not repeated is named under Scripts run.

## Mutation proof

PROOF custom_components/heatpump_optimizer/coordinator.py:6657 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

The new tests on the old production code: 10 of 600 checks of `tests/features_actuation.py` fail, each naming a rule of this change.

Two by hand, each red in one check of the same script: the lease skipped during a frost hold ("a frost hold ends the hot-water-only stretch"), and a dropped run booked as the baseline ("a dropped hot-water step stays the booked one").

`mutation_table.py --pin-killed` drove the 67 new sites (64 once `on_entity_grid` was taken back): 64 pinned, 0 left. Three of them needed a check of their own: "a unit no reader converts is named in the debug log" and "an optimizer that is off has no planned duty". The kill records of the replaced lines went with them.

## Null control

- `r12_charge_flag.py` run at both ends: 0 of 1008 install rows move.
- The audit's 17 probe files at both ends: the three the removal is about move, the other lines are equal, the planted `p1` included.
- `tests/generality_matrix.py` prints the same 73 rows at both ends.
- Under Observe no lease runs and the ledger keeps the plan's duty (`features_actuation`, "under Observe no lease runs").

## Figures

The audit's probes (`audit/r12-special-cases-a4` at `f2d6261c5289`, `logs/e1/probe_*.py`), run in both trees. Two lines were added to their shared setup: the band on the params the arbiter reads, and a stand-in for the removed `_lapsed`.

| probe | before | now |
|---|---|---|
| a2, set-point after a switch-on, a pass each second | rewritten at 0 s | at 45 s, one miss counted |
| a2, minute ticks | at 0 s | at 60 s |
| a7, cycle cut at 14:40 and writing at 15:10 | sends the new step | sends nothing of the tail |
| a7b, the tick 60 s later | nothing left to send | sends the new step (displace -3, offset -3, valve 19); the old step's value is never sent |
| a11, hot water after a frost hold | a new lease | a new lease |

An Off after a frost hold, with the hold over or still on: mode, tank and water set-points read the same at both ends, and the person's 41 °C is back. The next hot water starts its own 90 minutes (`features_actuation`, "a frost hold ends the hot-water-only stretch").

### Combination matrix

`PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_charge_flag.py --against <its output at the base>`, an independent plant over mode select, tank probe, evidence, set-point entity and day, 4 x 6 x 3 x 2 x 7: 1008 rows, 0 moved, 0 worse. Cost is electricity less the heat left in the stores, at what it costs to make.

| axis | what this change reaches | where it is tested |
|---|---|---|
| power switch, water set-point | the resend | `features_actuation` "#4411", six kinds of wake, restart included |
| power switch, indoor set-point; no switch; unreadable switch | unchanged | `features_actuation` "#4411 domain" |
| displace topics, curve offset, frequency, valve, circulation pump | the late re-cut | `features_actuation` "D16-s2-01 over the setups", ten setups |
| one zone, two zones, no hot water, no heat meter | as above | same check |
| hot-water step, both step, frost hold, block, sweep, boost | the lease | `features_actuation`, lease and frost checks |
| comfort, boost, Observe, Off, stale plan, experiment | no lease and no re-cut, as before | `features_actuation` "null: during an experiment", `manual_plan` "fixed_mode_manual_pins" |
| combi store | the tap question, same rule | `guard_pins`, `manual_plan` |
| emitters, wood, cooling, battery, tariff, zone groups | nothing here reads them | `tests/generality_matrix.py`, 73 rows, 236 of 236 levels, 27477 of 27477 pairs |

### Size

Branches are `if`, loops, handlers and each `and`/`or`.

| file | lines out | lines in | branches before | branches now |
|---|---|---|---|---|
| `coordinator.py` | 49 | 26 | 1254 | 1242 |
| `early_cutoff.py` | 2 | 2 | 52 | 52 |
| `entry_tasks.py` | 5 | 3 | 28 | 26 |
| `freq_control.py` | 9 | 4 | 68 | 66 |
| `inputs.py` | 102 | 55 | 232 | 226 |
| `pump_arbiter.py` | 93 | 46 | 481 | 463 |
| `pump_slots.py` | 3 | 1 | 23 | 22 |
| `quiet_windows.py` | 3 | 8 | 119 | 119 |
| `running_signal.py` | 2 | 9 | 24 | 24 |
| `sensor.py` | 1 | 1 | 222 | 221 |
| `solve_gate.py` | 15 | 6 | 37 | 34 |
| `supply_hold.py` | 2 | 2 | 62 | 62 |
| `thermal_model.py` | 0 | 5 | 435 | 437 |
| `whatif.py` | 11 | 12 | 30 | 29 |
| all | 297 | 180 | 3067 | 3023 |

Architecture score: dS +0.0012, admissible, `IMPROVES` (`coord_footprint` 2498 to 2496, nothing rises). Taken with `score.py --delta` on vectors measured one job at a time. `hub_solve_writes` is missing from both: it outgrows a 16 GB box.

`tests/structure.py` records four better rows: `class_excess_loc`, `max_class_loc`, `module_excess_loc` and `seam_cut_total`. No budget is raised.

### Named pins that changed

- `features_actuation`: "#4411: with 40 armed", "a switch on for 45 s is settled", "D16-k2-7", four "D16-s2-01" checks, "run_writers", "a step's writers run once", "a step's power is read on the band", "a frost hold is served as space past a space block".
- `features`: "D16-s2-01 (note 10b)", "D17-s3-01: a refresh failed on prices". "a simulated target override caps its own what-if floor" moved to `features_plan`.
- `features_surface`: "D6-s8-01", two checks in one. `features_plan`: "every price failure class reads as no prices to Optimize now".

### Scripts run

`closure.py select` reads `MODE: FULL`, since the branch below this one changes `tests/closure.py`. Green here: every `features*.py`, `block_duty`, `manual_plan`, `guard_pins`, `finite_boundary`, `golden`, `env_drift`, `optimality`, `validate`, `edge`, `plan_view`, `card.mjs`, `card_drift.mjs`, `setup_qa_render.mjs`, `md_tables.mjs`, `config_flow_steps`, `cycle_lane`, `debug_collect`, `deployment_shape`, `boost_duration`, `boost_drift_replay`, `assistant`, `backtest`, `doc_claims`, `harness_headers`, `ha_contract`, `worker_deadlines`, `open_meteo`, `solar_alignment`, `wood_advisor`, `frontend`, `layout`, `structure`, `comment_ratchet`, `class_ratchet`, `entities` and `generality_matrix`.

Not repeated after P03's repair was merged in: `optimality`, `plan_view`, the four `.mjs` scripts, `config_flow_steps`, `debug_collect`, `deployment_shape`, `boost_*`, `assistant`, `backtest`, `ha_contract`, `worker_deadlines`, `open_meteo`, `solar_alignment`, `wood_advisor`, `frontend`, `layout` and `replay`.

`entities.py` ran with one call answered from `tests/ci_budgets.json`: the ratchet's architecture score, which outgrows this box. Not run: `arch_score.py`, `arch_score_head.py` for the same reason, and `stress.py`: no solver file or plan input is in this diff, and `thermal_model.py` gains one question about the tank, no law. `golden` against P03's head moves no fixture; against `main` it stops at the claim list, which this branch leaves as it is and `main` changed at the v11.3.0 stamp.

## Red checks

`tests/dst_checks.py`: 8 of 162 fail here, and the same 8 of 162 fail at the base in the same box.

`tests/typing_ruler.py --mypy`: 7 errors at both ends with the numpy this box could install (2.6.0rc1); none is in a changed line.

`tests/replay.py`: 2 of 233 checks, the CPU budgets of `synthetic-dhw-only.json`, on a busy box. Alone on the box the base reads 2.94 and 0.326 against the budgets 2.708 and 0.184, and this head 2.90 and 0.300: over at both ends, and no higher here.

`tools/audit/check_scopes.py`: D5 seat s2 holds 4566 units against a cap of 4500. P03's own head holds 4564. The re-cut on `handoff/r12-fix-4843-scope` moves `tools/release/**` out of s2, which this tree has already done, so it does not help here, and the brief allows no other scope edit. It needs a re-cut in the batch below.

The branch's red history was not read in this box; the pull request's own check reads it.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
