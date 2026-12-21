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
HPO_SEAT_KEY: role=fixer group=r12-seam-solver-publish model=pro
- Role/Topic: `fixer` / `r12-seam-solver-publish`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `42a50f566f0b2f21b8b3cd84698ba20478ea46ef`
- Expected return ref(s): `refs/heads/handoff/r12-seam-solver-publish`, `refs/heads/handoff-body/r12-seam-solver-publish`

---

Round 2 repair for `R12-SEAM-solver-publish` starting from `refs/heads/handoff/r12-seam-solver-publish` (`42a50f566f0b2f21b8b3cd84698ba20478ea46ef`) and `refs/heads/handoff-body/r12-seam-solver-publish` (`3c514a1fe5dd27be76fc6ecb07c196cc0e181e35`).

`open_pr.sh` / `prepr.sh` refused with:
`REFUSE unpinned sites: 19 unpinned site(s) the diff adds and no section headed exactly ## Unpinned sites -- give each its key and disposition`

Repair:
1. Check out `42a50f566f0b2f21b8b3cd84698ba20478ea46ef`, run `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --pin-killed` (or pin every killed site and triage any genuine survivor with a killing test or explicit `## Unpinned sites` disposition).
2. Commit the ledger pins / tests on `refs/heads/handoff/r12-seam-solver-publish` and update `refs/heads/handoff-body/r12-seam-solver-publish` (`## Head` SHA + `## Unpinned sites` if any remain) via `tools/audit/seat/body_push.sh`.
3. Zero `VERSION`/`manifest.json`/`RELEASE_NOTES.md` edits, zero host paths.
