# R13-NUMBER-DOOR, state

Code head: ec64d0546b77e2cb3e272fd785e2143f23c359ec on refs/heads/handoff-wip/r13-number-door-wip.

Done: code, tests, harnesses, pins (mutation_table --scope changed --pin-killed leaves 0), structure re-recorded, archscore up, closures.
Running on that head: tests/run.sh with GATE_SCOPE=auto GOLDEN_MODE=drift.
Next: prepr with the body, RESULT.md.

Ruled out
- Editing assistant.py, assistant_flow.py, zone_answers.py: R13-ASSISTANT-REMOVAL deletes them (an orchestrator note); the census leaves their sites out by name.
- accuracy.py's lead tables are written as R13-LEARNER-LAWS splits them: on the merge keep these bodies inside its lines.
- replay_doc.py keeps its own reads: the export loads that file alone.
