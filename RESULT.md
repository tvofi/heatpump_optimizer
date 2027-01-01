INCOMPLETE

Interim, head 622f26324e742902cf99f57f342de660d9579a85: one block found, limit (b). The verdict follows on this ref.

Smallest case: 2 K entity step, power meter 5 min late, pump starts 2 K under and stops 0.5 K over its set-point, start
hysteresis not read, plan 0.5 kW, load 3 kW, one outside stop at 60 min.
Starts in 3 h: 1 on main, 11 on the head. Worst hour: 1 on main, 6 on the head (limit: 2 over). In 12 h: 1 and 27.
Harness: `trace.py <tree>`, width in `small3.py`.

Cause: `placed` clears `low` once the falling meter reads over 0.3 kW under the plan, and `_on_step` clears it each pass. The
meter reaches 0 only after that, so `_feedback_stopped` finds `low` False, `low_stop` stays empty and the hold is tried again.
