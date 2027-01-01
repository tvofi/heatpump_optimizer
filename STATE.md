# State of fix-r13-message-path

Code: handoff-wip/r13-message-path-wip at 0522362d1dfe54d3cc99c53434866491eac71a69 (stacked on design/r13-message-path, r13-notices-wip 923853e9d1, r13-repairs-joined 2a48acc7e3).

Done
- messages.py, cold_watch.py (stall limit 36 h, measured), notifier, issues, action, texts, blueprint (run in a real core), docs, harness r13_cold_alarm.py

Next
- full scripts, nightly check, pins, mutation proof, gate, body

Ruled out
- A second clock Off windows do not stop (design).
- Giving the floor through the payload: it knows away only.
