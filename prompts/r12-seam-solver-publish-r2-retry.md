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
HPO_SEAT_KEY: role=fixer group=fix/r12-seam-solver-publish model=pro
- Role/Topic: `fixer` / `fix/r12-seam-solver-publish`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix/r12-seam-solver-publish`, `refs/heads/handoff-body/fix/r12-seam-solver-publish`

---

Round 2 fixer repair of PR #4807 (`fix/r12-seam-solver-publish`, prior head `b77631ceebb10bcb2868d236038d2ad798e071ff`).
Full independent review verdict is on `refs/heads/probe/rev-4807-b77631ce:VERDICT.md`.

Resolve BOTH blocking findings:
1. `class-open`: `custom_components/heatpump_optimizer/optimizer.py:6402-6405` (`_deferred_energy_cost`) still gates buffer COP re-pricing on `if p.two_zone_enabled:`. Update to `if mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode):` (matching `_stored_thermal_energy` at `:6641`) and add a single-zone valved `_deferred_energy_cost` assertion in `tests/features_plan.py`.
2. `tests-red`: `tests / fast (3.14, 1/4)` failed because 3 net lines were added to frozen `tests/features.py` (`76565-76578`, `106226 -> 106229`), exceeding `tests/features_frozen_budgets.json`. Net the 3 lines out of `tests/features.py` or move the `#1736` assertion to a seam script (do NOT raise `tests/features_frozen_budgets.json`).
3. Also address the two non-blocking notes in the PR body if clean: answer `tests / nightly-status` (unrequired) in `## Red checks`, and verify `tests/structure.py` + `tests/entities.py` pass.

Push updated branch to `refs/heads/handoff/r12-seam-solver-publish-r2` (and PR body if updated).
