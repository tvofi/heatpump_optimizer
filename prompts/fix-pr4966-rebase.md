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
HPO_SEAT_KEY: role=fixer group=r12-pr4966-r2 model=pro
- Role/Topic: `fixer` / `r12-pr4966-r2`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4966`
- Target base/head SHA: `78966c7af4c1`
- Expected return ref(s): `refs/heads/handoff/r12-pr4966-r2`, `refs/heads/handoff-body/r12-pr4966-r2`

---

PR #4966 (R12-MOVE-M8-LEARNER-STATE, head 78966c7af4c1) became DIRTY after #4957 (comments cleanup) and #4954 merged into origin/main.
Merge origin/main into 78966c7af4c1 cleanly (keeping #4957 cleaned comments and #4966 ThermalLearning extraction), verify tests/structure.py, tests/closure.py no-copies, PYTHONPATH=tests/hastub python3 tests/guard_pins.py, tests/entities.py, tests/features_model.py, and tests/mutation_table.py --scope changed --base origin/main.
Push handoff/r12-pr4966-r2 and handoff-body/r12-pr4966-r2 (with updated ## Head and ## Unpinned sites).
