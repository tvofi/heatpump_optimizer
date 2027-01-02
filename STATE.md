# R13-NUMBER-DOOR, state

Code head: ec64d0546b77e2cb3e272fd785e2143f23c359ec on refs/heads/handoff-wip/r13-number-door-wip.

Done: code, tests, harnesses, pins (mutation_table --scope changed --pin-killed leaves 0), structure re-recorded, archscore up, closures.
Running on that head: tests/run.sh with GATE_SCOPE=auto GOLDEN_MODE=drift.
Next: prepr with the body, RESULT.md.

Ruled out
- Editing assistant.py, assistant_flow.py, zone_answers.py: R13-ASSISTANT-REMOVAL deletes them (an orchestrator note); the census leaves their sites out by name.
- accuracy.py's lead tables are written as R13-LEARNER-LAWS splits them: on the merge keep these bodies inside its lines.
- replay_doc.py keeps its own reads: the export loads that file alone.

State at 2 January 01:45 UTC (the week's high effort ends at 02:00)
- Read on the code head: the null control (128 houses, 0 moved), the damaged documents (3718 cases, 0 raise), pins 0 left, structure and archscore, prepr up to the merged structure.
- Read on a head that differs only in the heat curve's stored figures and tests: features.py and features_plan.py, rc 0.
- Open: tests/run.sh (started 01:27) and the rest of prepr. BODY.md and TITLE.txt are on this ref.
- Left, if the gate is not in RESULT.md: `GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh`, then prepr with BODY.md (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`), then push the head to refs/heads/handoff-wip/r13-number-door and write `Fix done:`.
