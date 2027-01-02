Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-outside-why-now (group R12-OUTSIDE-REPORT-LEARN-WHY, part 2)

Model: opus because the explanation must follow the plan's objective and touches the solver's output.
Decision: whether "why now" tells the real reason of a heating run.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session. Publish the handoff ref the brief names and its body with tools/audit/seat/body_push.sh. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. No home paths or account names in anything pushed.

Source: an outside user's report received through tvofi. No personal data exists in this brief; ask for none.
Base: 32ae616ba0b6417f140332b352d3b14cf1afbd12 (batch D1) merged with main; batch D2 rebuilds the solver beside you, so touch optimizer.py as little as you can and name each touched function in the handoff.
Fault: the rows of why_now are price, comfort floor, room lift, mould guard, away, forecast. The comfort floor row compares the rooms' average with the floor NOW. When one zone would fall below its floor LATER, the plan heats early and dear, rightly, but every row points to idle and the reason reads "scheduled". Reproduced on a synthetic house on all three versions: two zones, no valve, 500 L, away 18 C without a return time, rooms 21.3 and 21.4, outdoor 4 C, afternoon 3.00 kr, night 2.33, next midday 2.06 to 2.20.
Wanted: the rows come from the plan's own objective. Take the current run out of the plan, play the rest without solving, publish the difference per objective term and name the zone that drives it. A prototype gave: energy -28.7, floor penalty +1427.9, comfort -83.2, over maximum -42.5: the floor of the upper zone. The reason "scheduled" goes where a later floor is the cause. Prefer replacing the present rows by this one judgement over adding a row beside them; say what each deleted heuristic row did.
Also for hot-water runs and for a mix, for one zone, two zones and zone groups. An idle step: say what the plan would lose or gain by heating now only if the same judgement gives it for free.
Failing test first: the synthetic house shows the heating reason with the zone. Null: a house that heats at a cheap hour keeps price as its reason; plans, writes and costs are byte-identical on every golden.
Cost: one or two simulations per solve, no new solve; measure the added time as a share of a solve and put it in the body.
Card and sensor texts in all languages, plain words ("Heating now so the upper floor stays above 18 C tomorrow afternoon").
Rules: simple and general, no special case per house, nothing worse in any supported setup; structure, typing, comment and class ratchets before the handoff; every added mutation site pinned. Handoff ref handoff/r12-outside-why-now, body says "reported by an outside user".

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

Comms topic `fix-r12-outside-why-now`

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-outside-why-now`