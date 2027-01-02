Fix done: 9c94995739ceb918e219b2812da50e4a81429110

One check of step 6 is RED and needs a decision: tests/entities.py, 1 of 3529. Main lowered script_runs_per_push 78 -> 76 when tests/assistant.py went; tests/help_checks.py adds 2, so the count is 78. No budget was raised. It needs a raise (owner or mandate) or a payment. Carry: R13-HELP-PAGE
Heads: step 1 handoff-wip/r13-help-page 9c94995739; merged on: -2 b0b128c1ca, -3 6fe5755c7b, -4 afef334cc5.
B1 closed: while updates fail sensors reads the failing cycle's own readings, holds says no frost hold or early stop. B2 closed: no sensor is named. B3 closed: Fine only if every step is delivered. B4 closed: every mode needs a command since the start.
Also changed by the same rule: run_pump (mode in force; says since when), plan (since when), obeyed (no ledger figures), every "not known now" sentence (since when), and on step 3 the price row (nothing of the old payload's count).
N1 closed: a row's repeated sentence is written once in the text. Carry: dismissed: closed in this fix
N2 closed: "The first can take some minutes" removed. Carry: dismissed: closed in this fix
N3 open: a hung cycle is no failed update; it needs an age rule, not a text or one line. Carry: R13-HELP-PAGE
N4 closed: da "Fra", sv sentence reworded. Carry: dismissed: closed in this fix
Language: the six codes, Home Assistant's where none is asked, English for anything else; checked with "xx" and "../en".
At 9c94995739, exit 0: help_checks 71, features_surface 1430, config_flow_steps 1448, doc_claims 493, features 6456, structure passed, mutation_table --max 0 passed, env_drift --all 57 with no unclaimed drift. archscore dS +0.0056.
Steps 3 and 4: help_checks 82 and 86 pass; structure.py has 3 rows 5 lines over what step 1 re-recorded (still under main's). Steps 2 to 4 ran help_checks, structure, mutation --max 0 only. Carry: R13-HELP-PAGE
Not run: prepr, the full gate, closures derivation, red history.
