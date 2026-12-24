Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `r12-seam-plant-laws`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Refresh a built handoff: R12-SEAM-plant-laws

You are the fixer of `R12-SEAM-plant-laws`. Its code was built in an earlier wave and never opened; it now sits at `handoff/r12-seam-plant-laws` with main moved under
it. Bring it to a reviewable state; do not start over. Merge `origin/main` into that head (install the claim driver first:
`python3 tests/env_drift.py --install-merge-driver`), resolve each conflict by reading both sides' intent, then re-prove: re-run each issue's
failing test against the merge, re-execute the mutation proof, and check that main has not already fixed an issue another way (drop it then).

The group is L and has no approved design; the existing code counts as its prototype. Before touching it, write the design as `design.md` (seam, laws moved, readers of each, what is deleted, rejected alternative) and push it with `tools/audit/seat/bus.sh push-design R12-SEAM-plant-laws design.md`; then refresh the code to match it. A design reviewer reads the note beside your work and may send corrections through your inbox. Known conflicts: optimizer.py, tests/features_model.py. It gates actuation-feedback, solver-dhw-legs and R12-NZONE-PHYSICS.

Repository tvofi/heatpump_optimizer; call the owner tvofi. Read `CLAUDE.md`, `dev/governance/roles/fixer.md` and the rules it loads first,
then the group's entry (brief, carries, files, findings, after) in `git show 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912:dev/audit/rounds/round12/plan/r11/wave-r12-groups.json`
and its ADR in `ADRS.md` beside it (`git fetch --unshallow --tags origin; git fetch origin 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912`).

Scope: this group's issues and its carries whose finding is live at origin/main, inside the group's own seam. A carry that needs another
group's file or an unbuilt barrier is named in the body as `Carry: <GROUP>` with one line why, never half-built. The plan is under a second
review: if a carry's routing looks wrong, say so in the body and leave it. Every fix has a failing test first and a mutation proof, every
quantified claim a null control. Each feature or fix states its behaviour for every supported setup (no DHW, one zone, several zones, combi
tank, separate tanks, hybrid) with a cell per case that differs. No budget raise, no scorer edit: pay by improving code; if a raise is truly
the only way, stop and say so on the comms ref. `VERSION`, the manifest version, the release notes heading and both claim files stay as on
main unless `claim-files.md` requires a claim.

Speed: scoped always. Run only the affected suites (`GATE_SCOPE=auto`), independent ones in parallel, then the scoped prepr once at the end.
Hand off at the first clean prepr. Do not run `tests/mutation_table.py` over the whole diff; pin the guards you add as you add them, so the
CI pin lane has little to do.

Return: `handoff/r12-seam-plant-laws` fast-forwarded to your code head, and `handoff-body/r12-seam-plant-laws` through `tools/audit/seat/body_push.sh` with every
heading `.github/PULL_REQUEST_TEMPLATE.md` requires, the `Closes` lines true for what you built, and the prepr receipt line. The body
describes THIS group. Never open or comment on a pull request. No host paths, no tool names, no session links, no opinions.
