INCOMPLETE
# R13-CALENDAR-AND-SMALL, second reader, head e177f0088789 (base 33fe6194ce6a)

## Findings, by weight
1. BLOCKING. Proven by probes against real Home Assistant 2025.6.0 and 2026.12.4. Not on main (new file). A note to the builder was started; its delivery is not confirmed.
   Who: a home that turned the calendar on, once the plan reaches the night the clocks go back and holds a slot that starts in the first 02 hour and ends in the second at an earlier minute, such as a short hot water slot.
   Raises: 02:45+02:00 to 02:00+01:00, 02:45 to 02:15, 02:30 to 02:15. Passes: 02:30 to 02:30, 02:30 to 02:45, 02:00 to 03:00.
   Line: calendar.py `_events` builds one CalendarEvent per slot ahead; Home Assistant converts to local time and compares by the wall clock.
   What happens: `event` and `state` raise HomeAssistantError, and `async_get_events` raises for the whole window asked for, other events included. On 2025.6.0 the raise leaves `async_update_listeners`, so an entity registered after the calendar is not updated; 2026.12.4 fences each listener, and only the calendar stands still.
   By reading only: where a reading came or went, `_publish_uncycled` ahead of the solve is not wrapped (coordinator.py, `solve_gate.reads_ahead`), so without the fence that cycle would fail before its solve and its write.
   What should: such a slot never raises, and the other events stay. The test stub's CalendarEvent does not validate, so the group's tests cannot see it.
2. The calendar does not ask whether the plan is in force. By reading.
   Who: a home with the calendar on that selects Off or Comfort, or whose solves fail.
   Line: calendar.py `_slots` reads `space_plan` and `dhw_plan` as published; coordinator.py publishes the last solve's result whatever the mode is.
   What happens: the last plan's slots stay as events, and the calendar reads "on" during one, while the pump is off. The plan sensors on main have the same fault. R13-SEAM-ENTITIES (wip 7318f3cec6b2) closes it there with the gate PLAN_IN_FORCE in entity.py and does not know the calendar, so with both landed the calendar alone would keep showing an old plan.
   What should: the calendar takes the same gate, in whichever group lands second.
3. plan:plan-sensor-size is not closed for the sensor it names. By reading; not measured.
   The item is the slow state update of the space heating plan. Only the hot water plan lost `setup_topology` and `sensor_advisor`; the space plan publishes the same attributes from the same calls as on main. The plan's survey says that if size needs more, it joins nzone-publish; no measurement that settles this was found.
4. Low. Home Assistant's own "Calendar" page in the sidebar. Setting up its calendar component registers the page, shown by default, with no calendar entity present: proven by a probe on both versions. default_config does not load that component in either version. That forwarding the platform sets the component up in every home is not yet checked.
5. Low, by reading. A fuse what-if cut short by Home Assistant's stop would be logged as a warning by fuse_advisor.py (`log_held`), where `async_simulate` stays silent on purpose.

## Followed and found right, by reading
- The copied state carries every field its readers take; the price tiles pin the same snapshot, so they are healed too.
- A failed fuse what-if is logged, once while it lasts; an exception in that step is logged as well.
- The forecast guard stands before the unit conversion; the unconverted route has its own check.
- The window logic of the calendar, and no hot water events in a home without hot water.
- The card reads `setup_topology` and `sensor_advisor` from the space plan only, so their removal from the hot water plan takes nothing from it.
- The README's old heading anchor is linked from dated audit records only.

## Suspicion, not settled
- A house load above the smaller fuse gives a cap of 0.0 kW: whether the what-if then answers an error instead of "does not fit".

Left: the plan sensor's measured size and time, readers of `savings_months`, other recorded lists, sibling feeds with a row that is no mapping, the order of the two groups in finding 2, the suspicion above, and the walk of eight homes.
