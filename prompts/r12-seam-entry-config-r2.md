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
HPO_SEAT_KEY: role=fixer group=r12-seam-entry-config-r2 model=pro
- Role/Topic: `fixer` / `r12-seam-entry-config-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-entry-config-r2`, `refs/heads/handoff-body/r12-seam-entry-config-r2`

---

# Task: Fix `R12-SEAM-entry-config` (`prepr` `MUTANTS` refusal on `d45e14d0c0`)

Base your work on `origin/handoff/r12-seam-entry-config` at `d45e14d0c003691711b740fdef84410ed46d8def` (merge `origin/main` first if needed so your branch is clean against current `origin/main`).
Body draft is on `origin/handoff-wip/r12-seam-entry-config-body` (`877acaa200`).
Push your return to:
- `refs/heads/handoff/r12-seam-entry-config-r2` (commit)
- `refs/heads/handoff-body/r12-seam-entry-config-r2` (containing `BODY.md`)

## Exact failure
Cloud CI runner `prepr-r12-seam-entry-config` failed with:
`REFUSE mutants [83s] MUTANTS: the entry point exited 1 on the corpus as it stands (head d45e14d0c003691711b740fdef84410ed46d8def)`

## Steps
1. Reproduce the failure locally (`bash .claude/workflows/prepr.sh` or directly run the failing test/mutant entry point cited by `prepr`'s `mutants` step, e.g. `tests/mutation_table.py` / `tests/features*.py` / `tests/entities.py`).
2. Fix the root cause cleanly without weakening any test or mutating protected files (`VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or golden claim files).
3. Verify `tests/structure.py`, `tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`, `tools/audit/seat/ref_privacy.py --check --ref HEAD`, and the exact `mutants` entry point all pass.
4. Keep `BODY.md` complete with all 8 required PR template headings (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`), zero host-absolute paths (e.g. home directory prefixes), no opinions, and no `Co-Authored-By`.
