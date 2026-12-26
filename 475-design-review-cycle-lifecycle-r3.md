Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

# Design review, round 3 (last): R12-SEAM-cycle-lifecycle (critical path)

You are the design reviewer. Read `CLAUDE.md`, `dev/governance/roles/design-review.md`, `dev/governance/roles/designer.md` and `dev/governance/rules/`
and follow them. Repository tvofi/heatpump_optimizer. Call the owner tvofi.

The note: branch design/r12-seam-cycle-lifecycle at 3dfeec06887dcb84b84404d625139db5932e22d0, a fast-forward over fff1dcd565
(`git fetch --unshallow origin; git fetch origin design/r12-seam-cycle-lifecycle design-verdict/R12-SEAM-cycle-lifecycle-r2 handoff-wip/r12-design-cycle-lifecycle-r2-proto`).

This is a DELTA review: `git diff fff1dcd565 3dfeec06887dcb84b84404d625139db5932e22d0`, judged against the one class-open point of the round-2 verdict
(design-verdict/R12-SEAM-cycle-lifecycle-r2, 353195359aba): LegionellaGuard._drive_switch's turn-on needs an in-flight block. Check too that the
enumeration of in-flight actuator writes is complete (that no write of the same class is left without a block). The note departs from the r2
verdict on purpose in one place: pump_mode.write_mode gets a block, because it writes the same select the unload hands back; judge it.

The designer's pointers: main is still read at 6502411cdb45. Prototype: handoff-wip/r12-design-cycle-lifecycle-r2-proto at 3c8c20786cf5 plus
proto/revision3.patch from the design ref. Enumerator: proto/actuator_writes.py. Probe: proto/write_probe.py, copied beside the prototype's
unload_probe.py; arms disinfect, disinfect_null, handler, supply_on, mqtt, mode, restore. Run probes with `python3 -u`: they end with os._exit,
so output through a pipe is lost otherwise.

Verdict: commit verdict.md (first line exactly `Design review: approve 3dfeec06887dcb84b84404d625139db5932e22d0` or
`Design review: revise 3dfeec06887dcb84b84404d625139db5932e22d0`, then every finding with its evidence) as an orphan commit and push it to
refs/heads/design-verdict/R12-SEAM-cycle-lifecycle-r3. Include ev/HEAD.txt holding that full head SHA. Time box 45 minutes.
Also required: run the finders' own harnesses (handoff/audit-r12-find-d14-s1 and -s3, and any harness the group's finding texts name) and the own_reload arm of unload_probe on the revision-3 patch yourself, since the designer did not; give each reading. Save the verdict as lowercase `verdict.md`. State in it, as the order to the fixer: if this verdict is a third revise, the designer re-cuts.



A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r12-seam-cycle-lifecycle`