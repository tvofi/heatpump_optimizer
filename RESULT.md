Fix done: 0f51f23936bd5d9ccafdd516d6064daf71faf68e

Job trial-seat-lint-brief-symbols, today's way (fixer half). Base 112bd310b5b679d64438fc0fd9a51d33cde693bb.
Commit pushed to handoff-wip/r13-trial-lint-brief-symbols.

Start: 2026-12-31T16:50:28Z
End: 2026-12-31T17:15:31Z
Repair rounds: 0

trial.py check lint-brief-symbols: ok true, round 0, 540 s. Gate MODE SCOPED; ran tests/structure.py and tests/class_ratchet.py; left to CI: tests/entities.py (not run here).
policy_lint.mjs --pr-body on BODY.md: 0 errors (red history not read: no commit sha at head).

Tokens by tools/audit/seat/token_ledger.py (collect on this session's project folder, then summary), taken just before this file was written:

| session part | input | cache creation | cached input (cache read) | output |
|---|---|---|---|---|
| main loop | 60 | 87996 | 2966214 | 19837 |
| one locate subagent | 12 | 39221 | 136401 | 5545 |

The publishing steps after that reading are not counted.

Notes: the fixer used one Haiku locate subagent because the routing hook refused further inline searches. The first trial test command and the base run took about 135 s; at the head it takes about 7 s. No pull request opened.
