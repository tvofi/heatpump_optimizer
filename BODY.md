The arbiter writes a set-point the pump reset while it was off on the next pass after the pump has settled, and never adopts a wake number as a person's edit: `_adopt` clears `held.space_before` whenever the pump has not settled or its supply switch turned on strictly after the recorded space write. A cycle that writes past a step boundary leaves that step to the one-minute tick. The hot-water lease is judged once per pass, on the duty the pass serves, and the ledger reads that judgement. Arms that only tests reached are gone (groups R12-SIMPLIFY-P04 and R12-SIMPLIFY-P13, from R12-OWNER-SPECIAL-CASE-AUDIT, the owner's order of 25 December).

Built on `handoff/r12-simplify-p03`, whose repair `fe7e676c9783` is merged in; the named base `b96f5e294d8b` is below it. It cannot merge before that branch. Closes no issue.

**Out of the arbiter** (rows of the judge's `decisions.tsv` at `b752a0e03207`, group P04):

- r143 to r145, the resend at a switch-on (`_send_again`). `hold` finds the same difference once the pump has settled. After review finding B1 (a power cut across an `unavailable`, `unknown`, or unseen switch gap left `held.space_before` populated so `_adopt` treated the pump's wake number as a person's edit), `_adopt` now clears `held.space_before` and returns early whenever `not _settled(inp, now)` or the configured switch turned on strictly after the recorded space write (`switch_age(supply_switch(inp), now)`, so an unknowable future stamp still admits edits).
- r161, r162, D1-228, D1-229, the late re-cut (`recut_late`), with the second round of writers it fed. `in_step` alone says whether the step is the arbiter's own. The ECL110 publish, frequency, and valve writers refuse a value of an ended step (`_in_step` / `_arm_step`). The disinfection follower (`_legionella.follower.async_follow`) and the space circulation pump (`_async_drive_pumps`) have no step check: when the action is cut at 14:50 and the write half starts at 15:00:01, both run on step 0's action (displace 2.0) until the 15:01 tick corrects them (at most about a minute).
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

**Seen by a user.** After a switch-on the pump keeps its own number for 45 to 60 s before the plan's returns; the wake number never replaces the user's armed baseline across an `off`, `unavailable`, `unknown`, or unseen gap (including when the first pass runs after settling). A cycle that crosses a quarter hour sends the new step's displace, frequency and valve up to 60 s later, and runs the disinfection follower and circulation pump on the prior step's action for up to 60 s until the next tick. In the duty ledger a Heating + DHW step whose hot-water leg outlived its lease reads `baseline`, as a hot-water step did already.

No constant, threshold, option or gate is added.

## Head

90ed9826294678bea798a2ae6ac5cd5795a2cb22, measured against `fe7e676c978386b7284d0729b72779488c4e51a4` (P03 as repaired); the B1 repair commits (`0ff0ffc7ea`, `90ed982629`) sit on `6b75d3c366d0ee9e184fd24ca472318bad797254`. The branch was written on `85caacabb058`; the figures below for the B1 repair, `structure.py`, `comment_ratchet.py`, `mutation_table.py --pin-killed`, `ci_predict.py`, `features_actuation.py`, `features_surface.py`, `features_inputs.py`, `guard_pins.py`, `manual_plan.py`, and `finite_boundary.py` were taken on the B1 repair head; entries not repeated since `6b75d3c366` are named under Scripts run.

## Mutation proof

PROOF custom_components/heatpump_optimizer/coordinator.py:6657 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit (unchanged file since `6b75d3c366`).

On `6b75d3c366`, the 3 new B1 checks in `tests/features_actuation.py` fail (`3 of 606`): 9 of 15 wake rows (`unavailable`, `unknown`, `unseen` for water own=45, water own=30, indoor own=28), 4 of 4 readable-gap rows, 2 of 2 late-first-pass rows (60 s after switch-on), and `space_before` retained at `40.0` on an unstamped `unavailable` switch. On `0ff0ffc7ea` / `90ed982629`, all 606 pass and the reviewer's `wake_probe.py` reports 15 of 15 `ok` (0 LOST).

`PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base 6b75d3c366 --scripts tests/features_actuation.py --jobs 3`: `PIN KILLED: 3 pinned, 0 left unpinned`; null control `pump_arbiter.py:236 NULL_COMMENT` survived; stale pin `_adopt.GUARD_OFF.7cbbc0e0` deleted:

- `custom_components/heatpump_optimizer/pump_arbiter.py:1597 CMP_BOUND` (`>` -> `>=`): `tests/features_actuation.py` `rc=0 failed=0` -> `rc=1 failed=3`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1597 GUARD_OFF` (`if False:`): `tests/features_actuation.py` `rc=0 failed=0` -> `rc=1 failed=4`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1600 GUARD_OFF` (`if False:`): `tests/features_actuation.py` `rc=0 failed=0` -> `rc=1 failed=1`

Prior round on `6b75d3c366`: 10 of 600 checks of `tests/features_actuation.py` failed on the old production code (603 checks total at `6b75d3c366`, 606 at `90ed982629`); two hand mutants failed ("a frost hold ends the hot-water-only stretch", "a dropped hot-water step stays the booked one"); `mutation_table.py --pin-killed` drove 64 of 64 added sites (`0` left unpinned). `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --only mutation` exits 0 on `90ed982629`.

## Null control

- B1: `wake_probe.py` rows with `gap=none` (no cut) and `gap=off` (seen switch-off) keep the user's baseline on both `6b75d3c366` and `90ed982629`; a steady-state edit (`47.0` with `gap=none`), a future-stamped switch (unknowable age), and a write at the exact switch-on instant still adopt `47.0`.
- `r12_charge_flag.py` run at both ends (not re-run since `6b75d3c366`): 0 of 1008 install rows move. That harness does not model a pump that resets its set-point, so it speaks for the lease and the hot-water duty, not for the resend timing (note N2).
- The audit's 17 probe files at both ends (not re-run since `6b75d3c366`): the three the removal is about move, the other lines are equal, the planted `p1` included.
- `tests/generality_matrix.py` prints the same 73 rows at both ends (not re-run since `6b75d3c366`).
- Under Observe no lease runs and the ledger keeps the plan's duty (`features_actuation`, "under Observe no lease runs").

## Figures

The audit's probes (`audit/r12-special-cases-a4` at `f2d6261c5289`, `logs/e1/probe_*.py`), run at `6b75d3c366` and base (not re-run since `6b75d3c366`). Two lines were added to their shared setup: the band on the params the arbiter reads, and a stand-in for the removed `_lapsed`.

| probe | before | now |
|---|---|---|
| a2, set-point after a switch-on, a pass each second | rewritten at 0 s | at 45 s, one miss counted |
| a2, minute ticks | at 0 s | at 60 s |
| a7, cycle cut at 14:40 and writing at 15:10 | sends the new step | sends nothing of the tail |
| a7b, the tick 60 s later | nothing left to send | sends the new step (displace -3, offset -3, valve 19); the old step's value is never sent |
| a11, hot water after a frost hold | a new lease | a new lease |

B1 reviewer probe (`wake_probe.py`, `PYTHONPATH=tests/hastub:tests`): `6b75d3c366` reports 9 of 15 `LOST` (`unavailable`, `unknown`, `unseen` for water own=45/user=40, water own=30/user=40, indoor own=28/user=21); `90ed982629` reports 15 of 15 `ok` (`kept == user`, `writes=[(60, plan)]` on every cut row, `writes=[]` on `gap=none`).

N1 reviewer probe (`n1_probe.py`, 14:50 cut, write half at 15:00:01): `null inside` runs disinfection and circulation on step 0 (displace 2.0) at 14.9 min and step 1 (9.0) at 16.0 min; `crossed` runs both on step 0 (2.0) at 15.0 min and step 1 (9.0) at 16.0 min.

An Off after a frost hold, with the hold over or still on: mode, tank and water set-points read the same at both ends, and the person's 41 °C is back. The next hot water starts its own 90 minutes (`features_actuation`, "a frost hold ends the hot-water-only stretch").

### Combination matrix

`PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_charge_flag.py --against <its output at the base>`, an independent plant over mode select, tank probe, evidence, set-point entity and day, 4 x 6 x 3 x 2 x 7: 1008 rows, 0 moved, 0 worse (speaks for the lease and hot-water duty; does not model a pump that resets its set-point). Cost is electricity less the heat left in the stores, at what it costs to make.

| axis | what this change reaches | where it is tested |
|---|---|---|
| power switch, water set-point (above and below) or indoor set-point; off, unavailable, unknown or unseen cut (plus readable gap and 60 s first pass) | resend after settle; wake number never replaces the user's armed baseline | `features_actuation` "#4411", "B1" |
| no switch; unreadable switch with no stamp; future stamp; write at exact switch-on instant | unchanged / age boundary | `features_actuation` "#4411 domain", "B1 edges" |
| displace topics, curve offset, frequency, valve | the late re-cut; these three writers carry step checks | `features_actuation` "D16-s2-01 over the setups", ten setups |
| disinfection follower, space circulation pump | no step check: run on the prior step's action for up to 60 s across a quarter boundary; `_WH_TAIL` reads neither output | N1 probe |
| one zone, two zones, no hot water, no heat meter | as above | `features_actuation` "D16-s2-01 over the setups" |
| hot-water step, both step, frost hold, block, sweep, boost | the lease | `features_actuation`, lease and frost checks |
| comfort, boost, Observe, Off, stale plan, experiment | no lease and no re-cut, as before | `features_actuation` "null: during an experiment", `manual_plan` "fixed_mode_manual_pins" |
| combi store | the tap question, same rule | `guard_pins`, `manual_plan` |
| emitters, wood, cooling, battery, tariff, zone groups | nothing here reads them | `tests/generality_matrix.py`, 73 rows, 236 of 236 levels, 27477 of 27477 pairs |

### Size

Branches are `if`, loops, handlers and each `and`/`or`. From `fe7e676c9783` to `90ed982629`, the B1 repair adds 0 net lines in `pump_arbiter.py` (101 out, 54 in vs 93 out, 46 in at `6b75d3c366`) and +3 AST branches (`If/For/AsyncFor/While/ExceptHandler/BoolOp`: `374 -> 361 -> 364`).

| file | lines out | lines in | branches before | branches now |
|---|---|---|---|---|
| `coordinator.py` | 49 | 26 | 1254 | 1242 |
| `early_cutoff.py` | 2 | 2 | 52 | 52 |
| `entry_tasks.py` | 5 | 3 | 28 | 26 |
| `freq_control.py` | 9 | 4 | 68 | 66 |
| `inputs.py` | 102 | 55 | 232 | 226 |
| `pump_arbiter.py` | 101 | 54 | 481 | 466 |
| `pump_slots.py` | 3 | 1 | 23 | 22 |
| `quiet_windows.py` | 3 | 8 | 119 | 119 |
| `running_signal.py` | 2 | 9 | 24 | 24 |
| `sensor.py` | 1 | 1 | 222 | 221 |
| `solve_gate.py` | 15 | 6 | 37 | 34 |
| `supply_hold.py` | 2 | 2 | 62 | 62 |
| `thermal_model.py` | 0 | 5 | 435 | 437 |
| `whatif.py` | 11 | 12 | 30 | 29 |
| all | 305 | 188 | 3067 | 3026 |

Architecture score at `6b75d3c366`: dS +0.0012, admissible, `IMPROVES` (`coord_footprint` 2498 to 2496, nothing rises). Not re-run on `90ed982629` (`pump_arbiter.py` net lines unchanged, 0 new symbols).

`python3 tests/structure.py` at `90ed982629`: `STRUCTURE RATCHET PASSED` (`module_excess_loc 19725 <= 19725`, `class_excess_loc 15415 <= 15415`, `max_class_loc 6626 <= 6626`, `seam_cut_total 400 <= 400`). No budget is raised.

`python3 tests/comment_ratchet.py` at `90ed982629`: `comment_ratchet: OK` (`base=b747001e5b77 files=261 long_units_base=2218 long_units_head=2218`).

### Named pins that changed

- `features_actuation`: "#4411: with 40 armed", "a switch on for 45 s is settled", "D16-k2-7", four "D16-s2-01" checks, "run_writers", "a step's writers run once", "a step's power is read on the band", "a frost hold is served as space past a space block"; added three B1 checks ("B1: with a set-point armed...", "B1: even when no pass runs until the pump has settled...", "B1 edges: ...").
- `features`: "D16-s2-01 (note 10b)", "D17-s3-01: a refresh failed on prices". "a simulated target override caps its own what-if floor" moved to `features_plan`.
- `features_surface`: "D6-s8-01", two checks in one. `features_plan`: "every price failure class reads as no prices to Optimize now".

### Scripts run

`closure.py select --diff $(git merge-base origin/main HEAD)` at `90ed982629` prints `MODE: SCOPED -- 39 script(s) run, 5 scoped out.` (skipping `frontend.py`, `ha_contract.py`, `layout.py`, `md_tables.mjs`, `open_meteo.py`).

Green on `90ed982629` (the B1 repair head; `pump_arbiter.py` and `features_actuation.py` unchanged since `0ff0ffc7ea`): `features_actuation.py` (606/606), `features_surface.py` (1334/1334), `features_inputs.py` (347/347), `manual_plan.py` (187/187), `finite_boundary.py` (165/165), `guard_pins.py` (656/656), `structure.py`, `comment_ratchet.py`, `mutation_table.py --pin-killed --base 6b75d3c366 --scripts tests/features_actuation.py --jobs 3`, and `ci_predict.py --base origin/main --only mutation`.

Green on `6b75d3c366` and not repeated on `90ed982629`: `features_cycle`, `features_dhw`, `features_model`, `features_plan`, `block_duty`, `golden`, `env_drift`, `optimality`, `validate`, `edge`, `plan_view`, `card.mjs`, `card_drift.mjs`, `setup_qa_render.mjs`, `md_tables.mjs`, `config_flow_steps`, `cycle_lane`, `debug_collect`, `deployment_shape`, `boost_duration`, `boost_drift_replay`, `assistant`, `backtest`, `doc_claims`, `harness_headers`, `ha_contract`, `worker_deadlines`, `open_meteo`, `solar_alignment`, `wood_advisor`, `frontend`, `layout`, `class_ratchet`, `entities`, and `generality_matrix`.

Not run here: `arch_score.py`, `arch_score_head.py`, and `stress.py` (no solver file or plan input is in this diff). `golden` was not re-run after `6b75d3c366`.

## Red checks

`ci_predict.py --base origin/main`: `AGREEMENT UNMERGED` against `0bba75592750` (conflict in `coordinator.py` and `tests/features_frozen_budgets.json`, because this branch stays stacked on P03 `fe7e676c9783` rather than merging newer `main`). Against merge base `b747001e5b77`, `ci_predict.py` reports 18 pre-existing `merge-subject-pr` refusals from earlier batch merges below `6b75d3c366` (`0` closures, fast, ledger, mutation, privacy, wiring, or orphan reds).

`tests/dst_checks.py` (at `6b75d3c366`): 8 of 162 fail here, and the same 8 of 162 fail at the base in the same box.

`tests/typing_ruler.py --mypy` (at `6b75d3c366`): 7 errors at both ends with numpy 2.6.0rc1; none is in a changed line.

`tests/replay.py` (at `6b75d3c366`): 2 of 233 checks, the CPU budgets of `synthetic-dhw-only.json`, over at both ends (base 2.94/0.326, head 2.90/0.300 vs 2.708/0.184).

`tools/audit/check_scopes.py` (at `6b75d3c366`): D5 seat s2 holds 4566 units against a cap of 4500 (P03 holds 4564); the B1 repair adds checks only to `tests/features_actuation.py`, not `tests/features.py`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
