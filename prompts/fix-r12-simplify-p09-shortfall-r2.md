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
HPO_SEAT_KEY: role=fixer group=r12-simplify-p09-shortfall-r2 model=pro
- Role/Topic: `fixer` / `r12-simplify-p09-shortfall-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-simplify-p09-shortfall-r2`, `refs/heads/handoff-body/r12-simplify-p09-shortfall-r2`

---

# Fixer Task: R12-SIMPLIFY-P09 shortfall (r2 — clean cherry-pick onto origin/main + fix derate _better_objective regression)

Base: `origin/main` (`5058e9d1086f`).
Prior head: `refs/heads/handoff/r12-simplify-p09-shortfall` (`62ee8b1f96`, whose 3 own commits are `8841d59c8b`, `54b532a46d`, `62ee8b1f96` on top of an old stale stack `f6ffcce2a1` with 11 conflicts against `origin/main`).

Independent review verified `hot_water_gaps` dead-band formula + `publish_causes` / `_dhw_shortfall_k` `SHORTFALL_K=0.05` sharing as sound, and caught 3 blockers:
1. **Clean cherry-pick onto `origin/main` (`5058e9d1086f`)**:
   - Cherry-pick ONLY the 3 P09 commits (`8841d59c8b`, `54b532a46d`, `62ee8b1f96`, ~7 files) cleanly onto `origin/main`, dropping the stale 215-commit ancestor stack and all 11 merge conflicts + 39 stale inherited ledger pins!
2. **Fix `derate-better-objective-regression` (`optimizer.py:5980`)**:
   - `optimizer.py:5980` overwrote `result.dhw_breach_cost` with the joint walk breach cost instead of `shipped.dhw_breach_cost` (`dhw_alone=True` under `cop_partload_derate`).
   - Repro: `extreme_prices + cop_partload_derate=0.3 + buffer_tank_volume=300.0 + mixing_valve_mode=MODE_SMART_WRITE + valve_write_configured=True + price_weight=2.0`: `_better_objective` saw `(284.4267, 7024.3115)` instead of `(284.4267, 0.0)`.
   - Fix: keep `_better_objective` ranking on `dhw_alone=True` at lines 4877 and 5313 (or keep `result.dhw_breach_cost` as `shipped.dhw_breach_cost` / separate field for published walk booking), and add a failing-first regression test + null control!
3. **Mutation pins**: ensure `tests/mutation_table.py --scope changed --max 0` passes (pin replacement sites in `dhw_planner.py` / `optimizer.py`).

Run `tests/features_cycle.py`, `tests/finite_boundary.py`, `tests/manual_plan.py`, `tests/structure.py`, `tests/mutation_table.py --scope changed --max 0`, and `ref_privacy.py --check`.
Push to `refs/heads/handoff/r12-simplify-p09-shortfall-r2` + body to `refs/heads/handoff-body/r12-simplify-p09-shortfall-r2`.
