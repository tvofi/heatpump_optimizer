INCOMPLETE
Fix review: request_changes 25537fa70ca5b11e78137c3473386b4ae8e19c20 class-open: a carried hot-water run goes on into a person's off window

Round 3, the difference from 76e32710 only; the rest follows. Simulated pump control and real solves, no real pump. Harnesses are the reviewer's, in `ev/`.

## Blocking

**N1. The pump runs on into an off window.** `duty_switch.carried` (new in this difference) keeps the charge's power on through any idle step until the shortest run is over. It does not ask why the step is idle. An off window (`quiet_off_windows`) is idle because the person ordered it. `translations/en.json` calls it "Time frames in which nothing is planned at all: no space heating and no hot-water slots".

`ev/quiet.py`: hot-water window to 17:15, off window from 17:15, tank 44 °C, one real plan, a control pass a minute, default settings unless said. Minutes the control commands the pump on, at the plan's charge level, inside the off window:

| Charge entered | Merge base | Here |
|---|---|---|
| 17:10 | 0 | **5** |
| 17:14 | 0 | **9** |
| 17:14, shortest run 15 | 0 | **14** |
| 17:12, no hot-water window, tank 38 °C | 0 | **7** |
| 17:14, shortest run 0 (null) | 0 | 0 |
| 17:00 asked, heating served (null) | 0 | 0 |

Asked: a step that is idle by a person's order ends the charge, with a check that drives the off window. Every other reason a plan makes a step idle by a limit (a hand-set off, a fuse or power cap) is then named as carried or not.
Carry: #5079
