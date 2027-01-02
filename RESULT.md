INCOMPLETE
# R13-CALENDAR-AND-SMALL, second reader, head e177f0088789 (base 33fe6194ce6a)

## Findings, by weight
1. BLOCKING. Proven by probes against real Home Assistant 2025.6.0 and 2026.12.4. Not on main (new file). The builder has the note.
   Who: a home that turned the calendar on, once the plan reaches the night the clocks go back and holds a slot that crosses the turn and lasts less than an hour, such as a short hot water slot.
   Raises: 02:45+02:00 to 02:00+01:00, 02:45 to 02:15, 02:30 to 02:15. Passes: 02:30 to 02:30, 02:30 to 02:45, 02:00 to 03:00. By reading, a longer slot that ends within the hour after the turn joins them during the night, because each replan cuts the running slot at the present step.
   Line: calendar.py `_events` builds one CalendarEvent per slot ahead; Home Assistant converts to local time and compares by the wall clock, so UTC times do not help.
   What happens: `event` and `state` raise HomeAssistantError, and `async_get_events` raises for the whole window asked for, other events included. On 2025.6.0 the raise leaves `async_update_listeners`, so an entity registered after the calendar is not updated; 2026.12.4 fences each listener, and only the calendar stands still.
   By reading only: where a reading came or went, `_publish_uncycled` ahead of the solve is not wrapped (coordinator.py, `solve_gate.reads_ahead`), so without the fence that cycle would fail before its solve and its write.
   What should: such a slot never raises, and the other events stay. The test stub's CalendarEvent does not validate, so the group's tests cannot see it.
2. The calendar does not ask whether the plan is in force. By reading; I did not search every place that could drop the last result.
   Who: a home with the calendar on that selects Off or Comfort, or whose solves fail.
   Line: calendar.py `_slots` reads `space_plan` and `dhw_plan` as published; coordinator.py publishes the last solve's result, and the mode change does not clear it.
   What happens: the last plan's slots stay as events, and the calendar reads "on" during one, while the pump is off. The plan sensors on main have the same fault. R13-SEAM-ENTITIES (wip 7318f3cec6b2) closes it there with the gate PLAN_IN_FORCE in entity.py and does not know the calendar, so with both landed the calendar alone would keep showing an old plan.
   What should: the calendar takes the same gate, in whichever group lands second.
3. plan:plan-sensor-size is not closed for the sensor it names. The item is the slow state update of the space heating plan. Only the hot water plan lost `setup_topology` and `sensor_advisor`.
   Probe with the suite's fake coordinator: the space plan's attributes are 1113 bytes on main and 1113 at the head; the hot water plan goes from 1111 to 1065. The fake's setup drawing is a stub and no forecast rows were published, so a real home's size and time remain unmeasured.
   The plan's survey says that if size needs more, it joins nzone-publish: nothing found settles whether it does.
4. Low. A new "Calendar" page in the sidebar after the update, in every home that has no other calendar, although the entity is off from the start.
   Forwarding the platform sets up Home Assistant's calendar component (config_entries.py, read in both versions); that setup registers the page, shown by default, with no calendar entity present (probe, both versions); default_config does not load the component.
   README.md, docs/configuration.md, docs/architecture.md and RELEASE_NOTES.md say nothing of the page. What should: the release note tells where it comes from.
5. Low, by reading. A fuse what-if cut short by Home Assistant's stop is logged as a warning by fuse_advisor.py (`log_held`), where `async_simulate` stays silent on purpose (`_warn_unless_stopping`).

## The roster's items at this head, by reading; I did not run the group's tests
- idea:plan-calendar: built, off from the start; findings 1, 2 and 4 are open.
- plan:forecast-row-guard: closed by `_forecast_in_model_units`, which takes mappings only; its test would fail on main.
- plan:fuse-advisor-pickle: closed by the copied state in quiet_windows.py and the logged failure; its tests would fail on main. The price tiles pin the same snapshot and are healed too.
- plan:plan-sensor-size: closed for the hot water plan only, finding 3.
- D9-s2-71: `savings_months` is no longer recorded, with a test. Its readers in the package, notifier.py and the card, read it live. The survey's class guard, a base that refuses a list attribute neither listed nor declared recorded, is not built here.

## Also followed and found right, by reading
- The copied state carries every field its readers take. An exception in the fuse step is logged; a failed answer is logged once while it lasts.
- The window logic of the calendar, and no hot water events in a home without hot water.
- The card reads `setup_topology` and `sensor_advisor` from the space plan only, so the hot water plan's loss takes nothing from it.
- The README's old heading anchor is linked from dated audit records only.

Left: the walk of eight homes (only the night the clocks go back was walked), the plan sensor's real size and time, other recorded lists, sibling feeds with a row that is no mapping, the order of the two groups in finding 2, and whether a house load above the smaller fuse (a cap of 0.0 kW) gives an error instead of "does not fit".
