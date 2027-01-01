Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer (production), under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Use a sonnet-level effort: mechanical work.
PR #4872: `git fetch --unshallow origin; git fetch origin main refs/pull/4872/head handoff-wip/r12-pins-4872-1of2 handoff-wip/r12-pins-4872-2of2` (69a95f95 and ad6e6f74).
On #4872's head: apply both finished pin shards; shard 1 left one site unmeasured, so measure it (kill it with a test, or record it as the table's rules allow). Then merge origin/main
(install the merge driver first: `python3 tests/env_drift.py --install-merge-driver`; structure budgets are re-measured, never raised; VERSION, manifest, release notes and claim files stay byte-identical).
Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push, unset both before a self-test. Push the head to refs/heads/handoff/r12-fix-4872 and the body to
refs/heads/handoff-body/r12-fix-4872 with tools/audit/seat/body_push.sh, starting from the live PR body. Open and edit no pull request. Post DONE and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-4872-pins-merge`