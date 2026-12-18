# P-R11-CIPROXY-BOT-PIN-MOVE (2026-12-17T07:01:28Z)

A ciproxy fired at a fresh update_pr head is lost when mutation-autofix pushes
`ci: pin killed mutants` on top: ciproxy accepts only `ci: merge main` bot
commits (HEAD-MOVED), and mint_loop refuses the old head. 2026-12-17: #4321
(6bf291d6 -> 64bd3ba2, ~05:59Z, noticed 06:59Z) and #4325 (ffe643e7 -> a160f979,
~06:47Z); each cost one ciproxy run (~1 h) and a re-fire.
Options for round-end triage: (a) ciproxy tests LIVE when every extra commit is a
bot commit touching only tests/mutation_ledger/** and tests/mutation_budgets.json,
naming both shas; (b) the orchestrator's wake reads mint_loop REFUSE ... head moved
lines as a board line (it is silent today).
Not applied mid-round: (a) changes what the CI stand-in certifies.
