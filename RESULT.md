INCOMPLETE
# R13-LEARNER-LAWS, second reader from the home side, head 44c950a2109488c615dfe397ca6f7ce4d2599c3e
L1 to L9 of the first review are not repeated. Main means the merge base 4989674191b5 here; origin/main has since moved to 33fe6194ce, which I have not read. The two probes beside this file run from a checkout with PYTHONPATH=tests/hastub:custom_components:tests.

## Findings, heaviest first
**C1, BLOCKING: an unknown sun counts as dark, so a right model raises the drift alarm in the default home.** Not on main.
- Who: no solar sensor, the shipped solar source (weather entity, const.py:85; the comment above it says most integrations publish no irradiance), something is written to the pump, no power meter and no duty cycling, so the house loss learner is frozen (thermal_model.py:1709 learner_unmetered).
- Where: accuracy.py:314 settle_room asks "not is_sunlit_interval(state.solar_radiation)". coordinator.py:4310-4317 writes that field only with a solar sensor or Open-Meteo. Otherwise it stays 0.0, and a source that is lost reads 0.0 as well. thermal_model.py:1987 takes 0.0 and None as no sun. All 24 hours then count as dark, while the plan has no sun and the house gets it.
- What happens, proven by probe (c1_unseen_sun.py unseen 3 60 9 59 c: the real solver in a closed loop with the tree tracker and snapshot ring; the house is the planning model plus the sun; March, 59 N, clear, 60 min): 12-hour error per day -0.81 -0.48 -0.50 -0.52 -0.53 -0.55 -0.53 -0.57 -0.59 C, 1-hour error -0.06. The alarm comes at the first tick after day 7. auto_rollback_justified is true and rollback_target picks the snapshot from two weeks before (the probe places one judged in band in the ring), so every learner would be set back.
- Merge base, same run: -0.06 C every day, no alarm in 9 days.
- What should happen: an hour counts as dark only where the sun is known, or by the position of the sun from the configured place and clock. Otherwise the day says nothing. The drift alarm paragraph in docs/how-it-works.md promises dark hours only; that is untrue in this home.
- With the loss learner running (c2_unseen_sun.py) the loss scale bends and the alarm stays away in these runs. unseen 3 60 12 59 c learn: -0.84 on day 1, then -0.35 down to -0.09, scale 1.00 to 0.79. unseen 4 60 12 50 ccocc learn: clear days -1.64 on day 1, then -0.57 to -0.84; the streak reaches 4 of 5 twice, ended once by an overcast day and once by the end of the run; scale down to 0.71.
- Eight clear April days at 50 N with the learner (unseen 4 60 8 50 c learn). Raw output, put in by a script at the time of writing and not judged by me:
  - head: 04-10 c: -1.64; streak 1 | scale 0.909 | 04-11 c: -0.82; streak 2 | scale 0.846 | 04-12 c: -0.71; streak 3 | scale 0.801 | 04-13 c: -0.66; streak 4 | scale 0.770 | 04-14 c: -0.60; streak 5, alarm up | scale 0.749 | 04-15 c: -0.61; streak 6, alarm up | scale 0.733 | 04-16 c: -0.59; streak 7, alarm up | scale 0.722 | 04-17 c: -0.57; streak 8, alarm up | scale 0.713 | 04-15: ALARM; automatic rollback takes the snapshot of 2027-04-03T00:00:00+00:00 | rc 0 | 
  - merge base: 04-10 c: -0.11; streak 0 | scale 0.909 | 04-11 c: -0.10; streak 0 | scale 0.846 | 04-12 c: -0.09; streak 0 | scale 0.801 | 04-13 c: -0.09; streak 0 | scale 0.770 | 04-14 c: -0.08; streak 0 | scale 0.749 | 04-15 c: -0.08; streak 0 | scale 0.733 | 04-16 c: -0.08; streak 0 | scale 0.722 | 04-17 c: -0.07; streak 0 | scale 0.713 | rc 0 | 
- A note with C1 was started to the builder at 01:27Z, but the sending was cut off and I have no receipt. Take C1 as not delivered. That note says an overcast day ended both streaks of 4; the line above is the right account.

## Sibling places, untouched and also on main
- S1, thermal_learning.py:988: the gate of the house loss learner takes an unknown sun as dark in the same way. Effect shown on the head by the two 12-day c2 runs: the learned scale falls to 0.79 and 0.71 in a house whose true scale is 1.00. That main has the same gate is by reading.
- S2, tariff.py:277 (PeakTracker): any change of month closes the month. A clock set back over midnight on the 1st closes the new, almost empty month on top of the billed peaks of the old one. This is D14-s1-75 in its month form. By reading; rare.
- S3, dhw_draws.py:74-83 (DrawStats.fold): any change of label or date closes the open occurrence, so a demand window over midnight is counted again when the clock flaps. By reading; very rare.

## Suspicions I could not settle
- U1, draw_range.py _idle_raise_kw: the idle raise is now capped at the entered minimum, 0.5 kW with none entered. A meter whose standby reads at or above that cap would count as running, and standby would be booked as heat where main books none. Read only, no probe.
- U2, a commuter whose away indicator is a person (docs/configuration.md:674). Leaving moves the solve to the away target at once (away.py, _setback_target and solve_bands), but promises filed up to 12 hours before stay: void_pending runs only on a change to a mode that does not solve (coordinator.py:4179) and for an experiment (7192). Leaving and returning on five workdays in a row could give five wrong days in a row, and the alarm. The two errors have opposite signs and may cancel. Not probed, and I have not checked whether off_plan or the freeze covers it. Lines naming away in the files that decide it, put in by a script:
  - accuracy.py:865:#: Why the COP learner turned an interval away: one code per guard of
  - learning_freeze.py:29:REASON_AWAY = "away"
  - learning_freeze.py:30:REASON_AWAY_RECOVERY = "away_recovery"
  - learning_freeze.py:79:#: Kinds an away period falsifies: the occupancy-borne ones.
  - learning_freeze.py:80:_AWAY_KINDS = frozenset({Sample.OCCUPANCY, Sample.COMFORT, Sample.TANK_DRAW})
  - learning_freeze.py:104:    away: bool = False

## Followed and found right, all by reading
- Day change: the snapshot is taken before the day is judged and carries the last judged day; the health used is that of the closed day.
- Restart: clean_since starts empty, so 12 hours pass before a long promise counts; streak, silent days and judged value are stored.
- First day after v12.0.0: old snapshots carry no judged_c, so an alarm comes as a notice without a rollback; an old alarm stands until a judged day in band or 14 silent days.
- A mode that does not solve and an experiment void the open promises. One own change of the target spoils one day at most, and five are needed.
- Deferred draws are taught once, away or not. opens_day serves all four daily counters. The coupling sample is settled in the same cycle.
- wear.py and ledger.py key by month and duty_switch.py:250 takes the larger value, so none of the three has the fault of D14-s1-75.
- Names this branch changed or removed: no clash seen in the added lines of the other open round-13 branches.

## The 11 findings of the group
- The roster gives no open carry. I located the checks in tests/features_model.py, but I have not read their bodies and have not taken a fix out to see one fail. So I call no finding closed.
- D7-s3-04: 16965-16989, 17436 (the builder calls it met only in part). D2-s2-77: 17001, 17450. D2-s4-79: 17014, 17022, 17033, 17466. D2-s4-04: 17075, 17089, 17483, 17501, 17509 and features_dhw.py:951. D2-s4-02: 17118-17154. D2-s4-73: 17168. D2-s4-75: 17199. D14-s1-75: 17206, 17233, 17247, 17261, 17529. D15-s2-04 and D15-s2-05: 17303-17389, 17524. D14-s1-72: 17424 and tests/replay.py --kernel-checks coupling.

## Homes
- Walked: the default home with and without the loss learner (probe); a restart, the first day after v12.0.0 and one own change of the target (reading).
- Not walked: a fixed-speed pump whose range is entered too wide, a tank with a 1 C sensor and daily draws, a buffer with 0.5 C steps or a throttling valve, two zones with one unheated, a home where nothing is written, standby near the entered minimum (U1), the commuter (U2).
LEFT: delivery of C1 to the builder; a reading of the raw April runs; U1 and U2 by probe; the 11 checks read and tried without their fix, and whether any has a home with an unknown sun; the homes not walked.
