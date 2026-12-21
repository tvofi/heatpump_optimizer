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
HPO_SEAT_KEY: role=fixer group=r12-seam-learners-dhw model=pro
- Role/Topic: `fixer` / `r12-seam-learners-dhw`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-learners-dhw`, `refs/heads/handoff-body/r12-seam-learners-dhw`

---

# Task: Fix Round 12 group `R12-SEAM-learners-dhw`

Read `CLAUDE.md`, `dev/governance/roles/fixer.md`, and `ADR-R12-005` in `dev/audit/rounds/round12/plan/PLAN.md` (and `INTAKE.json` / `REVERIFY.tsv` on `origin/handoff/r12-finder-cut` if present).
Start from current `origin/main`.
Push your return to:
- `refs/heads/handoff/r12-seam-learners-dhw` (commit)
- `refs/heads/handoff-body/r12-seam-learners-dhw` (containing `BODY.md`)

## Group spec
- **Group**: `R12-SEAM-learners-dhw` (`size=M`, `severity=high`, `lane=CORE`, `after=[]`)
- **Issues**: `#4434, #4587, #4647, #4669, #4670, #4726`, plus class roll-up **`#4756`** (`R12-N-event-misattribution`, closes if all members land and enumerator/sweep reads 0 per `ADR-R12-029`).
- **Classes**: `I1`, `N-confounded-learner`, `N-event-misattribution`, `N12-sampled-event-miss`, `N12-unscaled-threshold`
- **Prework**: `origin/prework/r12/4670` and `origin/prework/r12/4587` (both have no `STATUS` line — treat as unreviewed deltas and re-verify before reusing any part).
- **Primary files**: `dhw_learning.py`, `draw_range.py`, `coordinator.py`, `heat_energy.py`, `pump_signals.py`, `strings.json` + `translations/{da,de,en,fi,nb,sv}.json`, `docs/configuration.md`, `tests/features.py`, `tests/features_dhw.py`, `tests/features_inputs.py`, `tests/mutation_table.py`, `tests/entities.py`.
- **Brief**: A hot-water event is booked where it happened: the `ChargeSettle` window anchors on the charge, floor-censored draws do not pass the ceiling guard, an unseen DHW charge on a counter-metered pump is not space heat, a sub-1 K run is not replayed into the slab, a rollback restores the 24-hour draw profile, and a booster run between two cycles is booked as a hot-water rescue.

## Rules & Requirements
1. Re-verify every finding at current `origin/main` first; any `NOT-REPRODUCED` issue is recorded with its number.
2. Follow `fixer.md`: failing test first, mutation proof, finder's harness at both ends, null control for every quantified claim.
3. For `#4756` (`R12-N-event-misattribution`): run `tools/audit/classes/ratchet.py` (or the cited sweep if no enumerator covers it) and include its exact result in `BODY.md`.
4. Keep all 6 translation files + `strings.json` in sync if any string changes. Check `R10 N-log-flood barrier` and `P2 owners` in `tests/entities.py`.
5. Never touch `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or golden claim files.
6. Run `tests/structure.py`, `tests/entities.py`, `tests/features_dhw.py`, relevant `tests/features*.py`, `tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`, and `tools/audit/seat/ref_privacy.py --check --ref HEAD`.
7. Keep `BODY.md` complete with all 8 required template headings (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`), zero host paths, no opinions, and no `Co-Authored-By`.
