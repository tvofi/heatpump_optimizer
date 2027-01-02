Fix review: request-changes c01280a39675ed21ef6779f4a7ec53c7522493d0

# Review of R13-QUICK-SOLVE, the delta over the speed branch at 9bcb92555c

## Blocking
1. **A quick solve that failed is called sure when nothing was asked.** `optimizer.py`, `result.sure = not inputs.asked or self._sure(...)`: with `asked` False none of the signs is read. One zone with radiators, the search made to fail: status `failed`, 53.4 kWh for today's 39.4, rooms 18.85 C for 16.61, `sure` True. A budget of 3000 that dropped two parts: `sure` True. With something asked both read False. The body promises False "where the solve failed or dropped a part". The what-if page's design solves `now` this way, and every figure it shows is a difference to `now`. Wanted: `asked` lifts the sign "stood still" and no sign of a failed or cut solve, with a check of both. `not (_failed(result.status) or meter.dropped) and (not inputs.asked or ...)`, tried here, gives False twice and leaves the group's 33 checks green, so none of them holds this. Carry: dismissed: fixed in this group's next head
2. **The help text of "Refresh price tiles after each solve" is now false, in six languages.** It says "each tile costs extra solves of real CPU: one for a degree tile". A degree tile costs none now; `docs/configuration.md` and `docs/how-it-works.md` were corrected, the text on the screen was not. Two places (`price_tiles_enabled`) in `strings.json` and each of da, de, en, fi, nb, sv: 14 sentences. The comment at `const.py` line 1392 says the same. contract: docs-false strings.json. Carry: dismissed: fixed in this group's next head

## The questions of the brief
- **Worse off than v12.0.0? No.** Three days closed loop, a new plan each hour, prices and weather that differ by the day, paid plus what the end is worth (v12.0.0 / base / head):
  | house | cold, usual prices | mild | spring | cold, dear prices |
  |---|---|---|---|---|
  | leaky | 567.66 / 564.11 / 564.10 | 191.37 / 190.45 / 191.59 | 46.11 / 46.11 / 46.08 | 973.07 / 974.00 / 971.59 |
  | radiators, 200 l | 241.76 / 241.76 / 240.97 | 107.94 / 107.94 / 107.89 | 26.89 / 26.89 / 26.91 | 366.58 / 366.58 / 366.19 |

  The coldest room is within 0.01 K of v12.0.0 or warmer, hours under the floor the same or fewer, hot water never under 40 C. The 0.39 K and the 0.15 a day of the single solve do not last. Most against the head: 0.22 in three days and the day after, with fewer hours under the floor.
- **The wrong sure answers.** Asked again here in 37 kinds, 11 of them mine: 270 asks, 82 sure, 5 off; in my 11 kinds 2 of 37. The three named ones come back. In the two with a pump on or off, quick holds the floor asked for (16.0) and the whole plan goes 0.4 to 0.5 K under it. With the wood coil quick is 2.45 a day cheaper than the whole plan. New: 500 l with a planned valve, "strict", 0.40 K colder; two zones, on or off, 120 l, "lowest down", 0.32 K colder. Nobody is misled as long as the page calls the figure an estimate and always solves whole after it (the verdict's third ruling); `sure` alone must never end the search.
- **One general condition, measured:** not sure where the plan shipped scores over 0.75 % above its search's end: what rounding to whole pump levels costs, and a shortfall of hot water. It catches three of the five, both pump cases among them, not the wood coil. Sure answers 82 to 55, waits 188 to 215. With descents apart from 5 % in place of 2.5 %: 67 sure, 2 off, 203 waits. Not asked for; the better trade if fewer errors are wanted.
- **The two limits.** 2.5 % is not supported by my rows: at 5 % the 37 kinds give 105 sure for 82, my 11 give 44 for 37, and the same five are off. It errs on the side of waiting, so it does not block. The second source is never sure: not tried on kinds of my own.
- **Code no one calls.** Only tests reach `quick`, `asked`, `sure`, `apart`, `QUICK_SHARE` and `both_arm`. What would rot: the quick times. `tests/stress.py` measures 4 kinds again, all under 9 s; the 49 over it stand as rows that may not be raised and that no check reads again, nor does one count the wrong sure answers.
- **The trial join.** 1813587dc4 holds the predecessors, not this group. Merged here by the four rules: they are right and enough for `optimizer.py`, and all 31 checks pass.

## Notes
- Note: mutants: 15 of my 23 are killed. Four of the others turn off what makes a quick solve quick or its sign whole, and pass the group's 33 checks and all of `features_plan.py`: with hot water it takes every usual start, it tries the hold schedule too, it runs both arms, only the first search is judged. The rest move a limit (2 to 3 %, 0.1 to 0.15 K, 2.5 to 5 %) or the fill of a plan over a day old. `features.py` and `stress.py` were not run on them. One check for the first is worth having in the next head. Carry: dismissed: wanted in this group's next head
- Note: body: "At 5 % two sure answers were 0.6 and 0.9 K off" names no house and no command, and could not be read again. Carry: R13-WHAT-IF-PAGE
- Note: carry-missing: the body says its four forward points are in the roster's entries. R13-SEAM-OBJECTIVE and R13-NZONE-ROOM-LAW have no carry on quick solves, and R13-WHAT-IF-PAGE's names neither `asked` nor the uncut plan. Carry: R13-SEAM-OBJECTIVE
- Note: join: `valve_store.py` conflicts as well (the predecessors' names), and `tests/guard_pins.py` of the trial does not compile by itself (an unclosed bracket before `_r13_solve_record_pins`). Carry: R13-SEAM-SOLVE-RECORD
- Note: the degree tiles still publish and store `min_room_temperature`, now always empty. Carry: dismissed: nothing reads it

## Checked at this head
- `tests/entities.py` 3536 and `tests/doc_claims.py` 493 checks, both run whole by me, green. VERSION, manifest, notes, goldens and claim files untouched. The golden drift and the gate were not run again.
- Finders' harnesses, base to head, on this box: #5438 105680 to 62045 steps, 67 to 48 s (its wrapper loses `prices` at the head); #5503 dearest cycle 110 to 39 s, cycles over 60 s from 2 to 0 of 17. #5435's harness not run again.
- Null control: 13 kinds without a plan in hand, 11 of them mine, every field of the plan the same; a replayed hot-water house, 12 cycles, published data and 8 stores the same to the byte, times apart. In the owner's replayed house the cycles after the first move, as the cut means them to.
- Commands: `harness/` on this ref holds my scripts, the reviewer's and not the finder's: `roll.py` with `ev.py`, `rec.py` with `an.py`, `edge.py`, `mut.py`, `null.py`, `rep.py` with `dj.py`.
- What a home has or does: a repair, no new function. Every plan may move a little, because its search now starts from the plan cut to now; the repair of a hot small tank and the degree tiles cost less time.
- Docs: a degree tile costs no solve, its coldest room is gone, a repair starts from its plan | degree tile, extra solve, one for, coldest, min_room_temperature | `price_tiles_enabled` in strings.json and six translations
- Decided in the owner's place: nothing.
- Next round: the two blocking points and their delta only; nothing else here needs to be measured again.
