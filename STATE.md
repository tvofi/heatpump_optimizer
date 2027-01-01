# State of fix-r13-notices

Code: handoff-wip/r13-notices-wip, main (4989674191b5) merged once. handoff-wip/r13-notices still holds D12-s2-78 alone.

Done
- All ten findings, each with a test in tests/features_surface.py; two registry rules and two censuses in tests/entities.py.
- dev/audit/harnesses/notice_lifecycle.py (base 6/4/3/1/1, head 0/0/0/0/0) and r13_notice_house_null.py (48 houses, none with hot water moved, sensitivity 48 of 48).
- Finders' harnesses at both ends. Archscore dS +1.0014 after the rescue log became a replaced list.
- Found by a full round and repaired: cycle-lane calls, typing, ADR-002 set, freeze census, twelve checks of tests/features.py.

Next
- second full round, pins, mutation proof, scoped gate, body, handoff.

Ruled out
- Ids scoped only where two entries exist: the id would change when a second one is added.
- Typing `hass` in setpoint_check: refused by the plan.
- A per-cycle question whether the install measures a COP: 36 calls a cycle; the load asks it.
