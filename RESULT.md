repair-later

# review-late-4962: circulation pump planning, judged on main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1

## Findings, worst first

1. **While the pump stands, the valve learner takes the standing water for a cooler valve curve, and the plan uses it.**
   - Where: `valve_store.py:1603` (`observe_valve_shift`), called at `coordinator.py:4411`, before `circulation.observe_flow` (`:4418`) and with no `learning_freeze` question. Its target is `mixing_valve_target` or the top of the comfort band, so rooms between the day's target and the top, which is where a stand is held, count as "all below target".
   - Merge history: #4962 added the stand; `observe_valve_shift` came with #5016 (commit 2d79a4f64e). Neither is wrong alone.
   - Houses: valve mode manual or smart_read, an outlet (or house supply) sensor, a space pump entity, a stored volume of 100 L or more, no combi store, no zone groups. smart_write and zone groups are untouched.
   - Number: in the real input cycle the shift goes from 0 to -1.04 K (2 C outside, pipe 24 C, default house) one cycle after the stop, while the learners' own reason already reads `space_pump_mixed`. A lossy house (0.30 kW/K, +1 C, pipe 22 C) learns -5.50 K. It lasts until the first sample with the pump running.
   - Effect: with -5.50 K, on `winter_typical`, 4 of 4 starts are worse beyond the solver's noise: cost less the tank's end heat +2.34 to +8.21 (noise at most 0.15 to 0.22), 6.0 to 14.9 more degree-hours under the target. With the house's end heat priced too, 3 of 4 are worse (+5.24 to +7.56) and one is 0.30 better. The plan starts the compressor at once (1.1 to 1.8 kW) where the right plan waits. At -1.04 K no harm shows. `winter_extreme` is inconclusive: its noise is as large as the difference.
   - Limit: open loop, 24 h, one plan. The product plans again each cycle and drops the shift soon after the pump runs, so this is not a daily bill.
   - See it: `harness/shift_while_standing.py` (parts A to D).
   - Repair: small, a few lines and one test. Judge the pump first (`observe_flow` before `observe_valve_shift`), and while it reads still or mixed neither learn nor apply a shift.
   - Carry: R12-OWNER-CIRCULATION-PLANNING

2. Note, text only: the header of `pump_schedule.py` (lines 10 to 20) still says the space pump is forced on whenever the plan wants heat and stops only in idle slots. Since #4962 it also stands behind a proven tank while heat is planned. The design asked for this text to move; an earlier head (64c2335a965d) had it, and the rebuild at e97c9da964bb lost it. The user texts and `docs/how-it-works.md` are right.
   - Carry: R12-OWNER-CIRCULATION-PLANNING

3. Note, text only: `docs/architecture.md:148` still says the fuse advisor keeps the instant its verdict "was reached"; it keeps the instant the question is due again (resolution 8d3c2cd4d7, #4951 over #4947).
   - Carry: R12-OWNER-CIRCULATION-PLANNING

4. **Note, instrument: the feature's own closed-loop harness no longer runs for two-zone houses.** `dev/audit/harnesses/r12_circulation_tank_stop.py:65` calls `valve_store.two_zone_uas`, which #5016 removed (commit a0d54e3891). Those rows come back as `error`. Repair: one call, as in `harness/r12_circulation_tank_stop.py` here (`emitters.emitter_circuits`).
   - Carry: R12-OWNER-CIRCULATION-PLANNING

## The stop against today's rule on main now

Closed loop with the repaired copy, the stop against the pump without it: 15 pairs with a proven tank and one null.

- **None worse: 6 better, 9 the same.** Best: install 978 (two zones, 50 C tank, 4-way) 8.872 to 5.822. Install 974 is 2.194 to 2.097 with a 4-way valve and the same with a 3-way; install 969 is the same. Hours under the minimum are 0 everywhere, missed hot water is unchanged, and the pump starts at most twice a day.
- Null, no proven tank: identical. Planted control, a pump that never runs: judged worse (14.598 to 15.760), so the judge can say worse.
- Weaker than the design's play: 24 h with no settling (default 48 after 24), and installs 969 and 964 plan every 2 h, not every half hour. It is a sample of the 247 rows. The plant is the harness author's; the repair of the copy is mine.
- See `harness/closed_loop.out`.

## Looked for and not found

- **Lost, reverted or doubled code.** 358 merges behind the branch, 105 with a resolution of their own, 50 of those in product code. No circulation function, guard or test is lost, back, or there twice, up to main now. One octopus merge (3e3ff74c8e) could not be replayed.
- The same resolution (8d3c2cd4d7) dropped #4947's guard against a fuse verdict stored under a clock that ran ahead. Harmless: the month check asks again at once, or at worst when the month ends (`harness/fuse_clock.py`).
- **The stop's rule**: 588,816 random steps, no stand against frost, an unread outdoor sensor, a fired store over 67 C or a room near its floor; none begun under the top; none over 24 h (`harness/stop_grid.py`).
- **Upgrade**: releases before 6.6.1 stored an unanswered tank volume, but as 35 L, under the 100 L limit. It proves no tank.
- **The last independent review's blocker** (64c2335a965d: the pump stayed off when Home Assistant stops) is repaired by `before_stop`, with tests.
- **Tests**: `features_actuation.py` 737 of 737, `guard_pins.py` 1029 of 1029, on main now. Four mutants of mine (no volume question, no wood clause, warmest for coldest room, no 3 K margin) each fail named checks.

## Claims in the pull request's text

- The bounds it gives for the stop agree with what I ran. The actuation suite passes on main now with 737 checks (671 in the text, at its own head). I did not re-derive its budget, architecture score, replay or mutation figures.
- The text shows no closed-loop figures. The design asked for all 247 rows, solve by solve, with a worse row blocking. I did not find out whether an earlier review ran them on the final form; the sample above is no substitute.

## Not covered

- The #4951 part of the diff (emitter evidence, valve outlet form, card and process view, slab seed) was only checked for merge losses, not for behaviour. Its files were largely rewritten by #5016 and #5026.
- Card pictures. The full gate and the mutation table.
- A plan made every cycle with finding 1 in it.
- Real relays, and a pump entity whose state never reads on or off.
- The routing guard limited direct reading; helpers read parts of the code for me. I read `pump_schedule.py`, the #4962 change to `circulation.py`, most of `off_restore.py`, and the learner code in finding 1 myself.
- The comms script's first two checkpoints could not take a snapshot (a temporary file vanished under it).
