Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# pins-4897-new-sites: pin the new mutation sites of #4897's repair (critical path)

You are a fixer of tvofi/heatpump_optimizer, under dev/governance/roles/fixer.md; read it and CLAUDE.md. Call the owner tvofi. Do not wait for GitHub's autofix.
`git fetch --unshallow origin; git fetch origin main refs/heads/handoff/r12-fix-seam-store refs/pull/4897/head refs/heads/handoff-body/r12-fix-seam-store`; install the merge driver
(`python3 tests/env_drift.py --install-merge-driver`). On a local merge of 465a35b94dad675d6737d9fe873df7faba7aefb5 with #4897's live head 9b173772 and origin/main, run `tests/mutation_table.py --pin-killed`
for exactly the 12 new unpinned sites the body lists. Commit the pins (tests/mutation_ledger only, nothing else) on top of 465a35b94dad675d6737d9fe873df7faba7aefb5 and push to refs/heads/handoff/r12-fix-4897-pins.
Name every survivor with a proposed test. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before a handoff push. Open and edit no pull request. Post DONE with the head40 and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pins-4897-new-sites`