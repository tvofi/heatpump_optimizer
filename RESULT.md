INCOMPLETE

Second reader of R13-DAY-RECORD from the home's side. Design 0fb1b3e8d2, head read d7448ece2b. Findings one by one: FOUND.tsv. Scripts run with
`PYTHONPATH=tests:tests/hastub:<folder of these files> python3 <script>` from the root of a checkout of that head.
The roster gives the group no finding and no carry, so there was none to check for closure. The first reviewer's notes are not repeated here.

## Findings
1. BLOCKING, proven by runs (c1_room.py, c3_sensors.py and their .txt). While the indoor sensor gives no usable reading, the record holds a room
   temperature the model made up, and nothing in the row says so.
   - Who meets it: a home with an indoor sensor and no room list, while the sensor is unavailable or stale, and after each start until it reads.
   - The line: day_record.py:185 takes `room` from `sample.actual_temp`. `_record_accuracy` (coordinator.py:7041) fills that from the state whenever
     an indoor entity is configured, whatever it reads: `learner_room_unread` (thermal_model.py:1683) answers None for a configured slot.
     `house_level` (coordinator.py:1762) then answers the plan's own curve, else the held or default level.
   - What happens, six hours at 30 minutes through the cycle's own `_update_current_state`, the plan a stand-in whose curve rises from 22.0:
     live at 18.4: 18.4 (null control). Unavailable from the start: 21.0 in every quarter, the default. Unavailable with the plan: 22.2 to 24.4.
     Silent past its limit from 01:00 with the plan: 18.4 until then, 22.6 to 24.4 after; with no plan the old 18.4 goes on. Back an hour after
     a start: 21.0 in the first four quarters. Beside a live room list: the list's mean, which is right. `outdoor` and `tank` are empty as they should.
   - What should: an empty cell. The design names `sample.actual_temp` as the source of `room`, so the code follows its letter; what breaks is its
     rule 6 (an empty cell means no usable reading) and the rule it gives the other four temperatures (never the model's default).
   - Smallest change: the verdict exists, `house_measured` at coordinator.py:3241. `indoor_frozen` is not it: that also holds back good readings,
     under an open window for one. Tried in a copy, `actual_now` None unless
     that test holds: a dead, stale or late sensor leaves empty cells, 18.4 and 20.5 stand where measured, and finding 2 is gone
     (c3_sensors.fixed.txt, c2_diag.fixed.txt). A sensor that reports on change only and holds still gets empty cells after the
     integration's own limit for it, 6 hours. No test script was run on the copy.
   - Why no test sees it: the tests set `room_temperature = 20.5` by hand beside a sensor at 21.3, and expect 20.5.
   - The note with this finding is in the builder's inbox; the builder's head at this push is d7448ece2b.
2. Not blocking for this group, and on main too. `_settle_interval_diag` (coordinator.py:907) stores the same value as the interval's `actual` room:
   18.4 live, 21.0 unavailable, 24.4 with the stand-in plan (c2_diag.py, c2_diag.txt, run at d7448ece2b; at main 33fe6194ce the lines 921, 7040
   and 7092 read the same, not run there). The diagnosis then weighs the model against its own value.
3. Not blocking, read and not run. Zone groups with thermometers of their own (`read_groups`, inputs.py:1544): the record has `room` and `lower`
   only, and the room history holds the room list only. Where a zone's thermometer is not in that list, the second and third zone's temperature is
   kept in neither, so no later page can show it. The design's table of houses has no such house.

## For R13-LOOK-BACK
- A home with no outdoor sensor plans on the forecast's outdoor temperature and has an empty `outdoor` column for good: the design's choice.

## Followed and found right
- By a run: a meter at 0 W for six hours gives `on` 0 in every quarter, whether it repeats its reading or reports on change only (c3_sensors.txt).
- By reading: reasons are constants, about 50, none found that is built at run time; the limit is 100 codes. The modes were not counted.
- By reading: temperatures reach the record in degrees C. `lower`, `outdoor`, `tank` and `buffer` go through the cycle's own reader, key and age
  limit, so plan and record agree on what is stale, and the log latch does not alternate between the two reads.
- By reading: an interval cut by a restart, and one closed again within three minutes, is settled by neither the ledger nor the record.
- By reading: the subscription to the running signal is dropped at release (`running_signal.detach`), and the record holds no coordinator.
- By reading: the moved code in `ledger.py` and `room_history.py` keeps the keys, means and bounds it had.

Left: the walk through eight homes (one kind of home was driven, its sensors varied; no person's own change, no update from v12.0.0 and no long or short day was run); finding 3 by a run; the tests outside features_surface.py and the end of that file; other places that take a held or planned value for a reading.
