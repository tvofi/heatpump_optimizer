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
HPO_SEAT_KEY: role=fixer group=review-r12-simplify-p04-90ed9826 model=pro
- Role/Topic: `fixer` / `review-r12-simplify-p04-90ed9826`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/review-r12-simplify-p04-90ed9826`, `refs/heads/handoff-body/review-r12-simplify-p04-90ed9826`

---

# Adversarial Delta Fix-Review: `R12-SIMPLIFY-P04` (`90ed9826294678bea798a2ae6ac5cd5795a2cb22`)

Model: pro because all fix reviews run on pro/opus.
Decision: confirm round-2 repair clears blocked verdict `probe/pre-simplify-p04-6b75d3c3-local` (`e762cc57`).

- Old reviewed head: `6b75d3c366d0ee9e184fd24ca472318bad797254` (blocked verdict `refs/heads/probe/pre-simplify-p04-6b75d3c3-local` `e762cc57`)
- New head: `90ed9826294678bea798a2ae6ac5cd5795a2cb22` (`refs/heads/handoff/r12-simplify-p04`)
- Body: `refs/heads/handoff-body/r12-simplify-p04` (`df700d2c39b8d1ae0ddca4028b4df1e50fbd7844`)

## What to verify (from a detached worktree at `90ed9826294678bea798a2ae6ac5cd5795a2cb22`)
1. Review the delta `6b75d3c366d0ee9e184fd24ca472318bad797254..90ed9826294678bea798a2ae6ac5cd5795a2cb22` against every blocking finding in `probe/pre-simplify-p04-6b75d3c3-local` (`e762cc57`).
2. Verify mutation pins for `_adopt` and the dropped replaced-line pin; confirm `tests/structure.py` does not regress any budget.
3. Run targeted test scripts covering the changed files (scoped; do NOT run full suite or `tests/stress.py`).
4. Run `python3 -I tools/audit/seat/ref_privacy.py` before pushing.
5. Push your orphan verdict commit (`verdict.md` + `ev/`) to `refs/heads/probe/pre-simplify-p04-90ed9826-local` (overriding the generic `fixer` return ref) with line 1:
   `Fix review: merge 90ed9826294678bea798a2ae6ac5cd5795a2cb22`
   or `Fix review: blocked 90ed9826294678bea798a2ae6ac5cd5795a2cb22 <reason>`.
   Never run `bus.sh` and never emit local host paths.
