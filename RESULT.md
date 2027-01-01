Design review: revise 49ce89f2dc18dd8a2fe29e6e0269b36125617d59 architecture-unsound

Base d162a52a6a plus spike/prototype.patch; plan c789cdac7b. Own script: rv/attack.py, output attack.txt; the note's measure.py run again: measure_rerun.txt.
The fixed ring, the owners of each column and the sizes are sound. Four points to settle; each fix is small.

## Revise
1. design.md section 5 and section 7: "goes into no ... debug bundle" is false as designed. `debugger.store_keys` (debugger.py:135) takes every name in `store_schema.DOMAINS`, and the bundle carries each of those documents whole (`"stores"`, debugger.py:1026), inside the diagnostics download. The design adds `day_record` to `DOMAINS`. Shown: `store_keys` names it. So a home that collects debug data would hand over two weeks of running and hot-water times, which the note calls a sign of when someone is home. The planned test looks for the name in the diagnostics document; with no collector running it passes.
   Wanted: the rule and its one place (left out of the bundle like the debug ring itself, while the store check still judges it), and a test with the collector on.
   Carry: R13-DAY-RECORD
2. design.md section 2 rule 1 and section 3 row "clock an hour behind ... all 192 rows kept": the rule does not hold once two cycles run on the wrong clock. `note_settled` is called for any settled interval, priced or not, so "a price covering now" is checked nowhere, and two cycles on one wrong clock do make an interval. The note's harness tries a single wrong reading only.
   | clock, two cycles at 30 min | rows before | while wrong | after three right cycles |
   |---|---|---|---|
   | 400 days ahead, price known or not | 192 | 2 | 4 |
   | 400 days behind, price known or not | 192 | 2 | 4 |
   | 6 h behind | 192 | 172 | 176 |
   | null: right clock; one wrong cycle | 192 | 196; 192 | 202; 196 |
   A computer without a battery clock that starts after a power cut before its network does this, and the next save makes it final. (My cycles skip the solve; Off, Comfort and boost need none.)
   Wanted: a rule that keeps the old rows through any number of wrong cycles, or the loss stated as accepted; the table row measured with two cycles.
   Carry: R13-DAY-RECORD
3. design.md section 2, the calls: a fault inside the record reaches what it only listens to. `note_settled` runs in `_accumulate_energy` after the kWh totals and before the cost lines, and `note_action` runs in `adopt_action`, both unguarded.
   - One fault in `note_settled`: 0.95 kWh booked, cost 0, `_record_accuracy` raises and the next prediction is not opened. The next cycle counts the interval again: 6.65 kWh over three hours instead of 5.70 (null 5.70).
   - One fault in `note_action`: `adopt_action` raises, so the action's other callers fail with it.
   The note says the record is for looking and that no total changes.
   Wanted: the record takes its facts behind one guard of its own, or after the ledger is done; a test that raises inside it and finds totals, cost and action unchanged.
   Carry: R13-DAY-RECORD
4. design.md section 4, last row, and the carry to R13-LOOK-BACK ("not known" for an empty cell): temperatures are written only in the last quarter of an interval. At the default 30 minutes every second cell is empty with all sensors working; the note's own output has it ("temps 96" of 192) and the text does not.
   | interval, min | 10 | 15 | 30 | 60 | 120 |
   |---|---|---|---|---|---|
   | quarters with a room, outdoor and tank value, of 192 | 192 | 192 | 96 | 48 | 24 |
   A page that follows the carry would say "not known" every other quarter in an ordinary house. It also breaks the sense of "an absent or stale sensor leaves the cell empty".
   Wanted: one rule for a working sensor between two readings (repeat it over the interval, or mark the cell as not read), in the note and in the carry.
   Carry: R13-DAY-RECORD

## Decisions, routed
- decision: owner. No switch to turn the record off; the file stays at a reset and after the integration is removed. Both are in the design's record, not in the note as open. Put them with point 1 corrected, since the answer rests on where the data can go.
  Carry: R13-DAY-RECORD
- decision: orchestrator. The roster has no `after` edge, but the note wants coordinator.py after R13-CALENDAR-AND-SMALL and ledger.py in turn with R13-HONEST-SAVING, and it edits ledger.py, room_history.py and __init__.py beyond the roster's files.
  Carry: R13-DAY-RECORD

## Notes for the fixer
- Rule 3 fails when a cycle falls inside the quarter: `Held.until` cuts the stretch, and `longest` compares pieces. An action held 9 minutes, cut at 4, loses to one held 6. Sum per action.
  Carry: R13-DAY-RECORD
- After a start in the middle of a quarter, `on` and the energy cover part of it and read like a whole quarter. Say so to the page.
  Carry: R13-LOOK-BACK

Holds: kWh within 0.0001 and cost within 0.0002 of the totals in all 30 runs, null control equal, file 64 KB, about 2 bytes a cycle, a missing price leaves one cost cell empty. Not run: the suite, the archscore, the patch beside honest-saving, a real core.
