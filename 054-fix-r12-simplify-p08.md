Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-simplify-p08 (group R12-SIMPLIFY-P08, from R12-OWNER-SPECIAL-CASE-AUDIT)

Model: opus because it changes how the solver converges.
Decision: which special cases of round 12 leave the product, by the owner's order of 25 December: an added special case stays only if it improves something markedly and has a sound reason against the objective function.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session. Publish the handoff ref the brief names and its body with tools/audit/seat/body_push.sh. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any push. No home paths or account names in anything pushed. `git fetch --unshallow --tags origin` first.

Source: audit/r12-special-cases-judge b752a0e03207 (VERDICT.md, decisions.tsv, column group = P08; logs and tools there). Read those rows and VERDICT.md's proof bullet for P08 first; the part reports are audit/r12-special-cases-a1 to -a7 with their patches.
Base: 1a1ffae66528975692628821187f5be7e50d9f2c (refs/heads/probe/d2-gate), batch D2's final CANDIDATE, not yet merged. Build on it; when D2 is merged, merge main in and re-run your proof before the handoff (ask by comms if it is not merged when you are otherwise done).
Files: `optimizer.py`, `dhw_charges.py`, `zone_solver.py`, `fd_gradient.py`.
What goes (judge): `known_build`, `walk_to_shortfall`, the work limit, `_start_anchor`, the second memo (W1), the forms kept for old digits; one continuation, shared by floors AND groups. Patch: a7 `apply_cuts.py` for about a third.
RELEASE CONDITION, say in the body whether it is met, with the figures: no release opens the zone setup flow before your shared continuation for floors and groups is in AND the slowest zone-group house (39 s on the Mac, 33 to 43 s on the box) solves within 30 s on the box. You go first of the simplify groups for that reason.
Owners beside you: solver leftovers are P09 (after you); CPU and memory of the engine are R12-ONE-ENGINE-CPU (starts at your handoff and takes only what you leave: list what you leave); the layered combi store deletes the combi node code (R12-OWNER-COMBI-LAYERED part 1): leave it.
NO OVERLAP (tvofi, 25 December): you edit only your files, for your rows. A question another group owns stays theirs: name it in the body and do not build it.
Rules: remove and merge only; no new threshold, gate, flag or per-house rule; one question has one owner. What the judge marked KEEP or KEEP-IF stays, also when it looks alike. If a removal makes a supported setup worse beyond the null spread, leave that row in and report it with the numbers. Tests that pin a removed rule change with it and are named. Before the handoff: structure, typing (with mypy), comment, class and scope ratchets, the scripts your diff reaches, archscore before and after, lines and branches removed. Every added mutation site pinned. 

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

Handoff ref handoff/r12-simplify-p08; the body lists each removed rule in one line with what decided it. No pull request.

Comms topic `fix-r12-simplify-p08`

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-simplify-p08`