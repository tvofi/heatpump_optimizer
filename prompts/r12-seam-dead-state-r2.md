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
HPO_SEAT_KEY: role=fixer group=fix/r12-seam-dead-state model=pro
- Role/Topic: `fixer` / `fix/r12-seam-dead-state`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix/r12-seam-dead-state`, `refs/heads/handoff-body/fix/r12-seam-dead-state`

---

Round 2 fixer repair of PR #4810 (`fix/r12-seam-dead-state`, prior head `0fb23b749921d5eaeb5a161235e48d43770d2905`).

CI `tests / fast (3.14, 3/4)` (job `157060799638`, run `50879441378`) FAILED with TWO real `AttributeError`s in `python3 tests/case_select.py run tests/features.py --sample` caused by deleting symbols still referenced in tests:
1. `AttributeError: '_T2Store' / '_T3FullStore' / '_T4FullStore' object has no attribute 'async_wait_for_read'`
2. `AttributeError: 'HeatPumpOptimizerCoordinator' object has no attribute 'dhw_temperature'. Did you mean: 'target_temperature'?`

Tasks:
- Start from `origin/fix/r12-seam-dead-state` (`0fb23b749921d5eaeb5a161235e48d43770d2905`).
- Grep ALL of `tests/` for `async_wait_for_read` and `dhw_temperature` (and any other of the 10 symbols deleted by `#4810`) and update/remove the stale test references cleanly without adding lines past frozen `tests/features.py` budgets.
- Run `python3 tests/case_select.py run tests/features.py --sample` and confirm exit 0.
- Note in `## Red checks` the `card_drift.mjs` `1 MiB` buffer quirk (`8178ae9f363a` has no `heatpump-optimizer-card.js` — pre-existing on v11.0.0) and `tests / replay` `cpu_ratio 2.434 > 2.274` flake, plus `governance / env-matrix` (#4797 on `origin/main`).
- Push updated branch to `refs/heads/handoff/r12-seam-dead-state-r2` and PR body to `refs/heads/handoff-body/r12-seam-dead-state-r2`.
