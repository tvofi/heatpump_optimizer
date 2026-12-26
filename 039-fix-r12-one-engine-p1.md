Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-one-engine-p1

Model: opus because it replaces the plant model's zone forks without moving plans.
Decision: whether the plant model can take a list of zones with every plan equal to the bit.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session. No home paths or account names in anything pushed. `git fetch --unshallow --tags origin` first. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any push. Publish the handoff ref and its body with tools/audit/seat/body_push.sh.

Base: 0edd535ee065552dd266c6c396f4fea42d8b31ac (refs/heads/handoff/r12-simplify-p08), the handoff head of R12-SIMPLIFY-P08, taken without waiting for its verdict: your branch holds its commits and cannot merge before it. If its review blocks it, its repair is yours to merge in: fetch that ref again before your handoff and merge it.

The group:
R12-ONE-ENGINE-P1 (split of R12-ONE-ENGINE, coordinator 26 December). Part 1, the list: the zone forks in zone_heat_losses, zone_loss_bases, house_heat_loss_base and envelope_thermal_mass; the display rows first (D1-141, 147 to 149, 152, 154); split_zones over the list. Plans must not move for any house: null. The four coordinator rows (stored_splits, read_groups, reanchored; D1-133, 415, 425, 426) are part 4's. Starts at the handoff of R12-SIMPLIFY-P08. Design: design/r12-one-engine 819eae91ebd7, approved (probe/design-review-r12-one-engine-819eae91-local 5de7b8d89d); section 4 holds the four parts. Acceptance, every part: the one-number rule of 25 December, per matrix row, in the independent plant; a null is equal to the bit. Rules: one rule for every supported house; no gate, threshold or branch that exists because one test row failed; no supported setup worse beyond the paired null; a row per setup of the combination matrix, or the reason it stays as today. The text and the comments the diff changes are written in the same pull request (ADR-R12-049). No stop date and no round 13: tvofi, 2026-12-25.

From the design review (probe/design-review-r12-one-engine-819eae91-local 5de7b8d89d, verdict.md), binding:
- Note 3: stored_splits, read_groups and reanchored (and judge rows D1-133, 415, 425, 426) go to part 4, where the coordinator is open. Do not take them; keep part 1 to the parameters, the display rows and split_zones. You touch no coordinator.
- Note 4: the lower floor has two names (legacy_zone_groups says lower, the learner says lower floor, store keys lower_floor_loss_ratio and lower_floor_loss_samples). A two-floor store must load, publish its ratio and save back with the same bytes; add the check.
- Note 8: the null covers the six coordinator golden scenarios (coord_*, one with two zones) as well as the 50.

Shared question: R12-SIMPLIFY-P11 (running) also edits thermal_model.py and zone_physics.py (one store law, the tank law, the buffer question); the zone forks in the four loss functions are yours, its removals are not. R12-SIMPLIFY-P09 starts on the same head in the solver files, which you do not edit. R12-ONE-ENGINE-P2 (the exact step) follows on your head.

Rules: a question another group owns stays theirs: name it in the body and do not build it. Every added mutation site pinned. Before the handoff: structure, typing (with mypy), comment, class and scope ratchets, the scripts your diff reaches, archscore before and after.

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

Handoff ref handoff/r12-one-engine-p1. No pull request.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-one-engine-p1`