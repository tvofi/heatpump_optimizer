Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `fix-two-handoffs`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fixer: finish two handoffs that stopped short

Contract: `dev/governance/roles/fixer.md`; read `ratchet-budgets.md`, `claim-files.md` and `.github/PULL_REQUEST_TEMPLATE.md` too. Neither group has
a pull request. Read each group's roster entry first (`jq` over `dev/programme/rosters/wave-r12-groups.json` on `handoff/audit-r12-roster`).

1. R12-GOV-POLICY-DEDUP, `refs/heads/handoff/r12-gov-policy-dedup` (6d3bbb1beb): it conflicts with main in
   `dev/governance/roles/fix-review.md`. Merge `origin/main` in, keep both sides' clauses, and read the merged file back for each. Main's side came
   with #4838 (the three-round rule's class-ratchet exemption): it must survive word for word. Re-measure the policy budgets on the merged tree;
   raise no cap. This is policy: the body states what a seat must do differently, or that nothing changes.
2. R12-HARN-D15-INPUTS, `refs/heads/handoff/r12-harn-d15-inputs` (62f5f4dddd): it has only a body on a handoff-wip ref, and most of its added
   lines are not on main. Establish whether the work is finished against its roster brief. If it is, write the full body with evidence at both
   ends; if not, finish it when that is under an hour, else return what is missing.

For each: `prepr.sh` scoped, and return `refs/heads/handoff/<group>` plus the full body as `BODY.md` on `refs/heads/handoff-body/<group>`, naming the
tip. The two are independent: return the first before you start the second. Open no pull request.


Comms topic `fix-two-handoffs`