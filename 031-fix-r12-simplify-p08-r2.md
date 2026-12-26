Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-simplify-p08-r2

Model: opus because it is solver work with an open cause.
Decision: does the shared continuation stay on two-floor houses, and with which general reason.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SIMPLIFY-P08, repair round, critical path. Post your comms INIT line first; publish DONE with the head40 and end the session. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any push. No home paths or account names in anything pushed. `git fetch --unshallow --tags origin` first.

Base: 9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901 (refs/heads/handoff/r12-simplify-p08). The review blocked it: refs/heads/probe/pre-simplify-p08-9e7ba119-local f5d0dc2b, verdict.md, read it whole.

(1) The harness re-plans every THREE hours; the product re-plans every 30 minutes by default and every 2 hours at most. Make the follow interval an argument, default 30 min, longest 2 h beside it, with the coordinator's own settings, each house's settings proven read and a settled start, and replay `floors_winter_cold`, `x2_10_winter`, `g2_direct_typ_cold`, the two shoulder/mild nulls and the combi rows of finding 2 (two floors with the slab piped direct, start 35 and 55 C) at loss 1.0, 1.05 and 1.1, eight draws, both trees. Report that table first.
(2) A row that is not worse beyond the null at BOTH supported intervals passes, and the body says that three hours was not a setting anyone has.
(3) A row still worse: name the cause by a trace. If it is that a deeper optimum rides the minimum more exactly and pays when the house loses more than planned, that is true of every better solver, so look first whether the product already covers it (the learned loss and the live correction between solves, which the harness may leave out) and put that in the harness if it does; only then a cure, one general reason for every house, never a margin for a row. If none is found, the two-floor descent stays as the base has it and the continuation applies where it is not worse by a physical reason (what is coupled), not by a list.
(4) Enumerate the d12 axis of finding 2 in the committed harness.
(5) Notes 4 and 5 of the verdict: the body's two figures.
(6) Finding 3, the 30 s of the zone-group houses, is NOT this group's bar any more: it moves to R12-ONE-ENGINE-CPU, and the release rule (no zone set-up in a release before those houses are at 30 s or less) stands as it is.

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

Handoff ref handoff/r12-simplify-p08 (a new head on top) with its body (tools/audit/seat/body_push.sh). No pull request.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-simplify-p08-r2`