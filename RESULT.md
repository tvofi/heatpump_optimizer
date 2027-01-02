INCOMPLETE: second reader of R13-MESSAGE-PATH, from the home's side
Read whole at dbbcc4af959c, then every change of the production code to 71509efd5d1a of handoff-wip/r13-message-path-wip; the probe gives the same at 0a45ec7175 and at 71509efd5d. Newest head when this was written: 81e56152b573.
Probes beside this file: h.py, p1.py, p2.py (they need reg.py of probe/pre-t-review-r13-message-path); from the root of a checkout, with the packages of the test suite: PYTHONPATH=tests:tests/hastub python3 p1.py.
In the probes the notifier, issues, messages, cold_watch and rooms are the branch's own; the coordinator, the repairs registry, the clock and the timers are stand-ins.

## Findings (B1 to N3 lie in the builder's inbox since 01:43Z; N4 came after and is not there)
B1, blocking: a thermometer that reads `unavailable`, or whose entity is gone, is never told, and the cold alarm is blind without a word.
- Who meets it: a home with one indoor thermometer whose battery dies or whose radio link drops.
- Line: notifier.py:203 keeps the problem "stale" only; inputs.py:1292 gives "unavailable" or "missing_entity"; measured_beside_floor then answers None; cold_gap reads the configuration, not the readings.
- Run: the only thermometer unavailable for 5 days: no message, nothing in Repairs; the same with a missing entity. Null, the same with "stale": told after an hour. The run hands the notifier the problem and the missing reading; that the input reader gives both is read, not run.
- Should: where cold_gap is None and no reading has come for cold_watch.SILENT, tell it; the sentence message_input_silent exists. Not for every input: a solar inverter is unavailable each night.
- main tells of stale inputs only, too (notifier.py:162 there); the cold alarm is new in this group (no cold_watch.py on main).
B2, blocking, what f11caab3fb leaves open: a refused Tibber token ends the cold alarm, and no message says so. By reading only, not run.
- Who meets it: a home with Tibber prices whose token is withdrawn or runs out, until somebody signs in again.
- Line: Home Assistant schedules no refresh after ConfigEntryAuthFailed (helpers/update_coordinator.py: 2026.12.0 lines 606 and 652, 2025.6 lines 431 and 468); _tibber_fetch_failed raises it; rooms.was_read is called from a cycle only (coordinator.py:3852); issues.note_price_outage raises its repair only where known prices bridge the gap, never for a refused token.
- Every other caller of a refresh was read for this: without a person only a change of the presence entity or the holiday calendar, an input that comes back, or the end of a disinfection run asks for one, and each gives one cycle, which is refused again. The cold watch needs two readings an hour apart.
- Home Assistant's own request to sign in is not of this domain, and the message event reads this domain only.
- Should: raise price_feed_stale for a refused token too, its text saying that no plan is made and the cold is not watched; _tibber_fetch_recovered clears it, and the hour's wait has a clock of its own.
N1, note: store_version_* notices never reach the phone. Their id ends in the store's name (store.py:480), and issues.up_now takes ids that end in the entry's id (issues.py:313). Run: two of them up for 24 h, nothing sent; null, price_feed_stale beside them is sent. scenario_external_offer belongs to no entry and is missed the same way. docs/automations.md:148 says every notice in Repairs.
N2, note: the 12 h repeat of house_cold falls between 22 and 07 in 18 of 24 homes, one home for each hour the cold begins, on 4 or 5 nights of 5. The first two messages are left out of that count. Ignoring the notice in Repairs ends it, as the docs say. Possible: the event carries Told.times, and the blueprint lets act_now through quiet hours for the first two; the next repeat comes 12 h later, by day.
N3, note: docs/configuration.md:106 still says of a lower floor without a sensor that "a repair notice says so"; lower_floor_modelled is a log line now.
N4, note, a carry not met: a restart repeats the message of a sensor that is silent already.
- Who meets it: a home that restarts while its thermometer, tank or outdoor sensor is silent, once for each restart.
- Line: what was told is kept SETTLE_S, 3 h, after a start, unless it is found again (notifier.py:308, 411). Indoor, tank and floor return count as stale only after 360 min, outdoor and the energy counters after 180 (const.py, INPUT_MAX_AGE_MINUTES), and a start writes a restored or retained state anew.
- Run (p2.py), 5 days, a restart each night at 03, times told: thermometer 6, tank 6, outdoor 6. Nulls: no restart 1; a time stamp the restart leaves 1; a limit of 60 min 1, of 120 min 1. A limit of 150 min 6: probably since half-hour cycles find it again just as the 3 h end.
- That a start renews the stamp is taken from how Home Assistant restores states, not run.
- Should: an input told as stale is kept until its own limit has passed since the start.

## Suspicions, not settled
- After a refused token the power switch may stay as last written: off_restore.async_cycle and number_restore run in a cycle only (_async_hand_back), and the plan is not stale yet in the cycle that fails. The arbiter's own timer goes on without a cycle; what it does once the plan has run out was not read. Outside this group; main not read.
- Steps released from a manual plan at night are given in the morning although the plan has ended: the payload drops its key, so Notifier._seen keeps the last answer. Read only.

## Carries of the three design reviews: where the code meets each, by reading
Restart repeats nothing: Outbox._over, SETTLE_S, but see N4. Groups silence nothing: EXPLAINS alone. Update from an older store: told_before, in async_load. Nothing told before the start: once_heard. Floor in force: comfort_floors_c, measured_beside_floor. Two bad readings: cold_watch.SILENT. Off windows: cold_gap, longest_open_h. Alarm shown from the stored state: async_load. Morning question at a start too: the blueprint's start trigger. Two entries: one message each. Log line once: log_held. Dead pump on a first holiday date: STALLED, 36 h. Said again: AGAIN. Moving mold floor: FLOOR_STEP_K. Name clash: up_now.
NOT checked for any of them: whether a test fails without it. The roster gives the group no finding and no carry of its own.

## Followed and found right, by reading
- A predicted cold ends in a mode without a plan: the unsolved payload has an empty horizon.
- setup_check_* ids end in the entry's id and are told.
- The cold alarm in cycles that fail for want of prices: right since f11caab3fb; before it no listener was called.

Left: the mutants that show whether each carry has a test; the walks through a restart, the first day after the update from v12.0.0, two zones, zone groups, a room list, Off windows and a return from away (only homes with one zone and one thermometer were run); the blueprint run as such; B2 in a run; the other blueprints, the five translations, the merged repairs in this diff, and its changes to tests and harnesses.
