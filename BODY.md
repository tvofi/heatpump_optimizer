Each step's writes belong to that step: the arbiter, the supply gate and the step tail no longer carry one step's mode, set-point, lease or displace into the next. Builds `R12-SEAM-actuation-step` on its approved shape, ADR-R12-008.

stacked on 96442c21 (`handoff/r12-fix-4854-rebuild3`, its later head `b1ba6677b1`), then on `1a9285d3d9` (`handoff-wip/r12-plant-shape-f-on-4845`), merged into the reviewed head `ab8602d745`. That commit holds main `29be5a7849`, #4845, #4855, #4907 and #4908, which land first. "The base" of a before-figure is `b1ba6677b1`.

Closes #4408
Closes #4410
Closes #4411
Closes #4436
Closes #4458
Closes #4719

Refs #4763, #3764: they close in `R12-CLASS-CLOSE-PRODUCT`, because a later group holds a member (`D16-s2-01`).
Refs #3800: every flagged site is dispositioned below, so it can close at this merge; the roster does not list it for this group, and preflight refuses the keyword here.
Refs #3783: its write surface reads 0 here; its card inputs are carried to `R12-NZONE-CARD-DOCS`.

### What changes

- `#4408` (`D16-k2-11`): an idle row on a running pump whose mode serves hot water writes the tank gate, not the configured set-point (`pump_arbiter._idle_row`). A disinfection hold and the pump's own charge keep their target.
- `#4458` (`D17-k3-8`): the same row gates a blocked duty. Under Block Space Heating alone it takes the hot-water mode with the tank and the room gated; with no tank, or both duties blocked, it writes no mode and gates the room set-point. The mirror, Block DHW on a hot-water step, gates the tank.
- `#4436` (`D17-k1-B4`): the 90 min (30 min) lease runs on the duty a pass serves, so a both step's hot-water leg counts. A switched-off pump and letting go of the pump each end the stretch. Under Control the ledger plans a lapsed step as the baseline, as before. Under Observe no pass serves, so no lease runs: a hot-water step past 90 minutes stays hot water in the ledger, where the base booked the baseline.
- `#4410` (`D16-k2-7`): `_actuate_plan` cuts the action again when a step began since the cut (`pump_arbiter.recut_late`), behind the step tick's own gate.
- `#4411` (`D16-k2-10`): the arbiter listens to the supply switch, so its switch-on starts the pass that writes the set-points.
- The review's findings on that pass. A pump that has just been switched on can still show the number it reports while off.
  - Until the switch has read on for 45 s (`runs.supply_settled`), no reading counts as a refused write or as an edit, and a record from before the switch-on is sent again once.
  - The first space write captures the user's baseline, so it waits while the entity still shows the number noted while off. The reading's change, or the first tick past the 45 s, starts the pass that sends it. The mode, the tank and an armed space set-point still go at once.
  - Once the settled entity shows the switch-on write, that write counts as taken, so a person's first set-point after it becomes the baseline Off restores.
  - A configured switch that is off, unavailable or unknown captures nothing and counts no miss. With no switch configured nothing changes.
  - The 45 s cover Home Assistant's default 30 s poll. Known residual: an entity polled more slowly can still have its off number captured, where nothing was noted while off (a restart) or the poll comes after the 45 s.
- `#4719` (`D3-k1-8`): checks at exactly -20 and +20, and half a degree outside. No production change.
- `D16-s1-02`: the valve target is put on the entity's step and range before it is compared (`ValveTarget.command`).
- `D16-s1-03`: a frequency entity that states no range is held to the configured one after its step's rounding; a range no step lies in writes nothing.
- `D16-s1-04`: a displace is noted as in force only once `heat_curve.publish` answers True. The cycle's lag update no longer notes it either.
- `D1-s2-75`: the room-source save stamps its hour only when the save landed.
- `D1-s3-80`: the pump-mode notice is noted closed only once its delete landed.
- `D12-s3-03`: a quiet window's silent ceiling under an on/off pump's running level is dropped, in the scheduled solve and the what-if. The window stays a silent window, so the switch is still held.
- `D6-s1-82`: the modelled displace lag advances by the time since the last cycle; with none, or a clock that ran back, by one configured interval. `docs/heat-curve.md` says so, and no longer says the plan starts from the tracked value.
- Carry of #4857: `supply_hold.tank_reason`, `boost._dhw_floor` and `coordinator._outage_dhw_hold` compare the store with what the tap minimum needs (`DhwStore.store_temp_for_tap`).
- `#3783`: a GCHV night register is written, and recorded, on its entity's step.
- `docs/configuration.md` states the switch-on (`#4411`), the lease on a step planned for both (`#4436`) and that the card's silent windows drop their ceiling on an on/off pump that cannot run under it (`D12-s3-03`).

- Checks that pinned the old behaviour are updated in place, at the same line count, in `tests/features.py`: the off-window null now runs both installs on the switch; the valve remembers the value it sent (23.0, not the asked 23.5); the lag's expectation follows the interval; and a displace is noted by a send. Stubs gained the `dhw_store` the floors now read.

### Not reproduced, open, departed

- `D1-s3-09`: not reproduced. At the base `silent_cap_kw` refuses all four of NaN, both infinities and `10**400` (0 of 4 let through), because `EntryConfig` refuses them first. No production change; one check pins it.
- `#4411`, a departure from the finder's proposed fix (the whole row ahead of the switch-on). A pump that is off shows set-points of its own, so a space write there would capture its number as the user's baseline, and a pump that drops a write while off would wait out the grace. The issue names listening to the switch as the alternative; it reads 0 s on every arm of the finder's harness.
- `#3800`, `async_publish_ecl110_command`: when the offset entity is already unreadable as `publish` starts, `publish` answers True and the displace is not resent until the next cycle. The approved design of #4854 decided that (section 2, item 2), so it is not changed here.
- `D16-s1-04` leaves the lag model following the plan's displace, also while a fault hold keeps it back.

### #3800, every flagged site

`python3 tools/audit/classes/p11_write_record.py` reads 19 at the base and here. By reading, none books a write Home Assistant drops:

| Site | Disposition |
|---|---|
| `coordinator._async_update_data`, `async_set_mode`, `_update_current_state`; `services.handle_run_optimization`; `off_restore.async_arm`, `async_unload`; `pump_arbiter._listen` | the later record is not of that write (a cycle flag, the mode, a reading, the solve's answer, the arm's entry, a grace timer, a listener) |
| `disinfection.turn_on`, `release`, `release_blind`, `_write`; `legionella.async_track_cycle`, `_drive_switch` | `_write` answers False before the call where the switch reads neither on nor off, and reads the write back |
| `freq_control.FrequencyWatchdog.command`, `mixing_valve.ValveTarget.command` | the one caller of each tests `delivers_to` first |
| `off_restore._arm_restorer`, `async_restore` | `_land` tests `delivers_to`; a refusal stays armed |
| `heat_curve._write_persistent_target` | refuses an entity that does not read, and `_send` reads it again |
| `coordinator.async_publish_ecl110_command` | records only on `publish`'s True; the exception is the design decision above |

### Each supported setup

| Setup | Behaviour | Pinned by |
|---|---|---|
| select with single duties (Tuya) | the block writes the hot-water mode; an idle step on Heating keeps the configured tank set-point | `features_actuation.py` `D16-k2-11`, `D17-k3-8` |
| select with none (Modbus) | both set-points are gated | `D17-k3-8` |
| no DHW | the block writes no mode and gates the room set-point | `D17-k3-8 matrix` |
| no supply switch | an idle step keeps the configured tank set-point; the arbiter listens to none; the late cut still applies | `D16-k2-11 domain`, `D16-k2-10` null |
| indoor or water set-point | an indoor one is gated under a block; a water one is at its gate on every idle step | `D17-k3-8` (indoor), `features.py` |
| combi store, separate tank | the combi's minimum is converted, the separate tank's is unchanged | the combi check, 40, 47 and 60 °C on both |
| on/off, modulating | the silent ceiling is dropped, or kept | both `D12-s3-03` checks |
| ECL110 topics, offset entity | noted once sent; the lag follows the clock | `D16-s1-04`, `D6-s1-82` |
| null: none of these keys set | goldens unchanged | `tests/golden.py`, `tests/env_drift.py` under `GOLDEN_MODE=drift` |

### The merge with `1a9285d3d9`

One content conflict, `boost.persist_room_source`'s last two lines; the drivers resolved the rest, and `tests/structure.py` measures the sums they wrote (`class_excess_loc` 16168, `max_class_loc` 7315, `module_excess_loc` 21314).

- Line 1: `if await save_held(coord, _ROOM_SOURCE, lambda: room_source_store(coord).async_save(data)):`. The `if` is this branch's (`D1-s2-75`); the name `room_source_store` is the other side's rename.
- Line 2: `_ROOM_SAVED_AT[coord] = now`, inside that `if`: this branch's.
- `tests/features_actuation.py`'s stub of `_room_source_store` follows the rename, and the ledger row of line 1 is taken again.

### Budget

Paid, not raised: `switch_age` and the settle rule sit with the other entity readings in `inputs.py`, comments that recounted history are cut, the block rule moved to its owner (`boost.unblocked`), the plan-series reader to its owner (`plan_step.planned_value`), and `_write_night_schedule` lost its hand-built dict. The ledger rows of the lines this removes are deleted. `restore CMP_BOUND 27302fcc` of `boost.py` is triaged equivalent, by reading.

### Alternatives refused

- `#4458`, serving the hot-water row itself: it would ask a tank charge the plan did not book.
- `D6-s1-82`, passing the configured interval: an extra refresh would still advance the lag again.
- `D12-s3-03`, raising the ceiling to the pump's level: it changes nothing against dropping it, and reads as a cap.

## Head

aed63bc06e272d0a8fffcc3aec160b4be97c8530

Taken on 2026-12-24. The merge parent `1a9285d3d9` is the base of the diff below; before-figures of the finders' harnesses are at `b1ba6677b1`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 1a9285d3d9...HEAD --mutant <key> --cmd 'python3 tests/features_actuation.py'`, the last with `tests/manual_plan.py`:

```text
PROOF custom_components/heatpump_optimizer/boost.py:1114 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/boost.py:922 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1189 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1925 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1764 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1518 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1538 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/supply_hold.py:140 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6063 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7513 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5939 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/mixing_valve.py:247 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:241 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/quiet_windows.py:535 LINE_REVERT: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit
```

`python3 tests/mutation_table.py --pin-killed --base 1a9285d3d9` leaves 0 of the sites this diff adds unpinned. Two anchors are triaged equivalent: `if TYPE_CHECKING` in `mixing_valve.py`, and the two end comparisons of the silent ceiling in `quiet_windows.py`.

## Null control

- This head's tests over the production code of `1a9285d3d9`: `tests/features_actuation.py` fails 18 checks and `tests/manual_plan.py` 2, then each stops at a name that code lacks (`pump_arbiter._blocks`, `plan_step.planned_value`). The window-edge check (`#4719`) and `D1-s3-09` pass there, as said above.
- The wake checks over the reviewed arbiter (`957a4de544`, `ab8602d745` merged): 4 fail and the script then stops at `runs.supply_settled`, with the review's numbers (25 captured where 45 is the user's; 45 left and a retry raised where the plan's value is owed). The edit check over `58f630b4e6`'s arbiter fails with 40 and 45 kept where a person set 47, and 21 where they set 22.
- The finders' null arms are unchanged at both ends: see the null rows below.

## Figures

Each finder's harness, from its ref, before (`b1ba6677b1`) and after (this head). No harness is in this tree.

| Finding, harness (sha1) | Before | After | Null, both ends |
|---|---|---|---|
| `D16-k2-11`, `m3_minrun_resolve.py` (`e24dd47ad5`) | `modbus_tank_asked_s=325` | 0 | `tuya_tank_asked_s=0`, `modbus_run_s=600` |
| `D16-k2-7`, `m3_tail.py --scenario late` (`d64e2385a9`) | `late_wrong_step_writes=2` | 0 | `null_late_wrong_step_writes=0` |
| `D16-k2-10`, `m3_switch_on_order.py` (`1afe780c42`) | `modbus_after_partial_tank_asked_s=60`, `tuya_after_partial_stale_indoor_s=60` | 0, 0 | `mode_before_supply_violations=0` |
| `D17-k1-B4`, `b9_dhw_lease.py` (`0a1c6fb54c`) | `max_dhw_only_min=173` | 91 | `room_below_plan=1` |
| `D17-k3-8`, `entB_block_space_gate.py` (`d5595e9b9e`), clock frozen at 2026-12-16 10:07 UTC | `space_gate_open_under_block=1` | 0 | `null_unblocked_gate_open=1` |
| #4857's carry, `combi_probe.py` (`393a522d0e`), combi store at 47 °C | not cold, twice | cold, twice | 40 °C cold; a separate tank unchanged at 40, 47 and 60 °C |
| `D6-s1-82`, `findings.py --only lag_fraction_error` (`cf66a3a07f`) | 0.5 | 0 | see below |

- `entB_block_space_gate.py` reads `pump_arbiter._without_block`, which moved to `boost.unblocked`. It ran unmodified after the fix and before the move (0, null 1), and at this head with that one name bound to its new home (0, null 1).
- `lag_fraction_error` updates twice at one frozen instant, so a lag that follows the clock reads 0 there. The companion is the `D6-s1-82` check: with a 2 h time constant and a command of 10, 30 min moves 2.5 and 60 min 5, the documented fractions. The base moves 1.25 in every case.
- Class enumerators: `python3 tools/audit/classes/n_step_grid.py --no-card` 1 -> 0; `python3 tools/audit/classes/n_stale_step_actuation.py` 26 -> 26; `python3 tools/audit/classes/p11_write_record.py` 19 -> 19. Their controls hold (`python3 tests/class_ratchet.py`).
- `python3 tests/structure.py`: passes, no budget raised.
- Whole run, 23 scripts, each rc 0: `tests/features.py` (6487), `tests/entities.py` (3295), `tests/features_plan.py` (383), `tests/features_actuation.py` (265), `tests/features_surface.py`, `tests/features_model.py`, `tests/features_inputs.py`, `tests/features_dhw.py`, `tests/features_cycle.py`, `tests/manual_plan.py` (178), `tests/block_duty.py` (285), `tests/guard_pins.py`, `tests/config_flow_steps.py`, `tests/doc_claims.py`, `tests/structure.py`, `tests/class_ratchet.py`, `tests/typing_ruler.py`, `tests/arch_score_head.py`, `tests/harness_headers.py`, `tests/finite_boundary.py`, `tests/deployment_shape.py`, and `tests/golden.py` and `tests/env_drift.py` under `GOLDEN_MODE=drift`. It ran at `ffc0f509ea`; this head adds one case to a check of `tests/features_actuation.py`, green here, and its ledger row.
- `tests/dst_checks.py` (161) passes at `4c93bfbb88` under `HASTUB_TZ=Europe/Stockholm`.
- Not run here: `tests/stress.py`, which needs the machine to itself; CI runs it.
- `python3 tools/audit/archscore/score.py --diff 1a9285d3d9 HEAD`: dS +0.0000 NULL.

## Architecture score

- coord_footprint: 2509 -> 2516 from main's merge base `29be5a7849` to this head, and the whole rise is the stack's (#4845, #4854, #4855, #4908), so its reason belongs to those pull requests. This group's own diff, `1a9285d3d9` to this head, moves no gate metric: `python3 tools/audit/archscore/score.py --diff 1a9285d3d9 HEAD` reads dS +0.0000 NULL.

## Red checks

- `arch-score / arch-score`: red on the stack's rise above until those pull requests merge. The gate itself is the cheapest detector, about a minute; there is nothing of this diff to repair.
- Met on the way and repaired here: the typing census (`tests/typing_ruler.py`), the P2 owner registry (`tests/entities.py`), the ten-parameter line (`tests/arch_score_head.py`), the comment ratchet (`tests/doc_claims.py`) and the span-home rule (`dev/audit/harnesses/features_freeze.py`). Each is the cheapest check that reads its fact.
- `tests / mutation` at aed63bc06e27: red by construction on the 17 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
