Design done: da1a06c1d66ee35b68e4dd7be99b24b18b2a7dfb

R13-MESSAGE-PATH, third round, on b40ec0032e. The note: dev/audit/rounds/round13/DESIGN/r13-message-path/design.md. Runs on the predecessor (35f79af358) merged with the floor's repair (7d5c8ecada) and spike/sketch.patch.

1. Restart. Rule: the first sync 60 s after Home Assistant's started event, at once where it already runs; nothing fired and nothing marked told before. spike/start.py and start.out: the whole integration in a real core, set up by its own bootstrap, 2026.12.0 and 2025.6.0.
   - Room 15, floor 20, cold 2 h, down 2.5 h. Before: fired before the start, marked told, never on the phone. After: on the phone, both versions; a look notice of the set-up too.
   - Reload, already told: nothing again. Entry set up while it runs, not told: told at once.
   - A start task that never ends: told. Stopped while it starts: nothing marked told, and the next start tells.
   - Why 60 s: at the event itself, 2025.6.0 loses the message when the listener is older than the automation's; 2026.12.0 does not.
2. Floor. Rule: away.delivered_floors_c through the coordinator's comfort_floors_c, the first zone's beside the indoor sensor; a room list's mean beside its rooms' mean floor. spike/floors.py and floors.out, 100 healthy houses, alarming with the payload's floor -> with the rule:
   - three holiday dates at 16: 80 -> 1; away at 15: 1 -> 1; weekday absences at 16: 0 -> 0; absences and dates: 68 -> 0
   - first zone at 16.5: 100 -> 0, with dates and with away too; first zone at 22: 1 -> 4, where the pump cannot hold 22
   - room list over zones at 21 and 12: 100 -> 0
   - dead pump found in 100 of 100 in every arm; median 10 to 20 h, longest 124 h; on the first holiday date median 25 h, longest 162 h (173 h with the room list)
   - night offset of 3 K: 9 of 100 alarm, stated as a cost.
3. Both notes are in "For the fixer", one line each, with the review's figures.
Null controls: the five old events unchanged (764, same hash); restarts.py gives the same output as in the second round.

Not run: the suite, the archscore on the new sketch, a phone; the room list's mean on a live coordinator (the rule was run on the houses).
