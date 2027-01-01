# State of fix-r13-message-path

Code: handoff-wip/r13-message-path-wip at b5d3054f284a2bf0a3fc077a74216de770a74e2e (stacked on design/r13-message-path, r13-notices-wip 923853e9d1, r13-repairs-joined 2a48acc7e3).

Done
- all code, texts, blueprint and docs; 40 checks; real-core harness r13_message_start.py (normal, reload, stopped, night, missed, null control), cold-alarm harness r13_cold_alarm.py; stall limit 36 h measured

Next
- features.py and entities.py to the end, closures, typing, archscore, pins, mutation proof, gate, body, final commits (coordinator.py last)

Ruled out
- A second clock Off windows do not stop (design).
- Giving the floor through the payload: it knows away only.
