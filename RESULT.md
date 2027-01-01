INCOMPLETE
Fix review: request_changes 25537fa70ca5b11e78137c3473386b4ae8e19c20 class-open: a carried hot-water run goes on past the main fuse's limit, an off window and a hand-set off

Round 3, the difference from 76e32710 only; the rest follows. Simulated pump control and real solves, no real pump. Harnesses are the reviewer's, in `ev/`.

## Blocking

**N1. A charge is kept running against the limit that made the plan idle.** `duty_switch.carried`, new in this difference, puts the last charge's power back into an idle step until the shortest run is over. It does not ask why the step is idle, and it uses the old level.

Minutes the control commands the pump on after 17:15, when the plan in force is idle for that reason. Tank 44 °C, hot-water window to 17:15, one control pass a minute, default settings unless said:

| Why the plan is idle from 17:15 | Charge entered | Merge base | Here |
|---|---|---|---|
| **Main fuse 25 A, one phase (5.75 kW), house at 5.7 kW** | 17:14 | 0 | **9, at 4 kW** |
| Off window from 17:15 | 17:10 | 0 | **5** |
| Off window from 17:15 | 17:14 | 0 | **9** |
| Off window, shortest run 15 | 17:14 | 0 | **14** |
| Off window, no hot-water window, tank 38 °C | 17:12 | 0 | **7** |
| Hand-set plan, hot water to 17:15 and then off, tank 49 °C | 17:10 | 0 | **5** |
| The same | 17:14 | 0 | **9** |
| Off window, shortest run 0 (null) | 17:14 | 0 | 0 |
| Hand-set plan, hot water to 17:30, minutes after 17:30 (null) | 17:14 | 0 | 0 |

- The fuse row is the serious one: 5.7 kW of house and 4 kW of pump on a 5.75 kW fuse, with the fuse guard on.
- An off window is described to the user as "Time frames in which nothing is planned at all: no space heating and no hot-water slots" (`translations/en.json`).
- Harnesses: `ev/fuse.py`, `ev/quiet.py`, `ev/pins.py`. The supply is read as the control's own command for the step; no real switch was driven.
- Asked: a step that is idle by a limit or a person's order ends the charge, and a check drives each of the three. A charge carried is never above what the step's cap leaves.
Carry: #5079

## Round 2's findings, all settled

"Round 2" is the head 76e32710. Every number below was taken on one machine for all trees.

| Finding | 76e32710 | Here | Merge base |
|---|---|---|---|
| B1: boost in a hot-water quarter, entity maximum 75 °C or none | 35 °C | **55 °C** | 55 °C |
| B1: return set-point, maximum 75 °C | 30 °C | **55 °C** | 55 °C |
| B2: floor-held house, five slow solves of 3 to 10 min, 6 h each: minutes booked under the floor | 101 | **0** | 0 |
| B2: compressor stops, of them followed by a pause of 10 min or less | 15, 5 | **7, 2** | 10, 1 |
| B3: type errors, census in the pinned environment | 31 in round 2's box | **0** | 0 |
| B4: `features_cycle.py`, `features_plan.py`, `doc_claims.py` | fail | **all pass** | pass |

- B2's harness was not on round 2's ref, so `ev/floor.py` is rebuilt from its description; its figures for 76e32710 are not the 45 minutes and 14 stops written there.
- Shapes not used before. B1: a boost one minute after a pass that kept heating, a quarter reached from idle, and a quarter with both duties, by switch and by global mode: 24 cases, 4 maxima and units each way, equal to the merge base. B2: floors of 1.5 kW without hot water and 2 kW with it, and a 9.13 A fuse, nine runs: minutes under the floor 79 at 76e32710, 0 here, 57 on the base; stops 24, 14, 14.

## The points

- **#5065.** Harness of the branch. Fuse of 9.13 A, 8-minute solves asked at each quarter: 18 min under 45 °C, 20.9 K min short, 4 hot-water starts, the same as the merge base. The remaining fix is sound in what was run.
- **#5079.** Minutes from the cold reading to hot water, shortest run 10. Solves of 18 s, cold at minute 2: base 16, here 6. Cold at 13: base 6, here 11. Solves of 5 min, cold at 2 and 13: base 65 and 55, here 5 and 1. Shortest run 15, 18 s: base 43 and 21, here 11 and 11.
- **Null control.** Solves of 18 s at three phases, without and with the 9.13 A fuse: every printed figure equals the merge base.
- **Tests.** 10 mutants of the reviewer's on the changed lines, `ev/mutants.py`: all 10 fail `guard_pins.py` or the changed checks of `features_plan.py`. No check covers N1.
- **Merges.** Clean with main 371bff4f1b40 and with buffer-rate 9ab077303b3c, emitter-jump 51faa806ace7, floor-reason 788116a2e0b9 and setpoint-climb 37189b668be2.
- **BODY.md** is not there. VERSION, manifest, notes and goldens are untouched.

## Notes

- Note: behaviour: `carried` counts from the last mode write, not from the charge. In a house where the mode stays on hot water between charges, a charge entered in the last minutes of its quarter still gets no protection, as on the merge base. Read from the code, not run.
  Carry: #5079
- Note: behaviour: with 18 s solves and a tank read cold at minute 13, hot water comes 5 minutes later than on the merge base (11 against 6).
  Carry: #5079

## Gate and mutation table

- Pass: `features_cycle.py`, `features_plan.py`, `features.py`, `doc_claims.py` (493), `guard_pins.py` (1229), `harness_headers.py` (123), `structure.py`, `typing_ruler.py` with its census. Goldens: 57 scenarios, no unclaimed drift, no stale fixture, against the merge base.
- `mutation_table.py --scope changed --max 0` passes with an empty pool: no mutant was run by it.
