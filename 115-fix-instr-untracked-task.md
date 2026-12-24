Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `r12-instr-untracked-task`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.


GitHub's API quota is shared by every seat: read through git, make at most a few dozen API calls in all, never loop over runs, checks or pull requests.

---

# Fixer: R12-INSTR-UNTRACKED-TASK (critical path: the merge of R12-SEAM-cycle-lifecycle waits for it)

Your contract is `dev/governance/roles/fixer.md` at origin/main; read it in full first. `git fetch --unshallow --tags origin; git fetch origin plan/r12`.
Base: origin/main (11aa1bc382 or newer); #4839 is merged, so its fail-closed enumerator contract and `class_ratchet.json` rows are there.

Build the group `R12-INSTR-UNTRACKED-TASK` exactly as its `brief` and `architect_note` in
`dev/audit/rounds/round12/plan/r11/wave-r12-groups.json` at the tip of `plan/r12` say, with ADR-R12-045 in `ADRS.md` there. One correction: the
texts of D1-s1-71 and D1-s1-05 are readable now, `FINDINGS.md` at 8b5cf8ff2e7fe881f1d8d140c2c7cd184d6e7286 (`design-input/r12-seam-cycle-lifecycle`). So do confirm that the sites
they name (`early_cutoff.py`, `boost.py`, `fault_log.py`, `pump_arbiter.py`, `scenario_offer.py`) are on the enumerator's list at your base, and
print both the list and every spawn left out with the owner that drains it. No product file changes.

Return: `refs/heads/handoff/r12-instr-untracked-task` with the pull-request body as `BODY.md` on `refs/heads/handoff-body/r12-instr-untracked-task`
(template `.github/PULL_REQUEST_TEMPLATE.md`), after a scoped prepr. Log `DONE returned: <sha>`. Open no pull request. No host paths. Time box: 1 h 30 min.


Comms topic `r12-instr-untracked-task`