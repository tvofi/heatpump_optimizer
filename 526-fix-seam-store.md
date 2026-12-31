Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `fix-seam-store`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---
# Fixer: R12-SEAM-store (critical path)

You are the fixer of `R12-SEAM-store`, the next group on the critical path. Repository tvofi/heatpump_optimizer; call the owner tvofi. Read `CLAUDE.md`,
`dev/governance/roles/fixer.md` and the rules it loads, then the group's entry in `dev/programme/rosters/wave-r12-groups.json` on
`refs/heads/handoff/audit-r12-roster` and ADR-R12-003 in `dev/audit/rounds/round12/plan/ADRS.md` on `refs/heads/plan/r12`.

**Start now, stacked.** The group's one predecessor, R12-SEAM-kernel-time, is pull request 4808 at cfd6c77fc547bbcf96dfb4e1c96b83611880307f: reviewed
`merge`, its tests nearly done. tvofi ordered that critical-path groups never wait, so branch from that head, not from main. When 4808 is on main
(check at every heartbeat) merge `origin/main` in (first `python3 tests/env_drift.py --install-merge-driver`). If 4808's head moves instead,
merge the new head. Your diff is what your branch adds over 4808: never touch its files for its own sake.

**Scope.** Issues 4480, 4481 (4482 merged in), 4483, 4486, 4496, and the class roll-up 4757 (N-future-instant). A load admits a record whole or
refuses it loudly: a missing indexed key raises no setup failure; instants ahead of the clock (ISO and epoch) are bounded at load; scrubbed
leaves and unreadable grids log once; a loader's read failure never saves its default over the record. Re-verify each issue at your base first: one
that does not reproduce is closed with its number, not built. Starting points: `prework/r12/4496` (READY) and `prework/r12/4480` (no status line:
read it as an unreviewed delta). The class count comes from `tools/audit/classes/ratchet.py`; quote it at both ends, raise nothing.

**Neighbour.** R12-SEAM-cycle-lifecycle changes when loads and saves run at unload (design note on `refs/heads/design/r12-seam-cycle-lifecycle`; its rule: a
load is never cancelled while a save may wait for it). You own what a load admits and what a failed read may write. Keep to that line; if a fix
needs the other side, name it as `Carry: R12-SEAM-cycle-lifecycle`.

Every fix has a failing test first, a mutation proof and a null control. State the behaviour for every supported setup where a case differs (no DHW, one
zone, several zones, combi tank, separate tanks, hybrid), and for a store written by the last release: an existing install must load unchanged.
No budget raise: pay by improving code; if a raise is truly the only way, stop and say so on the comms ref. Leave `VERSION`, the manifest version,
the release notes heading and both claim files as on main. Only the affected suites, in parallel; pin the guards you add as you add them; no
full-diff `tests/mutation_table.py`.

Return: `refs/heads/handoff/r12-seam-store` at your code head and `refs/heads/handoff-body/r12-seam-store` through `tools/audit/seat/body_push.sh`, with every
heading `.github/PULL_REQUEST_TEMPLATE.md` requires, true `Closes` lines and the prepr receipt. The body says it is stacked on 4808. Open and
comment on no pull request. No host paths, tool names, session links or opinions.


A review's ev/ holds at least one file naming the full head SHA its verdict names (the bus refuses it otherwise).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-fix-seam-store`