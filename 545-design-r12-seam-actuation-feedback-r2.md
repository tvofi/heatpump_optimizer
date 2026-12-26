Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `design-r12-seam-actuation-feedback-r2`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Designer, round 2: R12-SEAM-actuation-feedback

Your contract is `dev/governance/roles/designer.md` at origin/main; read it in full, then `design-review.md`.
`git fetch --unshallow --tags origin; git fetch origin plan/r12 handoff/r12-finder-cut design/r12-seam-actuation-feedback design-verdict/r12-seam-actuation-feedback`.

Round 1's note is `design/r12-seam-actuation-feedback` at 738a563d039e6f3a2cd4ebdaad29d1c13dd018ed. The verdict is `verdict.md` on
`design-verdict/r12-seam-actuation-feedback`: `revise`, five points. Read both in full. Everything under "Checked and accepted" stands: do not
redesign it. Resume the note and answer each of the five points:

1. A run also opens on the charge-under-way reading the solve uses; add the table row the reviewer names.
2. One place yields the effective plan, read by `_arbitrate` and `_lead_mode`; decide and state what `step_supply` does; add the power-switch row.
3. On Return the controlled temperature is the pump-loop return only, or the law removes a constant offset. Choose by measurement.
4. Extend the harness with the missing arms and run them now, not as a plan: sensor offset of plus and minus 1 K, a fixed-speed start
   programme, supply moving with the draw, and two planned runs. Acceptance for the known limit: at most one extra start over both runs. If it
   repeats on the second run, report it as `decision: owner` with both numbers.
5. Trace all 12 call sites of `_commanded_split`, or apply the drop only in `_command_frequency` and `_freq_view`. State the elapsed interval,
   the boost, disinfection and experiment actions, and pump duty Off.

Also answer the reviewer's question 3 with a net line count per file against `tests/structure_budgets.json`, payments named, no raise.

Main moved: #4811 merged as a1e6856484. Re-read the code at origin/main and at the live heads of #4859, #4854 and #4843, and name the four SHAs.

The open owner decision keeps its default: no feedback loop where the controlled temperature is not read. The inactive loop is then visible: the
option text and the supply-sensor text say the sensor is needed on Flow, and one attribute or diagnostic says why the loop is off. The note says
4747 stays open for those installations.

Return: the revised note, at most three pages, as a new commit on `refs/heads/design/r12-seam-actuation-feedback` on top of 738a563d (never a
force push), with a short table: verdict point, answer, where in the note. `node tools/policy/brief_lint.mjs` clean over its paths. Push the
harness arms beside the note. No production code, no pull request, no host paths, no opinion on persons. Time box: 75 min.


Comms topic `design-r12-seam-actuation-feedback-r2`