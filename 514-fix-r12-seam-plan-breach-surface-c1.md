Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `fix-r12-seam-plan-breach-surface-c1`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

**Sibling sweep before you return**: for each defect you fix, run the issue's class rule or a grep that returns every place of the same shape, and give each one a disposition in the body with the command. Two of tonight's six blocked reviews were a fixed defect with an unfixed sibling.

# Fixer: R12-SEAM-plan-breach-surface (size S, high): a plan that must breach the comfort floor says so

Your contract is `dev/governance/roles/fixer.md` at origin/main; read it and `CLAUDE.md` in full first. Start from origin/main on a new branch.
You push refs only, never a pull request.

## The defect (finding D6-s6-01, verified high)
With the fuse guard on, a cold day and a heavy house load, the live plan falls up to 5.5 C under the comfort floor and no entity, notice or
event says so. `optimizer.py` already computes the figure (the breach reports beside `power_cap_breach_c`); the live payload and the entities
drop it, and only the what-if reads it. The option's own help text already promises that the plan says so on its sensors.
Evidence: `refs/heads/handoff/audit-r12-verify-d6-late` at fe0be59819 (`VERIFY.json`, `harnesses/s6lead/v_fuse.py`) and
`refs/heads/handoff/audit-r12-find-d6-s6` (the finder's `fuse_breach_surface.py`). Run both at your base and at your head.

## Shape
- Carry the breach through the typed payload to the plan sensor's attributes, and raise one repair through `issues.set_issue` when it is above
  0.5 C, cleared when the plan recovers, namespaced per config entry, translated in all six languages.
- Cover everything the breach report covers, not only the fuse: a mode block and a quiet Off window use the same figure, and the hot-water floor
  breach is not published either. State which cause applies when the code knows it; do not name a cause it cannot tell.
- No second computation of the figure and no second threshold: one owner, read by both surfaces. Correct any help or doc sentence your change
  makes false or incomplete.
- `coordinator.py`, strings and translations are also touched by #4851 and #4860. Keep your edits there small; you merge after both.

## Failing test first
One whole coordinator cycle in a cell of `v_fuse.py` that breaches (4 of 10 do), asserting that both the published data and the notice name it.
Today 0 of 4.

## Null controls
Guard off: no key and no notice. Guard on without a breach: no notice. A recovered solve clears the notice. A second config entry never clears the
first one's notice. Golden fixtures stay unchanged, because the key exists only while a cap is in force.

## Combination matrix (D12)
One zone and two; no valve, throttling valve, slab shunt; hot water on and off; modulating and on/off compressor; each against fuse cap, mode
block, quiet Off and no cap. Say per cell what is published, and which cells you did not run.

## Return
Mutation proof and pins for every site you add (`--pin-killed` on your own head), the scoped gate, and `tests/structure.py` and
`tests/entities.py` green without raising a budget; if only a raise would do, stop and say so in your comms log. Push to
`refs/heads/handoff/r12-seam-plan-breach-surface` with the body in `BODY.md` on your comms ref, following `.github/PULL_REQUEST_TEMPLATE.md`,
then write DONE with the head. Make no GitHub REST call before 06:46Z on 23 December, and few after.


Comms topic `fix-r12-seam-plan-breach-surface-c1`