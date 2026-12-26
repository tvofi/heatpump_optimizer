Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fixer: fix-merge-integrity-r1

Repository tvofi/heatpump_optimizer. Read `CLAUDE.md`, `dev/governance/roles/fixer.md` and `dev/governance/rules/` and follow them. Call the owner tvofi.

You repair the handoff handoff/r12-gov-merge-integrity, 4c25f7eebffe11527fd608d6d26e88c55822d411 (no PR yet). An adversarial review blocked it: verdict.md and ev/ at refs/heads/probe/pre-merge-integrity-4c25f7ee. Read all of it
(`git fetch --unshallow origin; git fetch origin handoff/r12-gov-merge-integrity probe/pre-merge-integrity-4c25f7ee`); every finding is yours to resolve or to answer with evidence, the block first
as a class (enumerate it, fix every member), then each note with its Carry line. If a finding needs tvofi's choice, stop on that one and say so in the body.

Update: the handoff is now open as PR #4885, head 20a66ae2683813fb571ad333fa5a5243ad09ba1c (the reviewed commit plus a main merge and the
delivery row). Start from pull/4885/head, not from the handoff ref. It carries a merge hold and touches policy and code-owned paths: keep its body's
hold statement, and merge nothing.

Failing test first, mutation proof, the finder's harness at both ends, a null control for every quantified claim. Merge current origin/main first: main's
class-ratchet red (N-swallowed-failure 56 > 54) was repaired by 0c3dbf01. No budget raise. Scoped only: export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1
before any prepr or handoff push. Open no pull request and push no PR branch.

Return: the commit on refs/heads/handoff/r12-gov-merge-integrity-r2 and the body on refs/heads/handoff-body/r12-gov-merge-integrity-r2.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-merge-integrity-r1`