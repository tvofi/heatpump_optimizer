Design done: b40ec0032eae7818765b17479832178532a6bd3e

The note is dev/audit/rounds/round13/DESIGN/r13-message-path/design.md on design/r13-message-path, prototypes and their output beside it in spike/. The branch now holds main at 4989674191. Predecessor read at 2c5945a0f7 (r13-notices-wip), not handed over whole: read its final diff again before the fixer starts.

The four points of the review (28f2abf23f)
1. Restart: settled. A told id ends when it was up in this run and is not now, or when the run is 3 h old. Real core (spike/restarts.py): a fault, a plan under the floor and a silent floor sensor, two restarts: nothing told again; control without the 3 h: all three each time. The cold watch's whole state is stored: a 16 degree house restarted after 1, 3, 4 or 13 h is told once. Cost: a fault repaired while Home Assistant was down and a new one within 3 h is not told, only shown in Repairs.
2. Groups: settled. A standing notice silences nothing, except three pairs where the upper says what the lower says (cold house, predicted cold). What is new at the same moment goes out as one message a group, a line for each. All 9900 ordered pairs of ids tried (spike/check_rule.py). The phone's tag is now the message, not the group.
3. Updating: settled, by another rule than the review named. What an older version left (its sent events, and the ids Home Assistant's registry keeps over a stop) is read before the first sync and counts as told. So an early sync does no harm and no adoption window is needed. Run with an older version's store and a registry event before the first payload: none of what stood is told, a new notice is.
4a. Off windows: settled. The note now says the clock goes back to zero. A house with no open stretch of 4 h and two cycles on some day gets cold_unwatched, in a second text. 7 sets of windows, 4 cycles, 3 offsets against the real step (spike/windows.py): the rule is right in every case. A second clock that Off windows do not stop was tried and refused: 75 to 336 alarms in 100 healthy houses.
4b. Return from away: settled. An older, lower floor counts until the room is back at the new one, 5 days at most. Ten days at 15 and back to 21: 4 of 100 healthy houses alarm instead of 21 (1 of 100 without any absence). Cost: a heavy slab whose pump dies on the day of the return is found after up to 100 h instead of 52. The arm is in years.py (awaylow) and houses.py.

Also: two bad readings with a long silence between them no longer raise the alarm. The four open questions now stand in the note, each with a default; the review wants them ruled before the fixer starts:
- may a predicted cold wait for the morning (default yes)
- 2 degrees and 4 hours (default yes)
- three notices leave Repairs for the log (default all three)
- settings and offers stay off the phone (default yes)

Unchanged: the five old events, the same 764 in the same order. Architecture score -0.0007 (score.py says WORSENS: one more reader of the coordinator, from the sketch's import); no structure metric above the predecessor's.
Not run: the full test suite, a real phone, a recorded year (the tree has none; the houses are simulated). The sketch still leaves out the texts, the Off window, cold_unwatched and the registry listener.
The note is longer than the contract's two pages. brief_lint.mjs reads only JSON, so the note's paths were checked by hand. One earlier push to the -wip branch held two paths of this box in an output file; amended and force-pushed within minutes.
