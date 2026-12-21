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
HPO_SEAT_KEY: role=fixer group=r12-seam-services-repairs model=pro
- Role/Topic: `fixer` / `r12-seam-services-repairs`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-services-repairs`, `refs/heads/handoff-body/r12-seam-services-repairs`

---

# Task: Fix Round 12 group `R12-SEAM-services-repairs`

Read `CLAUDE.md`, `dev/governance/roles/fixer.md`, and `ADR-R12-011` in `dev/audit/rounds/round12/plan/PLAN.md` (and `INTAKE.json` / `REVERIFY.tsv` on `origin/handoff/r12-finder-cut` if present).
Start from current `origin/main`.
Push your return to:
- `refs/heads/handoff/r12-seam-services-repairs` (commit)
- `refs/heads/handoff-body/r12-seam-services-repairs` (containing `BODY.md`)

## Group spec
- **Group**: `R12-SEAM-services-repairs` (`size=M`, `severity=medium`, `lane=CORE`, `after=[]`, `prework=None`)
- **Issues**: `#4467` (with `#4468` merged in), `#4453, #4694, #4466, #4470, #4476`
- **Classes**: `I5`, `N-duplicated-rule`, `N-log-flood`, `P1`
- **Primary files**: `custom_components/heatpump_optimizer/services.py`, `custom_components/heatpump_optimizer/issues.py`, `custom_components/heatpump_optimizer/debugger.py`, `custom_components/heatpump_optimizer/coordinator.py`, `tests/doc_claims.py`
- **Brief**: Action handlers raise without a `WARNING` first (`#4468` merged into `#4467`: one rule, log or raise), `apply_topology` validates after its own toggles, one validator per setting, diagnostics carry no bare `Infinity`, the `accuracy_drift` repair states its action, and entry parameters are typed.

## Rules & Requirements
1. Re-verify every finding at current `origin/main` first; any `NOT-REPRODUCED` issue is recorded with its number.
2. Follow `fixer.md`: failing test first, mutation proof, finder's harness at both ends, null control for every quantified claim.
3. Check `R10 N-log-flood barrier` in `tests/entities.py` when removing/changing `WARNING` sites (exact count matters!).
4. Never touch `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or golden claim files.
5. Run `tests/structure.py`, `tests/entities.py`, `tests/doc_claims.py`, relevant `tests/features*.py`, `tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`, and `tools/audit/seat/ref_privacy.py --check --ref HEAD`.
6. Keep `BODY.md` complete with all 8 required template headings (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`), zero host paths, no opinions, and no `Co-Authored-By`.
