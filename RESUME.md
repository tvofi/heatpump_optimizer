# R12-GOV-selftest-policy, for the orchestrator

Two items for the roster row of R12-CLASS-CLOSE-GOV. The body could not route them: the carry check reads the round from main, which holds no round-12 roster yet.

1. `.claude/hooks/pre-bash.sh` allows `git -C "" pull` in the orchestrator's checkout. The parser drops the empty argument, so `-C` takes `pull` as its directory. It needs a production change to the hook.
2. The other self-tested scripts in `tools/pr` and `tools/policy` were not swept for refusals no row reaches; `prepr.sh` and `app_approve.sh` are the largest.

For tvofi's review: `ledger-growth` changes what a seat may do. The body says so first.
