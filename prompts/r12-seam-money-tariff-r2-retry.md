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
HPO_SEAT_KEY: role=fixer group=fix/r12-seam-money-tariff model=pro
- Role/Topic: `fixer` / `fix/r12-seam-money-tariff`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix/r12-seam-money-tariff`, `refs/heads/handoff-body/fix/r12-seam-money-tariff`

---

Round 2 fixer repair of PR #4809 (`fix/r12-seam-money-tariff`, prior head `24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf`).
Full independent review verdict is on `refs/heads/probe/rev-4809-24dbb3de:VERDICT.md`.

Resolve ALL 4 blocking findings:
1. `class-open` (#4663 `threshold_kw(` sites in `custom_components/heatpump_optimizer/coordinator.py`): enumerate all 4 sites (`:6153` already done, `:8580` live peak guard, `:8648` `_power_headroom`, `:7910` `peak_threshold_kw` diagnostic attribute). Update the live peak guard, `_power_headroom`, and `peak_threshold_kw` diagnostic attribute to pass `today_peak` (or explicitly justify/disposition any intentionally unchanged site) with tests under `distinct_days=True` where today holds 6.0 kW and k-th peak is 4.5 kW.
2. DST bug in `grid_fee.py::_day_covered_seconds` (#4665, lines 229-241): replace `h0 + seg_s / 3600.0` wall-clock assumption with true UTC-converted boundary/interval math. Add Europe/Stockholm spring-forward (2026-03-29) and fall-back (2026-10-25) tests matching the exact coverage values in `VERDICT.md`.
3. Currency dropped & `bool-number` (#4502):
   - Pass `currency` at `price_model.py:1016` (entity path), `price_model.py:1034,1048` (Tibber path), and `scenario_savings.py:152,196` (`_resolve_entity_price` / `feed_currency`).
   - Fix `price_model.py:795` (`_keep_plausible_rows`) to exclude `bool` (`isinstance(total, (int, float)) and not isinstance(total, bool)`) so `tests/class_ratchet.py` `P1 bool-number` returns to `51`.
4. `tests / typing` failure in `tariff.py`: annotate/narrow `_logistic_weights(x: np.ndarray, mid: Any, scale: Any) -> np.ndarray` so mypy `no-any-return` errors return to `0` (`tests/typing_ruler.py` passes).

Verify `tests/class_ratchet.py`, `tests/typing_ruler.py`, and `tests/structure.py` pass locally, and push to `refs/heads/handoff/r12-seam-money-tariff-r2`.
