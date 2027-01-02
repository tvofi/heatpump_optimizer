INCOMPLETE

# c-notices: second reader from the home's side, group R13-SEAM-NOTICES

Pushed 2027-01-02T01:37Z, stopped early. Read by lines at 123b499378 unless said; probed at 54921e2a649e against the merge base 33fe6194ce. The first reviewer's N1 to N12 are not repeated; the repair of N10 to N12 was read, not run.

## Findings, by weight

H1, blocking unless recorded as owed. D1-s2-74 and the roster's two carries on the plan's age: an old plan still reads as not stale after the clock is set back.
- Who: a home whose clock is set back and whose solves then keep failing. Rare: while solves work, the next one stamps the plan anew.
- Line: coordinator.py `_plan_is_stale`, `return age is not None and limit is not None and age > limit`. `_plan_age_minutes` now answers None for a stamp ahead of the clock, and None means "not stale" here.
- What happens: the arbiter, the hand-back, the plan_stale event and the binary sensor go on with the old plan for the whole step, as before the change. Only the shown age went from 0.0 to unknown.
- Proven by p_clock.py beside this file (stub Home Assistant, frozen clock, asked every 30 minutes). Called stale after, in real minutes: set back 0 h (null control) 120, 1 h 180, 3 h 300, 12 h 840. The same four figures at the merge base and at the probed head.
- The test does not see it: `_sf_ages` in tests/features_surface.py reads `_plan_age_minutes`, never `_plan_is_stale`.
- Should: count from now once the stamp is ahead, as this branch does for the weather, so the limit runs out after the limit and not after the limit plus the step; and a test on `_plan_is_stale` with the clock set back.
- The line is unchanged at e9c0e5c6346c, the newest head at this push. The note with this is not in the builder's inbox: this file is the only place that says it.

H2, open carry, unbuilt. The windows the roster names as one-sided in elapsed time still are: snapshots.py `due`, supply_hold.py `return_heating`, `floor_return_silence` (moved to issues.py by this branch, its rule unchanged), power_guard.py `throttled`, whatif.py `limited_answer`, pump_arbiter.py `hold`. No word on them found in the builder's STATE.md or messages.
- The one a home can feel, by lines, no probe: `throttled` is true while the clock is behind the last meter event, so `_on_power_event` returns before `GuardState.update`, the only call in coordinator.py that changes the guard. A suppression standing when the clock is set back then stands for the whole step, also when the tank or a room falls under its floor, where `update` promises release at once. This branch touches neither place.

H3, note, by lines. notifier.py `_manual` (D17-s3-74) answers None for an absent key, and the key is absent whenever no override is in force, so an announced release is no longer forgotten when its override ends. It is known by the override's end time: a second override with the same typed end time, whose first payload already has released steps, is not announced; before the change it was. The default end, 20 hours from now, does not repeat. Not checked: the end time the card sends.

H4, suspicion. `_dhw_view` empties hold hours, windows and next window for a house without hot water (D12-s1-71) but still publishes `dhw_in_demand_window`. Not read: what `_dhw_effective_windows` gives in such a house.

H5, note, by lines. After going back to an earlier version the persistent notices stay up: their ids now carry the entry, and the earlier `clear_issue` deletes only the bare id.

H6, suspicion, not followed. A write in flight at an unload that raises its notice after `issues.release` counts as raised by the running load, so the next load's `clear_unraised` passes it over.

## Followed and found right, by lines
- D12-s2-78: `setpoint_check._dhw` asks for hot water before it offers the write.
- D12-s1-71: `legionella_cycle_active` asks for hot water, all its readers read. A house with hot water off now runs `_close_disabled` each cycle; `_drive_switch(False)` turns off only switches the optimizer turned on, so the pump's own programme is left alone.
- D10-s2-01: `withdraw` takes every notice whose id holds the entry, a store's too. D10-s2-71: one id per entry; both fix flows find their entry from the notice's data.
- D10-s2-02: disinfection or hot water switched off clears the two attempt notices at once, overdue and mode-blocked at the first whole cycle; the efficiency watch is emptied where no COP is measured.
- D10-s2-72: an unload only marks; `clear_unraised` runs at the end of a whole cycle, and for a disabled entry at its unload.
- D1-s2-74, disinfection: None does not silence the cycle more than 0 did. `async_observe` sets the last cycle and the attempt to now when they are ahead; only `counted_from` is not bounded in a running load, and there the merge base placed no cycle either. Weather: counts from now at the next failed fetch.
- D17-s1-04: a booster edge during the start cannot save defaults over what was learned. The save waits for the read before it builds its payload, and the load is started before the booster is watched.
- D7-s4-74: setpoint_check imports neither homeassistant nor issues and names no hass.

Left: for none of the ten findings was it tried whether its test fails without the fix; the walk of eight homes (restart, missing sensor, own change, first day after v12.0.0) was not run; unread are the two-zone and n-zone houses, days of 23 and 25 hours, the roster's four findings without a text, the translations, and the commits after 123b499378 but for the load order and the plan's age; H2's peak guard, H3, H4 and H6 need a probe.
