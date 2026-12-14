## HPO Cloud Seat Dispatch (designer / r11-owner-scenario-savings)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `6e118942eaa2e9822790bd9e76016d8f2d56d070`
- Expected return ref(s): `refs/heads/design/r11-owner-scenario-savings`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

You are the Cloud Designer (Round 4 amendment) for `R11-OWNER-SCENARIO-SAVINGS` (base design at `refs/heads/design/r11-owner-scenario-savings` commit `6e118942eaa2e9822790bd9e76016d8f2d56d070`, approved at `refs/heads/design-verdict/r11-owner-scenario-savings` commit `ea35a340771b90bef1d987730e61b1039700c963`).

The owner just issued binding product rulings on D1 and D2 (2026-12-13T23:59Z):
- **D1 = backfill** (supersedes from-enable-only in `6e118942ea`): When `R11-OWNER-SCENARIO-SAVINGS` is enabled, perform a Raspberry-Pi-safe (D9 compliant) historical **backfill** over already-recorded months where possible, rather than leaving pre-enable months `None`!
- **D2 = extrapolated** (confirms `6e118942ea` option 1): Closed months with `0.5 <= scenario_coverage < 1.0` extrapolate via `1.0 / scenario_coverage` with `scenario_estimated = True`.

Your task (isolated Cloud clone; push updated `design.md` ONLY to `refs/heads/design/r11-owner-scenario-savings` — NEVER modify production code, NEVER open a PR, NEVER push main):
1. Fetch and read `refs/heads/design/r11-owner-scenario-savings` (`6e118942ea`) and `refs/heads/design-verdict/r11-owner-scenario-savings` (`ea35a34077`). Also inspect `custom_components/heatpump_optimizer/ledger.py`, `recorder`/HA history APIs (or stored interval/hourly data if any in HA recorder / `store.py` / `sensor`), and `tvofi/ha-nuclear-whatif` historical series shape already cited in `6e118942ea`.
2. Design the **D1 backfill** cleanly and honestly (satisfying D2 physical sanity, D9 Pi memory/CPU budget, `tests/finite_boundary.py` store rules, and unchanged primary ledger columns):
   - Identify what baseline & interval data is actually available historically (e.g., HA recorder statistics/history for primary cost/kWh/imported price/baseline entities + `ha-nuclear-whatif` 60-day / historical attribute/recorder series, bounded hourly/interval bucketed query run asynchronously once on enable or lazily per-month/throttled without bloating `store.py` to 17.5k rows/yr).
   - Be explicit and honest about boundary conditions: e.g., months where HA recorder or `ha-nuclear-whatif` history is incomplete or `baseline_kw` / counterfactual power trace is unavailable stay bounded to exact `scenario_coverage` (`>= 0.5` extrapolated with `scenario_estimated = True` per D2, `< 0.5` withheld `None`), or specify exact counterfactual estimation formula and error bounds if inferred from recorded intervals.
   - Verify no regression to primary columns (`month_summary`, `freeze_month_report`, `MonthlyLedger.class_excess_loc` limit / `build_savings_row` module-level extraction).
3. Fold ALL review carries **`N10`–`N16`** from `ea35a34077` directly into `design.md` (no unresolved carries left ambiguous):
   - `N10`: explicit `HeatPumpOptimizerOptionsFlow.async_step_scenario_savings` mirroring `async_step_grid_fees`, keeping `_BUILDERS`/`_SAVES` pure.
   - `N11`: `ledger.build_savings_row` scales `stored_sek` by `fuel_factor` (`factor` / optional `stored_factor`) so partial `scenario_coverage` does not double-scale `stored_heat_sek`.
   - `N12`: `tests/features.py` `_r11m_money_units` compatibility (`CONF_SCENARIO_ENTITY` outside `_ByHass` money tuple; update expected tuple for money fields).
   - `N13`: Declare `scenario_flat_price`, `scenario_scale`, `scenario_offset` (`finite_float`), `scenario_currency_factor` (`_nonzero_number`) on `EntryConfig` (`entry_config.py`).
   - `N14`: Read/validate `config.show_scenario_savings` (exact `config.` prefix) in `www/heatpump-optimizer-card.js` for `tests/doc_claims.py:4634`.
   - `N15`: `async_get_integration(hass, "nuclear_whatif")` with safe `try/except Exception`, `_async_lazy(hass, "scenario_offer")`, `@callback` on `_on_started`, skip `scenario_*` validation when `scenario_savings_enabled` is `False`, keep `domain=["sensor"]` when saved/initial source is `template`.
   - `N16`: `docs/configuration.md ## Initial setup` `"Scenario savings"` heading and options-page count reconciliation (`27 -> 28` / `25 -> 26` with `#4271`).
4. Update §4 routed decisions table marking `D1` (`backfill`) and `D2` (`extrapolated`) as **`resolved: owner (2026-12-13T23:59Z)`**, update D12 matrix + §6 tests + null controls to cover backfill, partial closed-month extrapolation (`D2`), and missing-history fallback.
5. Commit your R4 `design.md` amendment and push to `HEAD:refs/heads/design/r11-owner-scenario-savings` (commit message noting `Round 4: D1=backfill, D2=extrapolated, N10-N16`).
