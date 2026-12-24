Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fix review: R12-SEAM-store (critical path; NZONE-SCHEMA and the N-zone chain wait on it), at caae4689662dfa20871d07952f6189991513ec95

You are the Fix Reviewer. Read `CLAUDE.md`, `dev/governance/roles/fix-review.md` and `dev/governance/rules/` and follow them exactly: detached worktree at the
head, the finder's harness, block on code, tests and harness. Repository tvofi/heatpump_optimizer. Call the owner tvofi.
`git fetch --unshallow origin; git fetch origin refs/heads/handoff/r12-seam-store` (body on refs/heads/handoff-body/r12-seam-store if present). The pull
request is being opened; if opening moves the head only by a delivery row, review and name the live head.

FULL review of a store change. Cover, each with evidence: migration both ways; a downgrade; a corrupt and a missing store; the load order of two
stores; a restart in the middle of a write. Run the finders' own harnesses the group's findings name, and give a null control for every figure.

Publish: an orphan commit holding verdict.md and ev/ (no host paths) to refs/heads/probe/pre-seam-store-caae4689. verdict.md's first line is exactly
`Fix review: merge <head40>` or `Fix review: blocked <head40> <class>: <why>`. Then post DONE and end your session. Signing is a separate job.


The pull request is open: #4897, head 9b1737721e70e5b8b0a98a4bd69ba80608e42673 (the handoff caae4689 plus the opening's delivery row). Review that head and name it in the verdict.

A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-seam-store`