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
HPO_SEAT_KEY: role=fixer group=r12-seam-cycle model=pro
- Role/Topic: `fixer` / `r12-seam-cycle`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-cycle`, `refs/heads/handoff-body/r12-seam-cycle`

---

# Task: Fix Round 12 group `R12-SEAM-cycle`

Read `CLAUDE.md`, `dev/governance/roles/fixer.md`, and `ADR-R12-007` in `origin/handoff/audit-r12-roster` / `dev/audit/rounds/round12/plan/PLAN.md` (and `INTAKE.json` / `REVERIFY.tsv` on `origin/handoff/r12-finder-cut` if present).
Start from current `origin/main`.
Push your return to:
- `refs/heads/handoff/r12-seam-cycle` (commit)
- `refs/heads/handoff-body/r12-seam-cycle` (containing `BODY.md`)

## Group spec
- **Group**: `R12-SEAM-cycle` (`size=M`, `severity=medium`, `lane=CORE`, `after=[]`, `prework=None`)
- **Issues**: `#4454, #4479, #4548, #4565, #4687, #4688, #4696`, plus class roll-up **`#4761`** (`R12-N-shared-config`, closes if all members land and enumerator/sweep reads 0 per `ADR-R12-029`).
- **Classes**: `N-dropped-refresh`, `N-restore-race`, `N-shared-config`, `N12-guard-wrong-quantity`
- **Primary files**: `custom_components/heatpump_optimizer/coordinator.py`, `custom_components/heatpump_optimizer/valve_store.py`, `custom_components/heatpump_optimizer/thermal_model.py`, `docs/configuration.md`
- **Brief**: The cycle owns when and with what a solve runs: a what-if pair reads one snapshot, replay jobs get their own thermal model, a replaced context is read after the await, shutdown leaves the done callbacks' set alone, prices come through `price_model`'s public reader, a refresh during the disinfection follower is queued, and the fewer-than-four-price-steps refusal is reachable or removed.

## Rules & Requirements
1. Re-verify every finding at current `origin/main` first; any `NOT-REPRODUCED` issue is recorded with its number and not fabricated.
2. Follow `fixer.md`: failing test first, mutation proof (kill every new mutant), finder's harness at both ends, null control for every quantified claim.
3. For `#4761` (`R12-N-shared-config`): run `tools/audit/classes/ratchet.py` (or the cited sweep if no enumerator covers it) and include its exact result in `BODY.md`.
4. Never touch `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or golden claim files.
5. Check structural ratchet (`tests/structure.py`), `tests/entities.py`, `tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`, `tools/audit/seat/ref_privacy.py --check --ref HEAD`, and relevant `tests/features*.py` suites.
6. Keep `BODY.md` complete with all 8 required template headings (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`), zero host paths, no opinions, and no `Co-Authored-By`.
