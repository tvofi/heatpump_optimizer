# State of fix-r13-notices

Base: handoff-wip/r13-hotfix-joined f7caa76e9c. Code: handoff-wip/r13-notices (D12-s2-78 alone), everything since on handoff-wip/r13-notices-wip.

Done
- D12-s2-78 in its own first commit, test first.
- Every entry-owned notice id carries its entry (`issues.notice_id`); a release keeps, `issues.settle` ends, `issues.withdraw` sweeps at removal, `issues.adopt` takes over the persistent ids of v12.0.1.
- setpoint_check returns findings from readings; the arbiter's `check_setpoints` reads and writes.
- D10-s2-01, -02, -71, -72, D12-s1-71, D17-s1-04, D17-s3-74, D1-s2-74, D7-s4-74 each with a test in tests/features_surface.py.
- dev/audit/harnesses/notice_lifecycle.py: base 6/4/3/1/1, head 0/0/0/0/0, controls live.

Next
- suites green, goldens (four hot-water-off fixtures move: windows, hold, next window), structure, closures, pins, mutation proof, null matrix, body.

Ruled out
- Ids scoped only where two entries exist: the id would change when a second one is added.
- Typing `hass` in setpoint_check: refused by the plan.
- A module-level recorder of rescues: archscore reads shared in-place writes 0 to 2.
