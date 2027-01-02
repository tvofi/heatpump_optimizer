INCOMPLETE

# c-notices: second reader from the home's side, group R13-SEAM-NOTICES

Written 2027-01-02T01:48Z. Read by lines at 123b499378, the production changes from there to 52fecf952d too; probed at 52fecf952d, the newest head at 01:43Z, and at 54921e2a649e, against the merge base 33fe6194ce. The first reviewer's N1 to N12 are not repeated; the repair of N10 to N12 was read, not run.

## Findings, by weight

H1, blocking unless recorded as owed. D1-s2-74 and the roster's two carries on the plan's age: an old plan still reads as not stale after the clock is set back.
- Who: a home whose clock is set back and whose solves then keep failing. Rare: while solves work, the next one stamps the plan anew.
- Line: coordinator.py `_plan_is_stale`, `return age is not None and limit is not None and age > limit`. `_plan_age_minutes` now answers None for a stamp ahead of the clock, and None means "not stale" here.
- What happens: the arbiter, the hand-back, the plan_stale event and the binary sensor go on with the old plan for the whole step, as before the change. Only the shown age went from 0.0 to unknown.
- Proven by p_clock.py beside this file (stub Home Assistant, frozen clock, asked every 30 minutes). Called stale after, in real minutes: set back 0 h (null control) 120, 1 h 180, 3 h 300, 12 h 840. The same four figures at the merge base and at both probed heads.
- The test does not see it: `_sf_ages` in tests/features_surface.py reads `_plan_age_minutes`, never `_plan_is_stale`.
- Should: count from now once the stamp is ahead, as this branch does for the weather, so the limit runs out after the limit and not after the limit plus the step; and a test on `_plan_is_stale` with the clock set back.
- The line is unchanged at 52fecf952d. The note with this is not in the builder's inbox: this file is the only place that says it.

H7, fault the rework after 123b499378 brings in, D10-s2-71 on the first day after the update. A restart before the first whole cycle leaves false notices up.
- Who: a home with two entries, or with one such notice v12.0.0 had left up wrongly, that restarts again before the first whole cycle after the update has ended. That takes at least one solve, and as long as the reads fail there is no whole cycle.
- Line: issues.py `settle` takes an adopted notice down only where `handed` knows it, and `_HANDED` lives in memory. After the restart `adopt` passes over the id, which now carries the entry, and `clear_unraised` passes over a persistent one.
- What happens: `accuracy_drift`, `cop_degradation` and `freq_watchdog` stay up for an entry whose own stores do not bear them out, until that entry's own watch has tripped and ended; for `freq_watchdog` setting the control back to observe does not help either, since that clear asks for the latch.
- Proven by p_restart.py beside this file (two starts, three persistent notices of v12.0.0, no latch standing). Left up after one restart: none at 123b499378, all three at 54921e2a649e and at 52fecf952d. Without the restart (null control): none at all three. For `accuracy_drift` at 123b499378 the probe repeats the clear of `_async_load_snapshots`, it does not run it.
- Should: ask the latch whether or not the notice was handed over in this run, as 123b499378 did at every start; and a test with a restart between `adopt` and the first whole cycle.

H2, open carry, unbuilt; one of six proven. The windows the roster names as one-sided in elapsed time still are: snapshots.py `due`, supply_hold.py `return_heating`, `floor_return_silence` (moved to issues.py by this branch, its rule unchanged), power_guard.py `throttled`, whatif.py `limited_answer`, pump_arbiter.py `hold`. No word on them found in the builder's STATE.md or messages.
- The one a home can feel is the peak guard. `throttled` is true while the clock is behind the last meter event, so `_on_power_event` returns before `GuardState.update`, the only call in coordinator.py that changes the guard. Who: a home with the peak guard and a house meter whose clock is set back while the guard holds the pump back.
- Proven by p_home.py beside this file, the fuse size and the floor check answered by stubs: the guard holds, then the tank is under its floor and the house draws 1 kW, one meter event a minute. Let go after, in real minutes: clock not set back (null control) 1, set back 1 h 61, 3 h 181. The same at the merge base and both heads. `update` promises release at once under a floor.

H3, small fault this branch brings in. notifier.py `_manual` (D17-s3-74) answers None for an absent key, and the key is absent whenever no override is in force, so an announced release is no longer forgotten when its override ends. It is known by the override's end time alone.
- Who: a person who sets an override with a typed end time, takes it back, and sets another with the same end, whose first payload already has released steps. That release is not announced. The default end, 20 hours from now, does not repeat.
- Proven by p_home.py: the merge base announces 2 of 2 releases, both heads 1 of 2; with another end time (null control) 2 of 2 at all three.

H4, note. `_dhw_view` empties hold hours, windows and next window for a house without hot water (D12-s1-71) but still publishes `dhw_in_demand_window`: with hot water off it is true from 6 to 8 and from 17 to 21 o'clock, as with hot water on, beside empty windows (p_home.py, both heads). PredictiveInsightSensor, which every house has, lists it as an attribute from `predictive_info` (not read: that `_dhw_view` fills it); the two others that list it are gated on hot water.

H5, note, by lines. After going back to an earlier version the persistent notices stay up: their ids now carry the entry, and the earlier `clear_issue` deletes only the bare id.

H6, suspicion. A notice raised again after `issues.release` counts as raised by the running load, so the next load's `clear_unraised` passes it over: p_restart.py shows it still up, and taken down when it was raised before the unload (null control). Not shown: that a write in flight at an unload gets there.

## Followed and found right, by lines
- D12-s2-78: `setpoint_check._dhw` asks for hot water before it offers the write.
- D12-s1-71: `legionella_cycle_active` asks for hot water, all its readers read. A house with hot water off now runs `_close_disabled` each cycle; `_drive_switch(False)` turns off only switches the optimizer turned on, so the pump's own programme is left alone.
- D10-s2-01: `withdraw` takes every notice whose id holds the entry, a store's too. D10-s2-71: one id per entry; both fix flows find their entry from the notice's data.
- D10-s2-02: disinfection or hot water switched off clears the two attempt notices at once, overdue and mode-blocked at the first whole cycle; the efficiency watch is emptied where no COP is measured.
- D10-s2-72: an unload only marks; `clear_unraised` runs at the end of a whole cycle, and for a disabled entry at its unload.
- D1-s2-74, disinfection: None does not silence the cycle more than 0 did. `async_observe` sets the last cycle and the attempt to now when they are ahead; only `counted_from` is not bounded in a running load, and there the merge base placed no cycle either. Weather: counts from now at the next failed fetch.
- D17-s1-04: a booster edge during the start cannot save defaults over what was learned. The save waits for the read before it builds its payload, and the load is started before the booster is watched.
- D7-s4-74: setpoint_check imports neither homeassistant nor issues and names no hass.
- The rework to 52fecf952d: the judgement of adopted disinfection notices, the ignored write's notice and the first plan's notice moved to their owners with the same rule; `settle` alone changed one (H7).

Left: for none of the ten findings was it tried whether its test fails without the fix; of the walk of eight homes only three things were run, the restart on the first day after v12.0.0, the clock set back and a person's own change for the override, and no missing sensor; unread are the two-zone and n-zone houses, days of 23 and 25 hours, the roster's four findings without a text and the translations; five of H2's six windows and H6's path have no probe; no note with H1 or H7 has reached the builder.
