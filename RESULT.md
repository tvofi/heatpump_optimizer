Fix review: merge 0729969f69a3ac7568a58b537907e8ed528a18eb

# The minute tick's hand-back behind a hung cycle: round 2, the delta alone

Round 1 (request-changes at 38aef962d3ec) is this ref's parent commit. Read here: the two added commits, over the rebased
base 4c865d50d183, which moved nine closure files only; the two earlier commits are unchanged. Measured at both ends with
the reviewer's own `rig.py`, `s1.py`, `s3.py` and, new, `s8.py`, `s9.py`, `s10.py`. Minutes are after 06:00.

## The blocking finding is resolved

Duty off, a power switch alone and every output alike; base is the unrepaired tree.

| house | base | round 1 | now |
|---|---|---|---|
| alarm from 80, hang from 61 | off | on at 122 | off |
| alarm 32 to 170, hang from 91 | off to the end | off to the end | on at 170 |
| control: alarm 32 to 100, hang from 91 | off | on at 152 | on at 152 |
| control: alarm from 32, never cleared, hang from 91 | off | off | off |
| no hang, every solve fails from 91, alarm 32 to 170 | off to the end | off to the end | on at 181 |

## The four points

1. **After the let-go: no switch-on.** 48 houses: a hang in the weather request, the switch's call, the valve's or the
   MQTT publish; at 18, 58, 61 and 180 minutes; reload, removal, Home Assistant's stop. Ticks were fired before, during
   and after. The only switch-on is the let-go's own, once. A person's switch-off after it stands in all 48. The refresh
   handle is cleared in the same step as the entry's release. At a stop, and in a setup that failed (`s9.py`), the handle
   can stand, and the closed restore refuses.
2. **Nothing moves more often in a house where nothing hangs.** Duty off and Control; no alarm configured, alarm quiet,
   alarm 80 to 200; each with quick solves and with solves of 40 minutes: 12 houses, 8 hours. Commands, notices and 972
   store writes are equal to the byte to the base, and the base to itself. An alarm changing every 5 minutes, an
   unavailable one, and Off at 100: same commands, same number of saves, same notices. The hold's warning and notice come
   once at its start and once at its end, also with a hang; the latch is not stored.
3. **Odd alarms, hang from 61** (the plan turns stale at 121):

   | alarm | pump |
   |---|---|
   | on 80, off 88, on again 89 and stays | off |
   | on 80, off for the one minute 121 or 122, on again | on at 122: a new alarm is under 10 minutes old |
   | on 80, unavailable from 120 | off |
   | on 80, unknown from 120, off at 200 | on at 200 |
   | unavailable or unknown from 80, never on | on at 122 |
   | on at 116 | on at 122, under the 10 minutes |
   | on 80, unavailable from 81 for good | off (note 1) |

4. **Null.** The 22 arms of round 1 (no fault, ten calls failing at once, two duties): command logs identical.

## Checks

- The new checks at the test commit: three fail by name (alarm came on, alarm cleared, the on/off compressor's owed
  frequency). At the head all 112 pass.
- Mutants: the latch asked instead of read, the fault ignored, the fence removed, no in-flight test, no hand-back: each
  fails a named check. Two survive: note 2.
- `tests/structure.py`: no violation. Merges cleanly into main. VERSION, manifest, notes and golden files untouched.
- The body now names the slow-solve start, the message, the crash and both carries; the docstrings of round 1's note 8
  are corrected.

## Notes, none blocks

1. Note: an alarm read on once and then unavailable for good holds after 10 minutes, until it reads off. That is the
   latch's written rule and what duty Control does already; with duty off the minute read now meets it more often while a
   cycle is in flight.
2. Note: no check pins `off=` or `released=` in the new read. Without `off=`, by reading, a hold under Off keeps its notice until the
   next cycle; the outputs still go back. Without `released=`, by reading, a
   released entry could raise the notice again; its restores are refused either way.
3. Note: the builder's result page still opens with INCOMPLETE and waits for the gate. The gate was not repeated here.
   No Home Assistant process was used, only the test doubles.
