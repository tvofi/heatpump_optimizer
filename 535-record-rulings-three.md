Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# record-rulings-three: three more owner rulings on the record branch

tvofi/heatpump_optimizer. Call the owner tvofi. `git fetch --unshallow origin; git fetch origin handoff/r12-record-rulings`; detached checkout of it (34047c93 or later). Pin identity:
hpo-fixer / 70032254+tvofi@users.noreply.github.com. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1. Open and edit no pull request.
In dev/programme/RULINGS.md, in the file's own format, add three entries dated 2026-12-23, each marked "as recorded", with no path, name or count beyond this text:
1. Cloud tests stand in for GitHub at every step, review start, mint, posting the signed verdict, approval and merge, when GitHub's own run is missing or was cancelled; a GitHub check that concluded failure still needs a named cause.
2. Wave 1's product group may land before its calculation-count results, and a minor speed regression is fixed in a follow-up pull request.
3. Host paths already published are removed where possible, the residuals are accepted, and a mechanical check prevents new ones.
Add nothing else and state no opinion. Commit, push to refs/heads/handoff/r12-record-rulings (fast-forward only), and update the body with tools/audit/seat/body_push.sh on
refs/heads/handoff-body/r12-record-rulings (start from the existing body). Post the new head40 and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `record-rulings-three`