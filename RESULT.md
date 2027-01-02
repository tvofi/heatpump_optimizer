INCOMPLETE
# R13-CALENDAR-AND-SMALL, second reader, head e177f0088789 (base 33fe6194ce6a)

## Findings
1. BLOCKING, proven by a probe against real Home Assistant 2025.6.0 and 2026.12.4; not on main (new file); sent to the builder.
   Who: a home that has turned the calendar on, when the plan reaches the night the clocks go back, with a slot that starts in the first 02 hour and ends in the second at an earlier minute (02:45+02:00 to 02:15+01:00; a short hot water slot).
   Line: calendar.py `_events`: one CalendarEvent per slot ahead; Home Assistant checks the duration on the wall clock and raises HomeAssistantError.
   What happens: `event`, `state` and the calendar page's request raise for as long as that slot is ahead. On 2025.6.0 the publish stops there and entities registered after the calendar keep their old state.
   What should: the slot is shown with an end Home Assistant accepts, the other events stay.
2. Being weighed: forwarding the calendar platform gives every home Home Assistant's own "Calendar" page in the sidebar, although the entity is off (proven by a probe of calendar.async_setup; default_config does not load it).

## Unread
The plan sensor's size, Off and blocked modes, the siblings: in progress.
