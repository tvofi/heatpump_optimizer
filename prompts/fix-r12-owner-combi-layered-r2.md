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
HPO_SEAT_KEY: role=fixer group=r12-owner-combi-layered-r2 model=pro
- Role/Topic: `fixer` / `r12-owner-combi-layered-r2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `1ebc27f29ef0be36b6ca521f25b3f0948e01c21a`
- Expected return ref(s): `refs/heads/handoff/r12-owner-combi-layered-r2`, `refs/heads/handoff-body/r12-owner-combi-layered-r2`

---

Fix all blockers from independent adversarial review of `handoff/r12-owner-combi-layered-ready` (`1ebc27f29ef0be36b6ca521f25b3f0948e01c21a`, based on `origin/main` `5058e9d1086f`):

Start from `1ebc27f29ef0be36b6ca521f25b3f0948e01c21a` (rebased cleanly onto `origin/main` if needed) and fix:
1. **B1 (`dhw_planner.py:1415`)**: LP function `g` omits `(1 - params.dhw_charge_below)` while `energy_max` (`:1411`) and power recovery (`:1480`) apply it. On uniform (share 0.7), full-power LP cost is 0.7500 vs real 2.5000 (0.3000x) and a 3.0 kW draw passes headroom=1.0 kW with zero displacement penalty. Fix `g` so LP cost and headroom match real electric draw, and add a failing-first test pinning this.
2. **B2 (`dhw_planner.py:465`)**: `_baseline_dhw_economics` computes `baseline_dhw` with `dhw_power_kw` (dividing by `1 - dhw_charge_below`) without crediting the lower-zone heat into `baseline_power`, inflating `baseline_dhw` 3.3333x on uniform (share 0.7) and inflating reported savings. Fix baseline accounting and add a test pinning conservation.
3. **B4 (`thermal_model.py:2193-2199`)**: `dhw_store_of` dropped `origin/main` `p.buffer_max_temp` cap on `rating_max_temp`, allowing `store.rating_max_temp=65.0` when `buffer_max_temp=58.0` and `legionella_cycle_active=True`. Restore the shared-vessel ceiling cap and pin with a test.
4. **B5 (`process_plant.py:181-196`, `topology.py:1030,1168`, `www/heatpump-optimizer-card.js:8219,8588,19076`)**: Setup tab reads `topo.dhw_source=="combi"` while Process Flow tab receives `variant="separate"`, `exchanger="coil"`, `typical=True`, diverter, and edge `heat_pump->dhw_tank`, making the two tabs contradict each other and orphaning the card combi process-flow routing (violating 2026-12-25 owner ruling). Reconcile Setup and Process Flow tabs so combi visualization is consistent and accurate.
5. Also address review notes:
   - `optimizer.py:1924-1937` `_with_dhw_power` should apply `outlet_bounded_kw` consistently with `simulate_trajectory_with_dhw`.
   - `assistant.py:65` `_FALLBACK_SELECT_OPTIONS[CONF_COMBI_STORE]` should use `COMBI_STORE_MODES` (not admitting `"unasked"`).
   - `config_flow.py:3760` guard saving `combi_store=uniform` without throttling valve / invalid combi preconditions.
   - Run `python3 tests/structure.py --record` if budgets improved.
   - Note that CI `mutation-autofix` will pin new sites, so ensure new production code is well-covered by tests so mutants are killed.

Run `tests/structure.py`, `tests/translation_parity.py`, `tests/config_flow_steps.py`, `tests/features_dhw.py`, `tests/plan_view.py`, and targeted `tests/features_model.py`. Push to `origin/handoff/r12-owner-combi-layered-r2`.
