Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `fix-4855-rebuild-r1`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fixer: resolve #4855 (R12-SEAM-inputs-freshness) onto the batch tree

Contract: `dev/governance/roles/fixer.md`; read `fix-review.md` and `ci-autofix.md` too.

Base: `refs/heads/batch/r12-w1b` = `da7d20be5edd0dacec41f8c16ef4565ab7d79b22` (`git fetch origin refs/heads/batch/r12-w1b`; if the ref moved, still use that sha). It is the batch tree
that lands next; do not wait for it to reach main. Use it wherever a command wants a base. Push nothing to the pull request's branch or to batch/, and
open or edit no pull request. Commits as above.

Tests: union-merge every test script both sides added to; keep both sides' checks and drop none. Re-record structure budgets and closures from the tool,
never by hand; a raise in any `*_budgets.json` stops and is reported. Run the finders' harnesses from the pull request body (`gh pr view <n> --json body`),
unmodified, at BOTH ends (BASE and your head), with each harness's null arm, and report the numbers. Run `tests/structure.py`, `tests/entities.py`, the
drivers of the files you touch and `python3 tools/audit/classes/ratchet.py`. Pin with `mutation_table.py --pin-killed` the sites you add or edit.

Pull request #4855, live head 38001a33485fe6f0278296c329ad275073fd14ec; it has no review yet. Merge that head into BASE. A trial merge conflicts in:

| file | conflict hunks |
|---|---|
| custom_components/heatpump_optimizer/config_flow.py | 1 |
| custom_components/heatpump_optimizer/coordinator.py | 3 |
| custom_components/heatpump_optimizer/inputs.py | 1 |
| custom_components/heatpump_optimizer/quiet_windows.py | 2 |
| dev/audit/config/class_ratchet.json | 1 |
| tests/features_inputs.py | 1 |
| tools/audit/classes/n_staleness.py | 1 |

Keep both sides' behaviour; the design is `design/r12-seam-inputs-freshness-r3` (9cbd4e89a7). Re-read `n_staleness.py`'s seam count and the class
ratchet from the merged tree, never by hand. #4873 changes the same two audit files and is not in BASE: note in your report which of your lines it will meet.
The old body's `N-stale-step-actuation` 31 against 30 red (#3764) must be answered or repaired.

Return: `refs/heads/handoff/r12-fix-4855-rebuild` and the full replacement body as `BODY.md` on `refs/heads/handoff-body/r12-fix-4855-rebuild`, with a `## Red checks` section
that still names every check the old body names. Make the handoff head a fast-forward of the pull request's live head: one merge commit whose parents are
that head and your rebuilt commit and whose tree is exactly your rebuilt tree, so the later push needs no force. Report both shas.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-4855-rebuild-r1`