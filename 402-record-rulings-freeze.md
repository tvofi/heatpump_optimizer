Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

tvofi/heatpump_optimizer record job (haiku). One commit on top of the current tip of refs/heads/handoff/r12-record-rulings; open and edit no pull request.
Add the owner's ruling of 2026-12-23 to dev/programme/RULINGS.md, in the form of the neighbouring entries (date, the quote verbatim, a one-line reading of what it decides). The two quotes, verbatim:
"from now on, round 12 has an instrument freeze. All non production code changes that is already in the plan stays, but any new ones not in the plan is fixed with a local overlay and a round end proposal is filed."
"to keep your context from compacting to often, you might offload handling the merges to a standing merge seat and dispatches to a dispatch seat (only if needed and helpful)."
The record states only what is decided, no opinion about anyone. Change nothing else. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before the handoff push. Push to refs/heads/handoff/r12-record-rulings (a fast-forward; fetch first). Post DONE and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `record-rulings-freeze`