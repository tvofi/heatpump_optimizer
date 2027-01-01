Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Designer: des-4859-start-trim (R12-SEAM-plant-laws, critical path)

Repository tvofi/heatpump_optimizer. Read `CLAUDE.md`, `dev/governance/roles/designer.md`, `design-review.md` (which will judge your note) and
`dev/governance/rules/`, and follow them. Call the owner tvofi.
`git fetch --unshallow origin; git fetch origin design/R12-SEAM-plant-laws handoff/r12-fix-4859 handoff-body/r12-fix-4859`.

This is a DELTA to the approved note design/R12-SEAM-plant-laws 781b4e5dc1. The one question: how is a start above the supply ceiling trimmed before
the descent? Cause, from the fixer's body (BODY.md on handoff-body/r12-fix-4859, "For the owner"): refused heat warms nothing, so a start that holds
the slab at the ceiling gives L-BFGS-B a flat stretch; at a585cd63b72992d2d37ace6a5e67ced2a154927f six tests/stress.py scenarios take 1.86x to 2.06x main's solver steps, with the plan
identical in five and within 0.0011 kW in the sixth. Decided already: the cost is not accepted as it stands and no baseline is raised (doubled work
for the same plan is waste on Raspberry-Pi-class hardware).

Compare at least three: trimming the start onto the ceiling; a slope that is not flat above it; leaving it alone. Prototype each at a585cd63b72992d2d37ace6a5e67ced2a154927f and measure
steps, evaluations, objective and shipped plan on the six scenarios, plus two control scenarios that never reach the ceiling, which must not move at
all. Recommend one, with numbers. If none beats main's steps without changing a plan, say so plainly and price accepting the cost. The other laws in
the note stay untouched. No new option, no budget raise.

Return: the delta as a commit on refs/heads/design/R12-SEAM-plant-laws on top of 781b4e5dc1 (prototypes under proto/), `node tools/policy/brief_lint.mjs`
clean, at most one page added. No pull request. Time box 1 h 30 min; push a checkpoint after 45 min.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `des-4859-start-trim`