## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-seam-learners-admission model=pro
- Role/Topic: `fixer` / `r12-seam-learners-admission`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-learners-admission`, `refs/heads/handoff-body/r12-seam-learners-admission`

---

# Task: Fix Round 12 group `R12-SEAM-learners-admission`

Read `CLAUDE.md`, `dev/governance/roles/fixer.md`, and `ADR-R12-005` in `dev/audit/rounds/round12/plan/PLAN.md` (and `INTAKE.json` / `REVERIFY.tsv` on `origin/handoff/r12-finder-cut` if present).
Start from current `origin/main` and integrate `origin/prework/r12/4457` (`READY` — starting point per `ADR-R12-020`, re-based and re-verified at current `origin/main`).
Push your return to:
- `refs/heads/handoff/r12-seam-learners-admission` (commit)
- `refs/heads/handoff-body/r12-seam-learners-admission` (containing `BODY.md`)

## Group spec
- **Group**: `R12-SEAM-learners-admission` (`size=M`, `severity=high`, `lane=CORE`, `after=[]`)
- **Issues**: `#4444, #4456, #4457, #4697, #4698, #4722`, plus class roll-up **`#4760`** (`R12-N-restart`, closes if all members land and enumerator/sweep reads 0 per `ADR-R12-029`).
- **Classes**: `I1`, `N-restart`, `N12-reset-scope`, `P2`
- **Primary files**: `climate.py`, `comfort_learning.py`, `coordinator.py`, `learning_freeze.py`, `accuracy.py`, `tests/entities.py`, `tests/features.py`, `tests/features_actuation.py`, `tests/features_model.py`, `tests/harness.py`, and `tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.CMP_BOUND.1b2d9dbb.json`.
- **Brief**: `learning_freeze` is the one predicate on which interval a learner takes: the setpoint override goes through it, a hybrid source owning DHW freezes the PLANT-kind tank learners, a thermostat override reaches the comfort learner after a reload, an armed experiment survives a restart, and a learned-values reset clears the room-source coefficient.

## Rules & Requirements
1. Re-verify every finding at current `origin/main` first; any `NOT-REPRODUCED` issue is recorded with its number.
2. Follow `fixer.md`: failing test first, mutation proof, finder's harness at both ends, null control for every quantified claim.
3. For `#4760` (`R12-N-restart`): run `tools/audit/classes/ratchet.py` (or the cited sweep if no enumerator covers it) and include its exact result in `BODY.md`.
4. Update `P2 owners` in `tests/entities.py` if any rule/symbol moves. Check `R10 N-log-flood barrier` for any warning added.
5. Never touch `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or golden claim files.
6. Run `tests/structure.py`, `tests/entities.py`, relevant `tests/features*.py`, `tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`, and `tools/audit/seat/ref_privacy.py --check --ref HEAD`.
7. Keep `BODY.md` complete with all 8 required template headings (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`), zero host paths, no opinions, and no `Co-Authored-By`.
