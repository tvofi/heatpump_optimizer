INCOMPLETE

Second reader of R13-DAY-RECORD from the home's side. Design 0fb1b3e8d2, head read d7448ece2b. Findings one by one: FOUND.tsv. Scripts run with
`PYTHONPATH=tests:tests/hastub:<folder of these files> python3 <script>` from the root of a checkout of that head.
The roster gives the group no finding and no carry, so there was none to check for closure. The first reviewer's notes are not repeated here.

## Findings
1. BLOCKING, proven by a run (c1_room.py, c1_room.txt). With a dead indoor sensor the record holds a room temperature the model made up.
   - Who meets it: a home with an indoor sensor and no room list, while the sensor is unavailable, also after a restart until it reads.
   - The line: day_record.py:185 takes `room` from `sample.actual_temp`. `_record_accuracy` (coordinator.py:7041) fills that from the state whenever
     an indoor entity is configured, whatever it reads: `learner_room_unread` (thermal_model.py:1683) answers None for a configured slot.
     `house_level` (coordinator.py:1762) then answers the plan's own curve, else the held or default level.
   - What happens, six hours at 30 minutes through the cycle's own `_update_current_state`: sensor live at 18.4, `room` 18.4 (null control);
     unavailable from the start, 21.0 in every quarter, the model's default; unavailable with a plan in force (a stand-in plan, its curve rising
     from 22.0), 22.2 to 24.4, that curve. `outdoor` and `tank` are empty in the same two runs.
   - What should: an empty cell. The design names `sample.actual_temp` as the source of `room`, so the code follows its letter; what breaks is its
     rule 6 (an empty cell means no usable reading) and the rule it gives the other four temperatures (never the model's default).
   - Smallest change: `room` only where the level was measured. The verdict exists, `house_measured` at coordinator.py:3241. `indoor_frozen` is not
     it: that also holds back good readings, under an open window for one.
   - Why no test sees it: the tests set `room_temperature = 20.5` by hand beside a sensor at 21.3, and expect 20.5.
   - A stale sensor takes the same branch of `house_level` (`indoor.ok`): read, not run.
   - Both lines stand unchanged at the newest head, d7448ece2b. The note with this finding is in the builder's inbox.
2. Not blocking for this group, and on main too. `_settle_interval_diag` (coordinator.py:907) stores the same value as the interval's `actual` room:
   18.4 live, 21.0 unavailable, 24.4 with the stand-in plan (c2_diag.py, c2_diag.txt, run at d7448ece2b; at main 33fe6194ce the lines 921, 7040
   and 7092 read the same, not run there). The diagnosis then weighs the model against its own value. A measured-only `actual_now` in
   `_record_accuracy` would settle 1 and 2 in one place; tests that set the room by hand would then need a reading (not tried).

## Suspicions, not settled
- `on` with a meter that reports only on change: the running class reads the meter through its 30-minute age limit (`read_state_power_kw`,
  inputs.py:1453), so a longer stop may turn into "not known". `age_limit_for` may lift the limit for such a sensor; it was not read.
- Zone groups with thermometers of their own (`read_groups`, inputs.py:1544): the record has `room` and `lower` only. Whether the temperature of a
  third zone is in the room history was not followed.

## For R13-LOOK-BACK
- A home with no outdoor sensor plans on the forecast's outdoor temperature and has an empty `outdoor` column for good: the design's choice.

## Followed and found right, by reading
- Reasons are constants, about 50 in all, none found that is built at run time; the limit is 100 codes. The modes were not counted.
- Temperatures reach the record in degrees C: `InputReader.read` converts first. `lower`, `outdoor`, `tank` and `buffer` are read by the same reader,
  key and age limit as the cycle's own reads, so plan and record agree on what is stale, and the log latch does not alternate between them.
- An interval cut by a restart, and one closed again within three minutes, is settled by neither the ledger nor the record: they agree.
- The record's subscription to the running signal is dropped at release (`running_signal.detach`), and the record holds no coordinator.
- The moved code in `ledger.py` and `room_history.py` keeps the keys, means and bounds it had.

Left: the walk through eight homes (one home was driven, in three states of its indoor sensor); a stale sensor, a dead sensor beside a live room list, and three zones, each by a run; the two suspicions; the tests outside features_surface.py and the end of that file; the other places that use a held or planned value as a reading.
