Design review: revise 068cc75d491c7c1e72d64012d79b1b36d8517c75 architecture-unsound

Base d162a52a6a, plan c789cdac7b, predecessor 0cae677e80 plus spike/sketch.patch. Own scripts and their output: rv/. Real core: Home Assistant 2026.12.4.
The one table, the two pure modules and the send path are sound. Four points need a rule in the note; each is small.

## Revise
1. design.md "Owners" (what was told) and "Failing tests" ("a restart repeats nothing"): the design cannot do this. `Outbox.sync` forgets every told id that is not up at that moment. After a restart a notice that is not persistent is inactive in the registry until its check raises it again; most notices are of this kind, and `floor_return_silent` comes back after 60 minutes at the earliest. Measured (rv/restart.txt): a pump fault and a plan under the floor are told again at each of two restarts; null, all up before the first sync: nothing told. The registry listener makes it more frequent, as any notice raised early starts a sync.
   `house_cold` has the same fault: only the 48 h of floors is stored. A 16 C house loses its notice at the first cycle after a restart, gets it back 4.2 h later and is told twice.
   Wanted: who decides that an occurrence has ended after a start (for example: a told id is kept until its check has judged once in this run), and `standing` and `since` of the cold watch stored beside the floors.
   Carry: R13-MESSAGE-PATH
2. design.md "`due`": "of the rest one a group" holds for as long as the first notice stands, so a lasting lesser notice silences its group. Measured (rv/rule.txt), never told: a stale input in a house without a room sensor, because `cold_unwatched` stands in `sensors`; a second dead sensor beside a first; `plan_stale` beside `accuracy_drift`; a tank under its floor beside any `dhw_` notice. Null, another group: told. The morning answer does not hold them either, as they were never marked told. Today's blueprint sends each stale input and the stale plan, so this removes messages a home gets now, and most of all in the house without a room sensor. No finding asks for it.
   Wanted: one a group per sending, not per standing, or the silence only where the row above explains the one below (`house_cold` over the predicted cold); and a test per group.
   Carry: R13-MESSAGE-PATH
3. design.md "What a home sees on updating": "nothing is announced at the first start" fails when the first sync comes before the first payload, which the registry listener allows. That sync uses up the adoption, and last month's receipt is then told as news (rv/restart.txt, line 2; null, line 1). `Notifier.handle` guards this today by waiting for a payload with `insight`. A plan notice that stood before the update and returns with the first solve is told as new in the same way.
   Wanted: no sync before the first payload, adoption until the first solved cycle, and a test with the store an older version wrote (`sent` without `told`).
   Carry: R13-MESSAGE-PATH
4. design.md "The cold alarm": the rule as written is not the rule that was measured, and the healthy year has a gap.
   a. The table says the clock "stands" in Off windows. Sketch and simulation set it back to zero. Both, 100 houses, 150 winter days (rv/sim.txt):
      | Off window | healthy, back to zero | healthy, paused | dead pump found, back to zero |
      |---|---|---|---|
      | 8 h in 24 | 81 alarms | 245 | 92 of 100 (all 100 alarmed at some time) |
      | 2 h in 6 | 0 | 349 | 0 of 100 |
      | 1 h in 4 | 0 | 226 | 0 of 100 |
      Back to zero is the better one, but with 4 h or less between windows the alarm never comes and nobody is told. Nothing limits the number of windows.
      Wanted: the rule in the right words, and that house in the table of houses, with `cold_unwatched` or a reason why not.
   b. The plan asks that a healthy year gives no cold alarm. `away` is tried only from 16 to 20 C. Ten days at 15 and back to 21, heat starting at the return (away by presence, no return time), pump just enough at -15 C: 21 of 100 healthy houses alarm, 18 of them among the 20 heavy slabs; 52 to 56 h after the return in the note's own `step` (rv/away_scalar.txt). From 16 to 20: 2 of 100. Null, no absence: 1 of 100, and 0 with a larger pump. Keeping the old floor until the room is back gave 0 of 20 against 4 of 20.
      Wanted: that arm in years.py, and a rule or a stated cost.
   Carry: R13-MESSAGE-PATH

## Decisions, routed
The note does not name its four open questions; only the design's record does. They belong in the note, and need a ruling before a fixer starts.
- decision: owner. May a predicted cold wait for the morning? It is sent at night today. Point 1 matters here: an urgent notice is repeated at night after a restart.
  Carry: R13-MESSAGE-PATH
- decision: owner. 2 K and 4 h; three notices leave Repairs; settings and offers stay off the phone.
  Carry: R13-MESSAGE-PATH

## Notes for the fixer
- One bad low reading, more than 4 h without readings, a second bad reading: the alarm comes at once in a 21 C house (rv/rule.txt). `since` should need readings through the 4 h.
  Carry: R13-MESSAGE-PATH
- With two entries the morning message joins both under the first one's name.
  Carry: R13-MESSAGE-PATH
- `set_issue` in the sketch writes the log line at every call, not when the cause begins.
  Carry: R13-MESSAGE-PATH
- The predecessor has moved to 2c5945a0f7; read its final form first.
  Carry: R13-MESSAGE-PATH

Holds: 91 texts, 6/82/3 by urgency. My dead pump without windows: found in 100 of 100, median 10.9 h. `setback_floor_c` lowers the payload's minimum while away. Not run: the suite, the archscore, the blueprint, a phone.
