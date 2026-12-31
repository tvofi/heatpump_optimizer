Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `design-r12-seam-actuation-feedback-r3`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

**Sibling sweep before you return**: for each defect you fix, run the issue's class rule or a grep that returns every place of the same shape, and give each one a disposition in the body with the command. Two of tonight's six blocked reviews were a fixed defect with an unfixed sibling.

# Designer, round 3: R12-SEAM-actuation-feedback

Contract: `dev/governance/roles/designer.md`; read `design-review.md` too. The note is `design.md` on `refs/heads/design/r12-seam-actuation-feedback` at
5444c5c1f64eaf68ee0cc85818142fa306706d89. The verdict is `verdict.md` on `refs/heads/design-verdict/r12-seam-actuation-feedback`: read it in full.
Round 1's points 2 to 5 are answered and settled; do not reopen them, nor the direction.

One revise point (`class-open`): with no settled running class, `duty_switch._newest_running` falls back to the planned draw, so the plan's own
charge counts as evidence that a charge is under way and the run opens. Answer it so that a plan is never evidence of itself: state what
counts as evidence when the class is unsettled for good (no power meter), and what the run does without any. Extend the drop harness with the
reviewer's cells (class unsettled, each mode as the run opens, main against spike) and quote them, with the settled-class cells unmoved as the
null control. Then enumerate every other reader of `_newest_running` and every place where a planned value stands in for a measured one in
this note's seams, one disposition each: this is the last round before a re-cut, so close the class, not the instance.

The two `decision: owner` items keep their defaults. Remove the tracked `__pycache__` file from the branch.

Return: push the revised note to `refs/heads/design/r12-seam-actuation-feedback` (fast-forward), never production code outside `spike.patch`.


Comms topic `design-r12-seam-actuation-feedback-r3`