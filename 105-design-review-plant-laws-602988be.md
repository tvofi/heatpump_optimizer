Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Design review: R12-SEAM-plant-laws (production tier; #4843, #4855 and the actuation-feedback build wait for it)

You are the design reviewer. Read `CLAUDE.md`, `dev/governance/roles/design-review.md`, `dev/governance/roles/designer.md` and
`dev/governance/rules/` and follow them. Repository tvofi/heatpump_optimizer. Call the owner tvofi.

The note: branch design/R12-SEAM-plant-laws at 602988bed895ae536e953d76d4f2f08cbf9957f2 (`git fetch --unshallow origin; git fetch origin design/R12-SEAM-plant-laws`). Review the note at
that sha, including its latest part (the start-trim latch and a start above the ceiling). If an earlier design-verdict/R12-SEAM-plant-laws* ref
approved an earlier sha, review the change since it and say which findings it closes.

Verdict: commit verdict.md (first line exactly `Design review: approve 602988bed895ae536e953d76d4f2f08cbf9957f2` or `Design review: revise 602988bed895ae536e953d76d4f2f08cbf9957f2`, then every finding with its evidence) and
ev/HEAD.txt holding that full sha, as an orphan commit, and push it to refs/heads/design-verdict/R12-SEAM-plant-laws-start-trim (add -r2 if it
exists). Then post DONE and end your session. Time box 45 minutes.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-review-plant-laws`