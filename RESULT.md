Design review: revise 59620677ea2dcc8872d50afcf9adda8814984e2e architecture-unsound, class-open

Note read: `design.md` and `spike/`, only what changed since d0a5958696e0cfb90a279c88df2dfa3d998483c7. Measured on v12.0.0, d04c3bef186f3f4df0bc8d4eead12773a32b869c. No production code, no pull request.

Three of the four old points are closed. The first is closed for a sensor that is dead now, but not for the plan's start itself: the page asks "does the sensor answer now", while the plan's figure depends on "was the sensor the store uses read when the plan was made". Two cases fall between the two. **A small repair ends it; the note need not be cut anew.** The repair was tried here and closes both.

"Run" means a script of this seat ran it on v12; "read" means code read at v12, by a helper agent.

## Revise points

1. **A combi store with one sensor, in the buffer place, is told it has none.** architecture-unsound. `design.md:131`, `:134`; `spike/page.py:219`, `:251`.
   v12 reads that sensor as the hot water (`RELEASE_NOTES.md`: "A single sensor is now read as the hot-water part"; read: `tank_memory.store_probes`). `reading_ok.dhw_temperature` knows only the hot water setting, so it stays False.
   Run, sensor at 48 °C, layered, uniform and tank in tank, one and two zones: the program holds 48.0 °C as the tank. `hot_water` says Cannot tell, "No tank sensor is set up; the program calculates the temperature". `plan_dhw` says the plan started from a calculated temperature. Both are false. This is the repair overdone.
   The known weakness is lost with it: with 38 °C and 48 °C needed, the two-zone houses of this kind get neither "below" nor the weakness, though they have it. No house in `houses.py` has only this sensor.
   Wanted: `gather` asks `store_probes(...).direct_dhw` which sensor the store uses. `hot_water` and the start of `plan_dhw` go by that sensor. Add the house, one and two zones.
   Carry: R13-HELP-PAGE
2. **The proof is today's reading, not the plan's start.** class-open. `design.md:23`, `:133`, `:134`; `spike/page.py:249-253`.
   When a sensor answers again, v12 publishes the new reading before the new plan (read: `solve_gate.reads_ahead`, `coordinator.py:3836`). Run through `_publish_uncycled`:

   | house | sensor dead | back, old plan still published | after the new plan |
   |---|---|---|---|
   | hot water only, one zone | `plan_cold` Cannot tell | **Fine**, from a calculated start | Fine |
   | heating only, full tank | `plan_dhw` Cannot tell | **Look here, 10.97 °C short**, a false alarm | Fine, 0.0 |

   The second is the alarm the note itself calls false (`design.md:23`). It normally lasts one calculation. If calculations fail it lasts until the first that succeeds; the plan counts as too old only after 90 minutes at the default interval (read, not run), and the row `plan` then says that it failed.
   Wanted: keep, with each accepted plan, which of house, lower floor and tank sensor were read for it, and prove by that. The test: sensor dead, solve, sensor back, publish without a solve. The note must say where that small record lives, since the coordinator class has no headroom.
   Carry: R13-HELP-PAGE

**The repair, tried on a copy of the spike:** three facts in `gather` (the plan's start, whether the store's own sensor is read, whether it is set up) and four lines in `page.py`. All cases above then come out right, and after the new plan the Fine is back. `test_page.py` stays all ok. In `test_v3.py` 23 of 25 checks stay ok; the two that fail set `reading_ok` by hand and must set the new fact instead. In the trial the start was recorded by the test, not by production code.

## The four old points

| point | closed | how it was checked |
|---|---|---|
| 1 a dead sensor and Fine | for a sensor dead now: yes. Not for the plan's start | points 1 and 2 above |
| 2 Fine when nothing was judged | yes | next section |
| 3 the known weakness | yes, apart from the one-sensor houses in point 1. Named in two zones on a combi store with a cold tank, in no other house tried; section 5 lists what goes with the repair | run |
| 4 the card | yes, it has left for a note of its own | read |

The designer's tests were run here: both all ok on v12, and the three mutants of `test_v3.py` each fail. The three of `test_page.py` were not run again.

## Is the class closed

No proof found is still a default. How it was looked for:
- The designer's test: 43 proofs against a coordinator that has read nothing, 23 houses. None present.
- A step further, by this seat: 32 houses, inputs read but no plan made. The only Fine left are `sensors`, `run_pump`, the pump's mode, frost, and `bacteria`. Each rests on a real reading; `bacteria` is Fine only where the tank really reads 60 °C. The five rows proved by the new records (`prices`, `forecast`, `setup`, `notices`, `versions`) were left out here, since the spike fills those records by hand.
- What is left is the other half of the class: a real reading that is not the one the figure rests on. That is points 1 and 2.

Also tried, and sound: nine new houses with each sensor silent before the solve. Two zones in hot-water-only mode, combi stores with two sensors, a 750 l buffer. No Fine in `plan_cold` with the house sensor dead, none in `plan_dhw` with the tank sensor dead.

## Notes for the fixer

- A dead buffer sensor moves the room figure by 0.06 to 0.09 °C in twelve solves with the buffer at 18 °C, and never changed the result. It needs no proof.
  Carry: dismissed: effect too small
- The weakness is measured for layered and tank-in-tank stores (roster, from pull request 5033); no figure for the uniform store is recorded there. The release notes name all combi houses with two zones, so the text may stay for all three until the group that repairs it says otherwise.
  Carry: R12-OWNER-COMBI-LAYERED
- The part is shown whenever the tank is too cold, in July too, while its text speaks of cold weather. Tie it to the season or accept it, and say which.
  Carry: R13-HELP-PAGE
- `design.md` section 5 cites `records/r13-rosters`, which is not on origin. The weakness stands on R12-OWNER-COMBI-LAYERED in `dev/programme/rosters/wave-r12-groups.json` on main. That group is planned first in round 13's fix phase, so the part may never be built.
  Carry: R13-HELP-PAGE

## Decisions

- Who may read the page: decision: owner. Being asked; it did not weigh in this verdict. No ruling is on record, and it must be quoted in the note before a fixer is dispatched.
  Carry: R13-HELP-PAGE

## What happens next

This is the third note. `design-review.md` then asks for the smallest shape a fixer can start from, with the rest as carries. That shape is this note with points 1 and 2 written in; nothing else has to move, and the next review need only read those lines.

## Not done

Test houses, not homes. The cold tank in the two-zone houses was planted. No failing calculation was brought about. The red history was not read: there is no pull request. Three helper agents used about 162,000 tokens; this seat's own count is not reported.
