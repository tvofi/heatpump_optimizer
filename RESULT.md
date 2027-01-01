Design done: 068cc75d491c7c1e72d64012d79b1b36d8517c75

The note is dev/audit/rounds/round13/DESIGN/r13-message-path/design.md on design/r13-message-path, prototypes beside it in spike/.
Base d162a52a6a; predecessor read at 0cae677e80 (r13-notices-wip), which is not handed over yet: read its final diff again before the fixer starts.

Measured
- Cold alarm: 0 false alarms in 8 kinds of healthy year, 108 simulated houses each. A dead pump is found in 108 of 108, in the middle 8.7 hours after it stops, at 16.2 degrees. The houses are simulated with a stand-in for the plan; the tree has no recorded year.
- It does alarm in houses that cannot stay within 2 degrees of the minimum because of long nightly Off windows of their own (54 alarms in 108 house-years with 8 hours a night).
- The new blueprint ran in a real Home Assistant core (2026.12.4): urgent at once, the rest after quiet hours as one message. The phone and the action it asks were stand-ins.
- The five old events are the same 764, in the same order, with and without the sketch.
- Architecture score -0.0007; no structure metric above the predecessor's. The predecessor itself is 4 over class_excess_loc.
- Not run: the full test suite, a real phone, and the parts the sketch leaves out (texts, Off window, registry listener, the notice for a house without a sensor).

Outside the roster's file list: a new module messages.py, and services.py with services.yaml for one answering action.
The note is longer than the two pages the designer's contract asks for.

Questions only the owner can answer. Each has a default the fixer can build on.
1. Today "the plan expects the house to get too cold" is sent in the night too. May it wait until morning, when only a cold that a thermometer has measured wakes you? Default: yes.
2. The alarm comes when the house has been 2 degrees under your minimum for 4 hours. Sooner (1.5 degrees, 3 hours) saves about 2 hours and gives about one false alarm in nine house-years. Default: 2 degrees and 4 hours.
3. Three notices would leave Repairs for the log: the computer is too slow for a full plan, planning fell back to the slow solver, and the downstairs temperature is modelled. Is that right for all three? Default: yes.
4. Should notices about settings, and offers, reach the phone? Default: no, only Repairs, with a switch to turn them on.

The red history was not read here.
