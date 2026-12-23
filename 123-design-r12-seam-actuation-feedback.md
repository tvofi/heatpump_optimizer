Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `design-r12-seam-actuation-feedback`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Designer: R12-SEAM-actuation-feedback

Your contract is `dev/governance/roles/designer.md` at origin/main; read it in full first, then `design-review.md`, which will judge the note.
`git fetch --unshallow --tags origin; git fetch origin plan/r12 handoff/r12-finder-cut`.

The group's brief: group `R12-SEAM-actuation-feedback` in `dev/audit/rounds/round12/plan/r11/wave-r12-groups.json` at the tip of `plan/r12`. Its
issues are 4402, 4403, 4404, 4405, 4654, 4728 and the class roll-up 4747. The harness of each finding is named in `INTAKE.json` and
`REVERIFY.tsv` on `handoff/r12-finder-cut`; read the finding and run its harness, not its summary. The prework branches `prework/r12/4402`,
`4403`, `4404` are blocked on exactly the questions below, and `4405` is an unreviewed delta.

Predecessor: `R12-SEAM-plant-laws`, pull request #4859, still open. Read the code at its head and name that SHA and origin/main's. Two more open
pull requests touch this seam: #4854 (actuation release) and #4843 (learners admission). Read their diffs; the note says what it relies on in each.

The note decides, with a measurement behind each decision:
1. What the flow set-point feedback loop may move, in which direction and by how much, on a controller that itself integrates the inlet.
2. What the arbiter books for a step, so that booked equals delivered.
3. How a step the pump cannot start is dropped instead of forced, a hot-water-only step on a tank above set-point less hysteresis included, and
   why the harness in 4404 rewards the unsound fix.
4. Frequency choice, and the heating leg of a step that serves both, under the same rule.
5. The D12 matrix rows the change touches, each with its behaviour, and the null control: an installation without these keys behaves exactly as
   before.

No budget raise, no new option without a finding that needs it, no change in `coordinator.py` beyond a call. A finding that no longer reproduces
at origin/main is closed with its number in the note.

Return: the note as one file on `refs/heads/design/r12-seam-actuation-feedback`, at most two pages, `node tools/policy/brief_lint.mjs` clean over
its paths, its commit message naming the head SHAs you read. If a stop in the contract applies, push the note with the stop as its first line.
Push nothing else, open no pull request. No host paths, no opinion on persons. Time box: 1 h.


Comms topic `design-r12-seam-actuation-feedback`