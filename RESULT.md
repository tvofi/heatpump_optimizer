Fix done: 8864de170fb6992f4d573a2d837d290ef308207c
R13-SETTINGS-TABLE: one table of settings, one judge on every way in.

It cannot open as a pull request yet, for two reasons:
1. `handoff-wip/r13-assistant-removal` (0b422d248b, merged in here) has to merge first. Its budget in `tests/ci_budgets.json` says 78 script runs against a count of 76, which keeps `tests/entities.py` red.
2. The structure budget `const_modules_over_50` reads 5 against 4 and needs the owner's yes. The table names every setting, so it is one of those modules by design. The budget file is not touched. Four other budgets improved and are to be recorded with that decision.

## The code
- Head: refs/heads/handoff-wip/r13-settings-table. Four commits on the predecessor: the repeated specs, the table and the judge, the tests with docs and tools, and last `coordinator.py` alone.
- It merges without conflict with origin/main 33fe6194ce and `r13-hotfix-freq-split`. `r13-repairs-joined` at its new head c30f79a4c5 clashes in one place, the end of `tests/features_surface.py`, where both sides append checks: keep both. Its product code merges cleanly. The group's own checks passed with its earlier head 2a48acc7e3 joined.

## Run at this head
- `tests/entities.py`, `config_flow_steps.py`, `typing_ruler.py`, `features_surface.py`: green but for the predecessor's budget. Mutation table passed, no copies, the proof in BODY.md.
- One commit earlier (one line of `config_flow.py` differs): `features.py`, `golden.py`, `features_inputs.py`, `guard_pins.py`, `ha_contract.py`, `class_ratchet.py`, `harness_headers.py`, the finders' harnesses and the null controls.
- Every other script ran on the two heads before that, all green but `structure.py` (the budget above).
- Closures are recorded from real runs for the 39 scripts that reach the table. The scoped gate reads FULL, because the predecessor changes `tests/run.sh`.
- `card_browser.mjs` and the nightly run against a real Home Assistant were not run. Red history was not read.

## For the lead
- #4423 is settled here and #4740 can be closed with its sweep as proof. The body says Refs for both, since the contract's list of intended closings holds neither.
- Carried on: the gap advisor (R13-INPUT-RANKING), the dead weather feed (R13-SEAM-FEEDS), a saving at flat prices (R13-HONEST-SAVING, whose brief does not name it yet), the combi matrix (R13-CHECKS-SAY-RED), a message row for the new notices (R13-MESSAGE-PATH).
- Every point of the live reviewer and the second reader is settled or answered in BODY.md.
- An existing home meets: a learned comfort weight above 20 comes down to 20, and up to four new notices for faults stored earlier.
