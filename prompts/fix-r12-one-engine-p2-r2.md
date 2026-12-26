## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=fix-r12-one-engine-p2-r2 model=pro
- Role/Topic: `fixer` / `fix-r12-one-engine-p2-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix-r12-one-engine-p2-r2`, `refs/heads/handoff-body/fix-r12-one-engine-p2-r2`

---

## Antigravity Cloud Migration Header (Wave 2)
- Push to the exact return ref specified in the brief below (overriding the generic `fixer` ref when the brief specifies `ciproxy/*`, `probe/pre-*`, or `design*`).
- Previous dead Claude seat snapshot SHA to inspect/resume from: `41606f00d3c4`

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-one-engine-p2-r2

Model: opus because it judges a physics step followed closed loop.
Decision: whether the exact step is no worse for a house that loses more than planned.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session. No home paths or account names in anything pushed. `git fetch --unshallow --tags origin` first. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any push. Publish the handoff ref and its body with tools/audit/seat/body_push.sh.

Start from 97df6db202d8407eccdf1c917e0003940bc45a38 (in refs/heads/handoff-wip/r12-one-engine-p2; BODY.md and BLOCKED.md on that ref hold the earlier round's figures and harness). Do ONLY this measurement, and merge R12-SIMPLIFY-P08's repaired head (refs/heads/handoff/r12-simplify-p08) when it is handed off. The files you change are the harness and the body; code only if a cure is needed.

RULING, 26 December: a house that loses more than planned counts, since real houses never match the plan. Judge it as the product runs it: the product's own loss learning and live correction on, re-planned every 30 min and every 2 h, settled start, eight draws per arm, houses 4 and 11 to 18 at 1.05 and 1.1 times the planned loss. Not worse beyond the null passes. If a row is still worse, put beside it the OLD step cut in 4 in the same followed day. Where the old step loses its lead when cut finer, the lead is its own error: the row passes and is named in the body with both figures. Where it does not, trace the cause (the valve draw first: the new step cut in 4) and make one general cure, with no threshold and no rule per house. If the product has no such correction for zone groups, say so with file and line; the cut-in-4 test then decides. No user can store zone groups yet, so this holds no release.

Handoff ref handoff/r12-one-engine-p2 with its body, published with tools/audit/seat/body_push.sh. No pull request.

Rules: a question another group owns stays theirs: name it in the body and do not build it. Every added mutation site pinned. Before the handoff: structure, typing (with mypy), comment, class and scope ratchets, the scripts your diff reaches, archscore before and after.

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

The design is the ground of this part, not only the roster row: design/r12-one-engine at 819eae91ebd7e64665214dadadceda30e9bc6f6d, approved (verdict probe/design-review-r12-one-engine-819eae91-local 5de7b8d89d); its section 4 holds the four parts, part 2 is the exact step. In every measurement: the one-number rule; the coordinator's own settings; a settled start in every test house; each house's settings proven read (the solved configuration is compared with the stored one, a key that is not read refuses the row, two different houses with identical results are printed as suspect); 30 s per house. Part 1's review may still move your base: merge the repaired head, never re-cut.

Handoff ref handoff/r12-one-engine-p2. No pull request.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-one-engine-p2-r2`
