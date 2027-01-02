INCOMPLETE
# R13-LEARNER-LAWS, second reader from the home side, head 44c950a2109488c615dfe397ca6f7ce4d2599c3e
L1 to L9 of the first review are not repeated. Main means the merge base 4989674191b5 here; origin/main has since moved to 33fe6194ce, which I have not read. The four probes beside this file run from a checkout with PYTHONPATH=tests/hastub:custom_components:tests.

## Findings, heaviest first
**C1, BLOCKING: an unknown sun counts as dark, so a right model raises the drift alarm in the default home.** Not on main.
- Who: every home with no solar sensor and the shipped solar source (weather entity, const.py:85; the comment above it says most integrations publish no irradiance) that writes to the pump. Worst where the house loss learner is frozen (no power meter and no duty cycling, thermal_model.py:1709 learner_unmetered).
- Where: accuracy.py:314 settle_room asks "not is_sunlit_interval(state.solar_radiation)". coordinator.py:4310-4317 writes that field only with a solar sensor or Open-Meteo. Otherwise it stays 0.0, and a source that is lost reads 0.0 as well. thermal_model.py:1987 takes 0.0 and None as no sun. All 24 hours then count as dark, while the plan has no sun and the house gets it.
- What happens, proven by probe (c1_unseen_sun.py unseen 3 60 9 59 c: the real solver in a closed loop with the tree tracker and snapshot ring; the house is the planning model plus the sun; March, 59 N, clear, 60 min): 12-hour error per day -0.81 -0.48 -0.50 -0.52 -0.53 -0.55 -0.53 -0.57 -0.59 C, 1-hour error -0.06. The alarm comes at the first tick after day 7. auto_rollback_justified is true and rollback_target picks the snapshot from two weeks before (the probe places one judged in band in the ring), so every learner would be set back.
- Merge base, same run: -0.06 C every day, no alarm in 9 days.
- What should happen: an hour counts as dark only where the sun is known, or by the position of the sun from the configured place and clock. Otherwise the day says nothing. The drift alarm paragraph in docs/how-it-works.md promises dark hours only; that is untrue in this home.
- With the loss learner running (c2_unseen_sun.py) the loss scale bends and the alarm stays away in these runs. unseen 3 60 12 59 c learn: -0.84 on day 1, then -0.35 down to -0.09, scale 1.00 to 0.79. unseen 4 60 12 50 ccocc learn: clear days -1.64 on day 1, then -0.57 to -0.84; the streak reaches 4 of 5 twice, ended once by an overcast day and once by the end of the run; scale down to 0.71.
- **It reaches the home with the loss learner too.** Eight clear April days at 50 N (unseen 4 60 8 50 c learn), head: -1.64 -0.82 -0.71 -0.66 -0.60 -0.61 -0.59 -0.57 C, alarm after day 5, rollback to the snapshot of 3 April, while the scale bends to 0.71. Merge base, same run: -0.11 falling to -0.07, no alarm, the same scales. So five clear days in a row are enough in any home without a solar source.
- C1 is in the inbox of the builder since about 01:45Z.

**C2, BLOCKING: coming and going on workdays raises the drift alarm on a right model in a light house.**
- Who: a commuter whose away indicator is a person (docs/configuration.md:674), no return time given, in a house with half the default heat capacity (room 5, slab 2.5 kWh/K), in the dark season, or all year where the sun is unknown (C1).
- Where: leaving moves the solve to the away target at once (away.py, _setback_target and solve_bands). Nothing voids the promises filed before (void_pending is called at coordinator.py:4179 and 7192 only, neither for away), and away is no reason to refuse a room sample (learning_freeze.py:80, 159-160, off_plan at 203). _file_lead_predictions files promises while away as at any other time (it does not name away).
- What happens (probe c3_commuter.py work 1 10 59 o 0.5: real solver, right model, perfect forecast, away 08 to 17 Monday to Friday, January, 59 N, overcast): 12-hour error per day Sun nothing, Mon -0.15, Tue -0.61, Wed -0.64, Thu -0.61, Fri -0.67, Sat -0.59 C, 1-hour error 0.00 throughout. Alarm: Sun 17: ALARM; automatic rollback takes the snapshot of 2027-01-03T12:00:00+00:00. The sign fits promises filed while away: they expect the house to go on cooling and meet a warm evening.
- Compare: the default house in the same week reads -0.02 on Monday, then -0.16 to -0.17, no alarm. Not run: the same week at home as the null control, and the merge base in January. The merge base judges the one-step error, which is 0.00 here, so by reading it does not alarm.
- What should happen: a change of the away state voids the open room promises, as a change to a mode that does not solve already does.

## Sibling places, untouched and also on main
- S1, thermal_learning.py:988: the gate of the house loss learner takes an unknown sun as dark in the same way. Effect shown on the head by the two 12-day c2 runs: the learned scale falls to 0.79 and 0.71 in a house whose true scale is 1.00. That main has the same gate is by reading.
- S2, tariff.py:277 (PeakTracker): any change of month closes the month. A clock set back over midnight on the 1st closes the new, almost empty month on top of the billed peaks of the old one. This is D14-s1-75 in its month form. By reading; rare.
- S3, dhw_draws.py:74-83 (DrawStats.fold): any change of label or date closes the open occurrence, so a demand window over midnight is counted again when the clock flaps. By reading; very rare.

## Suspicion, followed up; does not block
- U1, draw_range.py:781 _idle_raise_kw: the idle raise is now capped at the entered minimum, 0.5 kW with none entered, so a stand at or above the cap reads as running. Probe c4_idle_cap.py (the learned standby is given to it, not learned): minimum 0.3 kW and standby 0.35 kW gives 0.35 on the head and 0 on the merge base; none entered and 0.6 kW gives 0.6 and 0. Only a home that commands the flow set-point can learn such a standby: is_idle_reading has no upper limit, is_plan_idle_reading refuses a reading near the minimum. The comment at the function names the trade. Not followed: whether space_served drops the stand before it is booked as heat.

## Followed and found right, all by reading
- Day change: the snapshot is taken before the day is judged and carries the last judged day; the health used is that of the closed day.
- Restart: clean_since starts empty, so 12 hours pass before a long promise counts; streak, silent days and judged value are stored.
- First day after v12.0.0: old snapshots carry no judged_c, so an alarm comes as a notice without a rollback; an old alarm stands until a judged day in band or 14 silent days.
- A mode that does not solve and an experiment void the open promises. One own change of the target spoils one day at most, and five are needed.
- Deferred draws are taught once, away or not. opens_day serves all four daily counters. The coupling sample is settled in the same cycle.
- wear.py and ledger.py key by month and duty_switch.py:250 takes the larger value, so none of the three has the fault of D14-s1-75.
- Names this branch changed or removed: no clash seen in the added lines of the other open round-13 branches.

## The 11 findings of the group
- The roster gives no open carry. I located the checks in tests/features_model.py, but have not read all bodies and have not taken a fix out to see one fail. So I call no finding closed.
- D15-s2-04 and D15-s2-05: the drift checks write night as solar_radiation 0.0 (17310) and sun as 51.0 (17332). None has a home whose sun is unknown, and their night is the very value an unknown sun has, so they cannot see C1. A check for C1 needs a home with no solar source at all.
- D7-s3-04: 16965-16989, 17436 (the builder calls it met only in part). D2-s2-77: 17001, 17450. D2-s4-79: 17014, 17022, 17033, 17466. D2-s4-04: 17075, 17089, 17483, 17501, 17509 and features_dhw.py:951. D2-s4-02: 17118-17154. D2-s4-73: 17168. D2-s4-75: 17199. D14-s1-75: 17206, 17233, 17247, 17261, 17529. D15-s2-04 and D15-s2-05: 17303-17389, 17524. D14-s1-72: 17424 and tests/replay.py --kernel-checks coupling.

## Homes
- Walked: the default home with and without the loss learner, and the commuter (probe); a restart, the first day after v12.0.0 and one own change of the target (reading).
- Not walked: a fixed-speed pump whose range is entered too wide, a tank with a 1 C sensor and daily draws, a buffer with 0.5 C steps or a throttling valve, two zones with one unheated, a home where nothing is written.
LEFT: C2 on the merge base and in the null week, and C2 as a note to the builder (only C1 was sent); the 11 checks read in full and tried without their fix; U1 past running_kw; the homes not walked.
