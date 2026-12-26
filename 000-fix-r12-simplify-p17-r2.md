Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-simplify-p17-r2

Model: sonnet because two repairs are spelled out.
Decision: whether the process view simplification may be reviewed for merge at a new head.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Repair round of PRODUCTION group R12-SIMPLIFY-P17. Post your comms INIT line first; publish DONE with the head40 and end the session. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any push. No home paths or account names in anything pushed. `git fetch --unshallow --tags origin` first.

Base: a0da6e4118a97e2afd0b6ac0aa26412d3d3454b7 (refs/heads/handoff/r12-simplify-p17; it holds P16's commits, do not merge main). The review blocked it: refs/heads/probe/pre-simplify-p17-a0da6e41-local f2829105, verdict.md, read it whole. Body so far: refs/heads/handoff-wip/r12-simplify-p17-body.

(1) Finding 1: the tee stands above the hot-water circulation pump's inlet again, so the pipe is straight into the pump; add the check that a pipe meets its port square to the port's face over all plants, with mixing_valve.a repaired or named as old; a before and after picture of a plant with a circulation pump.
(2) Finding 2: without the payload field other_inlet the saved pipes stay drawn and nothing throws; a check with a plant that lacks it. Failing tests first for (1) and (2).
(3) Notes 3 and 4: the body says that the 4-way valve's assumed state changes in the two joined-tank plants, and that the charging pump's outlet pipe takes the boiler's reading.
(4) Note 6: add pictures with a circulation pump, a hybrid source, cooling, dark theme and a phone's width under dev/audit/rounds/round12/P17/pictures.
body_push.sh refuses the body until P16 is in main: keep it on handoff-wip/r12-simplify-p17-body and say so in DONE. Note 5 (the combi store as one tank) is not yours: it waits for another group.

THE COORDINATOR'S ORDER for this repair, binding, adds to the above:
(a) The circulation pump's pipe enters and leaves along the pump's axis in every plant that has one, by the general shape rule, with no branch for that pump.
(b) The plumbing editor works without other_inlet.
(c) For the joined-tank plants whose 4-way valve text goes from "Open C + AB" to "Open B + AB": say which is physically right from the plant's pipes and why. If today's text is right, restore it; if the new one is, keep it and name it in the body as a corrected fault.
(d) The body names the orange charging-pump outlet with its reason.
(e) A check over all 992 cells that a pump's pipes meet it on its axis, red on a0da6e41.
(f) Before and after pictures again for the same eleven plants, plus two with the hot-water circulation pump and the two joined-tank plants whose valve text changes. Your DONE line names the picture paths.

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

Handoff ref handoff/r12-simplify-p17 (a new head on top). No pull request.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-simplify-p17-r2`