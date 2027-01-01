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
