INCOMPLETE
# R13-CALENDAR-AND-SMALL, second reader, head e177f0088789 (base 33fe6194ce6a)

## Findings, by weight
1. BLOCKING. Proven by probes against real Home Assistant 2025.6.0 and 2026.12.4, same outcome on both. Not on main (new file). The builder has the note.
   Who: a home that turned the calendar on, once the plan holds a slot that crosses the hour the clocks go back and has less than an hour left, such as a short hot water slot.
   Walked in quarter steps through two days: with 45 min of hot water over the turn (Stockholm) `state` raises from the moment the plan holds the slot until 02:45 that night, and every read of the calendar page in that time fails; 30 min in New York, the same. A 3 h heating slot that ends 30 min after the turn raises for the last quarter before it, because each replan cuts the running slot at the present step.
   Line: calendar.py `_events` builds one CalendarEvent per slot ahead; Home Assistant converts to local time and compares by the wall clock, so UTC times do not help.
   What happens: `event` and `state` raise HomeAssistantError, and `async_get_events` raises for the whole window asked for, other events included. On 2025.6.0 the raise leaves `async_update_listeners`, so an entity registered after the calendar is not updated; 2026.12.4 fences each listener, and only the calendar stands still.
   By reading only: where a reading came or went, `_publish_uncycled` ahead of the solve is not wrapped (coordinator.py, `solve_gate.reads_ahead`), so without the fence that cycle would fail before its solve and its write.
   What should: such a slot never raises, and the other events stay. The test stub's CalendarEvent does not validate, so the group's tests cannot see it.
   Lesser, same cause: with exactly an hour left at 02:30+02:00 the calendar reads "off" while the slot runs.
2. The calendar does not ask whether the plan is in force. By reading.
   Who: a home with the calendar on that selects Off or Comfort, or whose solves fail.
   Line: calendar.py `_slots` reads `space_plan` and `dhw_plan` as published. The last solve's result is written only by `commit` in solve_pipeline.py, and neither a mode change nor a failed solve clears it.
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
- D9-s2-71: `savings_months` is no longer recorded, with a test. Its readers in the package, notifier.py and the card, read it live. The survey's class guard, a base that refuses a list attribute neither listed nor declared recorded, is not built here; other recorded lists look short by name (`evidence`, `cheaper_windows`, `defrost_buckets`), sizes not measured.

## Also followed and found right
- Probe, both versions, calendar only: a winter day, the night the clocks go forward, a house without hot water, a restart for an hour in a running slot, a plan left standing and a zone without clock changes give no raise and the right on and off against the plan.
- By reading: the copied state carries every field its readers take; an exception in the fuse step is logged, a failed answer once while it lasts; a cap of 0.0 kW is applied by presence and not lost; the card reads `setup_topology` and `sensor_advisor` from the space plan only; the README's old heading anchor is linked from dated audit records only.

Left: the space plan's real size and time, sibling feeds with a row that is no mapping (price_model.py), the order of the two groups in finding 2, whether the solver answers under a cap of 0.0 kW, and homes with several zones or tanks, which the walk of the calendar does not tell apart.
