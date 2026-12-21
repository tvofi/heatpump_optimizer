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
HPO_SEAT_KEY: role=fixer group=r12-seam-modes model=pro
- Role/Topic: `fixer` / `r12-seam-modes`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-modes`, `refs/heads/handoff-body/r12-seam-modes`

---

# Task: Fix Round 12 group `R12-SEAM-modes`

Read `CLAUDE.md`, `dev/governance/roles/fixer.md`, and `ADR-R12-007` in `dev/audit/rounds/round12/plan/PLAN.md` (and `INTAKE.json` / `REVERIFY.tsv` on `origin/handoff/r12-finder-cut` if present).
Start from current `origin/main`.
Push your return to:
- `refs/heads/handoff/r12-seam-modes` (commit)
- `refs/heads/handoff-body/r12-seam-modes` (containing `BODY.md`)

## Group spec
- **Group**: `R12-SEAM-modes` (`size=M`, `severity=high`, `lane=CORE`, `after=[]`)
- **Issues**: `#4430, #4438, #4727, #4718, #4686, #4452`
- **Classes**: `I1`, `N-duplicated-rule`, `N12-scope-mismatch`, `P2`
- **Prework**: `origin/prework/r12/4430` (no `STATUS` line — treat as an unreviewed delta; re-verify thoroughly before reusing any part of it).
- **Primary files**: `away.py`, `optimizer.py`, `const.py`, `coordinator.py`, `comfort_band.py`, `docs/how-it-works.md`, `README.md`, and tests (`tests/features.py`, `tests/features_inputs.py`, `tests/mutation_table.py`, `tests/guard_pins.py`, `tests/entities.py`, `tests/arch_score_head.py`).
- **Brief**: Away, holiday, comfort and manual modes each own one floor: the economy clamp never raises an away floor or lowers a night floor below its own, the away recovery ramp is sized to the comfort at the return time, `comfort_band`'s pair checks are one, manual-plan pins act in comfort and boost, and the setback boundaries are pinned.

## Rules & Requirements
1. Re-verify every finding at current `origin/main` first; any `NOT-REPRODUCED` issue is recorded with its number.
2. Follow `fixer.md`: failing test first, mutation proof, finder's harness at both ends, null control for every quantified claim.
3. Update `P2 owners` in `tests/entities.py` if any rule/symbol moves. Check `R10 N-log-flood barrier` for any warning added.
4. Never touch `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or golden claim files.
5. Run `tests/structure.py`, `tests/entities.py`, `tests/guard_pins.py`, relevant `tests/features*.py`, `tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`, and `tools/audit/seat/ref_privacy.py --check --ref HEAD`.
6. Keep `BODY.md` complete with all 8 required template headings (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`), zero host paths, no opinions, and no `Co-Authored-By`.
