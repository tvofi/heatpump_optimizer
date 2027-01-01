Design review: approve da1a06c1d66ee35b68e4dd7be99b24b18b2a7dfb

Delta from b40ec0032e. Both points of the second review are settled, by own runs: the sketch on the predecessor at bc327d250f merged with the floor's repair at 5400e96b6f. Scripts and output: rv/.

## 1. A message due at a start: settled, on 2026.12.0 and 2025.6.0 (rv/start_order.out)
The whole integration, started by Home Assistant itself; the sketch's own 60 s.
- Control, the second round's rule: fired before the start, marked told, never on the phone. With the rule: on the phone once, with 1 and with 50 automations.
- Automations loaded 30 s after the start: on the phone.
- Ended 30 s after the start: nothing marked told; the next start tells it, once.
- The entry's first set-up refused, so that it is set up after the start and tells at once: on all of 200 phones.
- Reloaded: nothing again. Stopped while it starts: nothing marked told.

## 2. Healthy houses and the dead pump: settled (rv/floors2.out, two other winters, 100 houses each)
- Healthy, 0 alarms: two weeks of dates at 16, dates inside a trip at 15, dates at 18, a list of three zones with weekday absences, a list of two with two weeks of dates; every weekend at 16 (one winter run).
- A dead pump is found in 100 of 100 in every arm run.
- A live coordinator with a room list over two zones and a room in none (rv/rooms_live.py, 2026.12.0): reading 17.7 beside floor 17.3; the floor follows when a room falls silent; no reading under the quorum.

## The costs, and whether a person is served
- First zone at 22: 1 and 2 of 100 here. With a pump that has power to spare: 0. The houses that alarm are more than 2 K under what was asked for over 4 h, with a pump too small for it: a true message.
- Night offset of 3 K: 5 and 7 of 100; at 1 and 2 K none; with power to spare none. Small and named.
- Dead pump on the first holiday date: median 23 to 27 h. Served: the room is then near 14 °C, and nobody at home would have noticed. The longest is more than the 162 h named, see the first note.

## Notes for the fixer
- Longest delay on the first date: 199 h with dates inside a trip, 189 h with a room list, 178 h with two weeks. Correct the figure. A rule that does better, tried in rv/better.py: an older, lower floor stops excusing once the new one has stood for 24 h and the room gained less than 0.2 K in them. Three dates at 16: longest 152 -> 100 h, still no false alarm, nor after ten days away. With 12 h: 88 h, but 11 of 100 alarm after away, so not 12. Healthy weekday absences not tried.
  Carry: R13-MESSAGE-PATH
- An automation that loads later than 60 s is still missed (90 s: marked told, never on the phone), and so, read and not run, is a push that fails while the router starts after the same power cut. `house_cold` stands in Repairs. Telling a `house_cold` that still stands again, for instance once a day, would close both.
  Carry: R13-MESSAGE-PATH
- With the mold guard on and a lowered floor, the floor moves with the outdoor reading: up to 72 floors kept, and the store written in 555 of 1440 cycles (rv/mold_floors.py). Round the floor, for instance to 0.5 K.
  Carry: R13-MESSAGE-PATH
- R13-SEAM-NOTICES still fits. At its newest head, 923853e9d1, the sketch applies without a conflict, and `set_issue`, `notice_id` and the registry ids it builds on are as the note reads them; `_STANDING` is now one dict per entry, which the sketch does not touch. At bc327d250f the start runs above and `restarts.py` as designed give the note's results. `issues.standing` has the name of local variables in `create_issue` and `release`: choose another.
  Carry: R13-MESSAGE-PATH

Not run: the suite, the archscore, a phone; the live room list on 2025.6.0.
