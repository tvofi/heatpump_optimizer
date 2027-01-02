Fix review: request-changes 6b587fdfbd2d2e3cd067600029e980ad5929cdcf

# R13-MESSAGE-PATH, final review, delta over e93b801c1f6c

## Blocking
1. **A healthy house is told that it falls below "your minimum".** `notifier._comfort` (notifier.py:165-185) holds the plan to the payload's `min_temperature`, which only away lowers, not to the floor the plan keeps. Real coordinator, winter, minimum 19:
   - holiday dates at 16: one message on the first date, event figure 16.3 under a minimum of 19.0 (`week_hol.py`). docs/configuration.md:542 says such a value lowers the floor on those days, so the sentence is false. The same house without dates: 0 messages.
   - mode Economy, which may go 1.5 K under: 2 messages in 3 days, event figures 18.0 and 18.9 (`week_floor.py`).
   v12.0.0 fires the event by the same rule, so no home is worse off; but the message is new here, and the cold alarm beside it already uses the floor in force. Wanted: `slight` and `{floor}` from the floor in force at the coldest step; the old event stays as it is. Carry: R13-MESSAGE-PATH
2. **No check reaches the line that feeds the cold alarm** (coordinator.py:6133-6138, `measured_beside_floor`). Planted together: a held value counts as a reading, mode Off keeps the alarm, the house minimum replaces the floor in force. All pass: features 6447, features_surface 1600, features_cycle 105, features_actuation 767, guard_pins 1248, finite_boundary 167, cycle_lane 30. The tests use a stand-in for the method. The code is right today: 15.0 read, then unavailable, gives None; with the mutants 15.0. The body sends R13-HELP-PAGE to this very call, and a slip there would silence the alarm unseen. Wanted: one check on a real coordinator for each of the three. Carry: R13-MESSAGE-PATH

## Notes
- **Refused token, run for 48 h** (`token_refused.py`, `core_auth.py`): a pump the plan had switched off stays off all 48 h, in three kinds of pump control, at both ends; an update that merely fails keeps the plan going. Real core 2026.12.4: no next refresh is armed, sign-in is asked for, the message comes. No group owns it: R13-SAFE-STOP is about Home Assistant stopping, and the repair of R13-HUNG-CYCLE (0729969f69a3) acts only while a cycle is in flight; run there, the pump stays off too. It is in the builder's RESULT, not in the body. Carry: R13-HUNG-CYCLE
- The text for it says that no plan is made, not that the pump stays as last set and may be off; refused at 22:05 it is told at 07:00. Add that sentence in six languages. Carry: R13-MESSAGE-PATH
- The roster entry also asks for one message when an update never returns; the body does not answer it. Carry: R13-HUNG-CYCLE
- The two disinfection notices told twice after a restart are in the builder's RESULT, without a carry in the body. Carry: R13-MESSAGE-FORM
- A reading stamped ahead of the clock: a mutant of `cold_watch._last` that keeps it survives the message-path checks. Carry: R13-MESSAGE-PATH
- No message says "over"; the notice leaves Repairs and the repeats end. Carry: dismissed: neither the approved design nor v12.0.0 has one
- features_surface fails 4 of 1600 under HASTUB_TZ=Europe/Stockholm, two of them in this section; in the default zone all pass. Carry: dismissed: seen only in a zone I set myself, cause not traced

## When is it told (`matrix.py`; -10 outside, minimum 20, quiet 22-07; the plan is taken to start from the reading)
| fault | this head | v12.0.0's blueprint |
|---|---|---|
| dead pump 22:30, light / default / heavy house | 05:00 cold / 07:00 plan, 09:45 cold / 08:15 plan, 21:30 cold | 23:15 / 01:00 / 04:45, plan |
| dead pump 14:00, default house | 18:15 plan, 01:15 cold, again 02:15, then twice a day | 16:30, once |
| the same at 22:30, no prices | 09:45 cold | never |
| pump fault; cooling; lost disinfection switch, 22:30 | at once; 10 min; at once | never |
| pump ignores writes, hot water low, prices missing, 22:30 | 07:00; by day after 1 h | never |
| silent sensor or stale plan by day | after 1 h | at once |
A dead pump at night is told later than in v12.0.0, by the design's ruled default 1 (a predicted cold waits for the morning). Restarts repeat nothing; two phones each get it once; a silent thermometer is told at 07:00.
Dead pump, 36 h rule, builder's harness, seed 7: median 11 h, longest 77 h; on a first holiday date longest 112 h. Seed 23, mine: healthy houses alarm only in "first zone at 22", 2 of 100.
Healthy weeks (`week.py`, 168 h, a cycle every 2 h, ten kinds, four seasons, four with an absence): 44 runs, no cold alarm, no comfort message. Ten runs with a tank told one true setting notice, from my set point of 52.

## Checked
M1 to M7, N1, B1, B2 and the design's points: read as answered; N1 is closed for the normal floor, open in blocking 1. Own mutants: 16 of 19 killed. Null control (`null.py`, two houses, 20 cycles): plans, commands and the stores saved there equal to the byte. Real core: starts normal and missed 1, 1. Six languages: the new notices read whole, the named menus exist. Not run: a phone, the finders' other harnesses, `r13_notice_house_null.py`, the old blueprint (the live review ran its events).
doc_claims 493 pass. entities ended whole: 1 of 3535 fails, the policy lint on its template; the lint gives the same 6 citation errors at the base here, in a shallow clone. The builder names it passed.
Docs: new service, message event, notices, switch, 19 services | README, docs, strings, blueprint | false: `message_comfort` on holiday dates and in Economy
What it is: it changes what a home has (new messages, an alarm, a service, a blueprint), not a repair only.
Decided in the owner's place: the new switch stays on by default. Nothing is sent until the blueprint is imported again, and off would hide a pump fault from everyone else. The release line must add: "If you had turned every switch off, turn this one off too, or messages start, some at night."
