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
HPO_SEAT_KEY: role=fixer group=r12-one-engine-p2-r2 model=pro
- Role/Topic: `fixer` / `r12-one-engine-p2-r2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `c1b23d70c2e056d54659f9024a1732db96e6c177`
- Expected return ref(s): `refs/heads/handoff/r12-one-engine-p2-r2`, `refs/heads/handoff-body/r12-one-engine-p2-r2`

---

Fix all blockers from independent adversarial review of `handoff/r12-one-engine-p2` (`c1b23d70c2e056d54659f9024a1732db96e6c177`):

1. **B1 (clean isolation/rebase onto `origin/main` `5058e9d1086f`)**: Branch is 459 commits behind `origin/main` with 12 content conflicts (`comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/{features_cycle,features_dhw,features_frozen_budgets.json,features_model,features_plan,features_surface}.py`). Rebase/isolate cleanly onto `origin/main` (keeping `claims-for:` at `VERSION` `11.3.1` and zero budget raises).
2. **B2 (`tests/mutation_table.py`)**: Remove the 30 stale dispositions naming sites the inventory no longer generates across `dhw_planner.py` (4), `fd_gradient.py` (1), `optimizer.py` (22), `pump_schedule.py` (1), `valve_store.py` (2).
3. **B3 (`custom_components/heatpump_optimizer/dhw_charges.py:362-368`, `LatestCharges._charged_before`)**: When `rise < lacks`, `less = _power_for(j + 1, rise - lacks, ...)` is negative, so `less <= then[side]` and `then.sum() - less >= least` both pass and `then[side] -= less` silently boosts step `j+1` past `left[side, j+1]` and `top_kw[j+1]` (reproduced: `legs[1,1]` moved `1.8 -> 5.8 kW` with `top_kw=2.0 kW`). Also `fits == 0.0` causes `ZeroDivisionError` on line 363. Guard `less >= 0.0` (or cap against `left[side, j+1]` and `top_kw[j+1]`) and guard `fits > 0.0`. Add failing-first unit tests pinning both bugs.
4. Also fix review notes:
   - `zone_physics._operators` (lines 80-83): coerce `np.asarray(u_eff, dtype=np.float64)` so non-float64 inputs do not corrupt shape via `.tobytes()` / `np.frombuffer()`.
   - `heat_price.tank_refill_per_cop` (lines 64-71): clamp `max(deficit, 0.0)` so negative deficit cannot raise `IndexError`.
5. Run `tests/structure.py`, `tests/finite_boundary.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, and targeted `tests/features_model.py`, plus `git merge-tree --write-tree origin/main HEAD`. Push to `origin/handoff/r12-one-engine-p2-r2`.
