STATUS: FINAL

# D2 finder, slice 3 of 3 (seat s3: steps M3, M4, M5)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktrees. Slice rule: scopes.json gives D2 seats s1,s2,s3; k=3 owns index 2 = s3 (files `**`, steps M3,M4,M5).
Enumerator: `python3 tools/audit/enumerate.py d2-identities --cells | grep -E '^M[345] '` -> universe=321 examined=321 (M3 260/260, M4 32/32, M5 29/29); not_reached none.
Covered by sub-seats: m3cost, m3grad, m3save, m4tariff, m5est; still running: none.
Findings: 15 (high 3, low 2, medium 10). DX0 matters: 0.
Harnesses: under `harnesses/` in this commit, at their tree paths; copy `harnesses/dev` into a baseline checkout and run each finding's `harness` command from its root.

## Coverage and non-findings per sub-seat

### M3 predicted-cost-sum, penalty-scaling (sub-seat m3cost) — universe 100, examined 100, not_reached none
Enumerators: `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M3 predicted-cost-sum |'` (50), `... '^M3 penalty-scaling |'` (50). Plus a 50-cell operating-point sweep with SolveInputs.approach set (the finding).
Non-findings:
- predicted-cost-sum, 50 golden cells: `predicted_cost_sum.py` fails=0/50, max |resid| 0.0 (tol 1e-9 rel). Perturbation +1.0 in _baseline_dhw_economics -> resid 1.000. predicted_cost = energy at money prices (price-risk premium excluded), PV-piecewise at export, includes DHW and wood coil; excludes capacity (peak_cost), start money, fuel — matching optimizer.py:2738-2745, 2780-2783. Harness gap: published pv_surplus rounded to 3 dp (optimizer.py:5944) gives <=3.9e-4 residual from published series; 0 on exact surplus.
- penalty-scaling, 50 cells: `penalty_scaling.py --breach` fails=0/50, max violation 5.2e-16 rel (tol 1e-9): objective affine in price_weight with intercept = comfort terms, on true/relaxed/unpriced arms, batch bit-equal to scalar. Scales: energy, fuel, capacity, start, duty-switch, terminal. Not scaled: comfort and pull (stated design, optimizer.py:22). DHW ranked shortfall reads 2.0 at pw=2 on every DHW cell. Perturbations: unscaled capacity constant -> 50/50 fail; unscaled terminal -> 48/50.
Leads: D16/D1 result.dhw_breach_cost on shipped plans far from zero on most DHW goldens (winter_single_dhw 2146 vs objective ~70), unpinned; D2-M3 baseline_cost uses approach-free baseline_power on both paths under a learned approach; D3 no golden sets SolveInputs.approach, and capacity_tariff(_15min) record peak_cost=0.

### M3 terminal-credit, gradient-fd (sub-seat m3grad) — universe 100, examined 100, not_reached none
Enumerators: `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M3 terminal-credit |'` (50), `... grep '^M3 gradient-fd |'` (50).
The tree has no analytic gradient: the solver's jac is a batched 2-point forward FD (eps 1e-4) in `_fused_value_and_gradient` / `_batch_fd_gradient` (optimizer.py:1461-1605); that is what was measured.
Non-findings:
- gradient-fd, 50 cells, random interior points: `gradient_fd.py` rel_err vs central FD (h=1e-6) max 7.80e-6 (cycling_cost), median 2.24e-7, max with worst dropped 7.60e-6, tol 1e-3; scalar-vs-batch value parity 0.0. `--perturb` (eps 1e-1) -> 2.8e-2.
- gradient-fd near optimum (x* jittered 1e-3 kW): median 7.0e-7; outliers at kinks not jumps (shoulder 0.22, tariff_plus_two_zone 0.076, capacity_tariff 7e-4); continuity J < 4e-9 at x* in 49/50 cells (`peak_jump.py`).
- terminal-credit sign identity: wrong-signed dT 0/50 (room, slab, buffer, both sides); dT=0 exactly at/above the cap.
Leads (no harness): D2/D0 slab_settlement_cap overvalues stored heat in mild weather (shoulder ratio up to 3.3; no moving perturbation found, so not a finding); D2/D1 published room trajectories end below min_temp 17 (dhw_cold_tank 16.599 ... start_below_band 16.703); D2/D0 _comfort_terms continuation from a passively overheated end state objective 44446 (summer_dhw_only, negative_prices); valve buffer terminal ratio noisy (basin flips); valve_storage_small_tank one jittered point rel_err 1.30 not separated kink vs jump.

### M3 savings-identity (sub-seat m3save) — universe 60, examined 60, not_reached none
Enumerator: `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M3 savings-identity |'`. Each cell: 31 daily solves over December 2026 (Europe/Stockholm) settled by the real `_accumulate_energy`, meter 1.08x plan. Layouts resolve through `ThermalParameters.topology_layout` (slab_shunt always falls back; each CELL line records the resolved layout).
Non-findings (`m3save_month.py --held-first --jobs 4`):
- ledger identity |savings-(baseline-actual-fuel)| max 0.000000 SEK (tol 0.01); independent oracle max residual 0.006008 SEK (tol 0.05); |actual - billed spot+grid_fee| max 0.003726 SEK.
- upgraded mid-month: days 1-15 on v10.4.21's coordinator (git archive), saved with `_async_save_ledger`, reloaded by HEAD `_async_load_ledger`, days 16-31 on HEAD: closed-month row vs whole month 0.000000 SEK; open-month estimate at upgrade 0.000000.
- two-zone valved layouts (valve_upper_direct_slab manual/smart_read/smart_write): store gap 0.0 in all months.
- two_tank_4way valved gap (+23.3 kWh_th) is the wood tank, held at its start temperature by `_settlement_schedule`'s documented design; not claimed.
Leads: terminal-credit seat — optimizer.py:6367 `_settle_horizon` uses the same single-zone `_stored_thermal_energy` (predicted_savings omits the buffer); `_settlement_schedule` omits `include_dhw` so the DHW tank's month change (-3.30..-3.53 kWh_th) is outside the row; `_settlement_schedule` docstring says result does not carry the wood trajectory, but `result.wood_temp_trajectory` does (stale reason); flat-price no_valve still books ~103 SEK/month from the always-hot DHW reference (documented; subtract in any flat null); valved two-zone open-loop buffer seed falls ~40 -> 20-22 C in 12 h (M1/valve seat); `tests/profiles.py:house(dhw=...)` ignores `dhw`.

### M4 (sub-seat m4tariff) — universe 32, examined 32, not_reached none
Enumerator: `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M4 '`
Non-findings:
- price-folding (16 cells, plan side): `price_fold.py` max_step_price_error=0, max_integral_rel_error=4.2e-16 (tol 1e-12), known_gap 0; perturbations shift/tail move it (5.639 SEK/kWh; gap -3).
- dst-and-month-days (3 cells): `dst_days.py` steps 92/100/96; entries priced wrong number of times 0; fee steps wrong 0; tracker windows metered other than once 0; sum err <=5.7e-14; wall-clock-walk perturbation -> 188. Only the settlement month split fails (finding on price-folding).
- capacity-peak-once: ledger capacity line = billed peak x price booked once over 144 settlements and a month change (err 0, 8/8); peak_cost = bill change with no billed peak today (1.0000, 8/8).
- grid-fee-windows (3 cells): `grid_fee_windows.py` rules/entity/none mismatches 0 over 672 steps + 96 off-grid probes; perturbations utc/rawunit/nonefixed -> 109/768/768.
- currency-pv-export (2 cells): `currency_pv.py` units SEK/kr/öre/c per kWh, EUR/MWh, SEK/Wh with VAT and surcharge: err 0; Tibber totals untouched; planner piecewise PV cost scalar vs batch over 64 draws max err 1.4e-14 SEK; perturbations move it.
Leads: D16 coordinator.py:8578 live peak guard uses the same threshold as the capacity finding (unmeasured); D17 grid_fee.py:353 entity-mode TOU fee held flat over horizon (documented); D2-M4/D0 price_model.py:516 extend_price_series level calibration at quarter resolution (unverified).

### M5 (sub-seat m5est) — universe 29, examined 29, not_reached none
Enumerator: `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M5 '`. Run m5est harnesses with `PYTHONPATH=tests/hastub:custom_components:tests`.
| identity | universe | examined |
|---|---|---|
| sysid-bias | 3 | 3 |
| learner-clamps | 2 | 2 (7 learners, by grep np.clip in learner modules) |
| cross-covariate | 3 | 3 (lower ratio, solar aperture, COP not in the joint drive: dark single-zone loop) |
| power-entity-own-estimate | 2 | 2 |
| covariate-moved | 4 | 4 |
| tank-fall-after-charge | 3 | 3 |
| draw-range-censored | 2 | 2 |
| booked-against-metered | 10 | 10 (slab_shunt runs fallback single_tank_valve physics: topology_layout_valid 'known-but-unmodelled') |
Non-findings:
- sysid-bias: white 0/107 admitted outside own interval (worst 3.65%); quantised 0.1 C 0/180 admitted (refused by name); one-state identify admitted 0/60 per cell (`sysid_bias.py`).
- learner-clamps (`learner_clamps.py`): zero evidence moves nothing (<=1.7e-16); evidence past a bound returns exactly the bound; evidence back inside leaves it (house 3.0->2.97 ... curve -4->0); --perturb LEARNER_TRUST_REGION 0 pins house and lower.
- cross-covariate: outdoor sensor +1 K moves the scale +3.25%, as the dT ratio predicts (1/33).
- power-entity-own-estimate: cop_sample True for metered, False for explicit/auto-named/electrical estimates.
- covariate-moved (`covariate_moved.py`): indoor voided=1; outdoor voided=0 but EWMA re-bases +5.14% -> +0.80% in 1 day, +0.07% in 7; flow and tank voided=0 with no entity id in any store — consequence not quantified (gap; lead).
- tank-fall-after-charge: holds when the dip starts inside the slot and at 30 min cadence.
- booked-against-metered (`booked_metered.py`, DAYS=3, 50 L buffer, winter_mild, plant=model): refused heat 0.000% in 10/10, plan-vs-plant room err 0.0000 K; --perturb reads 11.3-26.1% on buffered layouts. Coverage gap: 3 days not a month, and the 'meter' is the model's accepted heat.
Leads: DHW learner/store seat — a moved tank sensor neither resets nor re-bases standby rate, draw reservoirs, usage profile; flow-curve/COP learner — same for a moved supply-temp entity; ThermalParameters.internal_gains fixed 0.3 kW, gains learning off by default (const.py:1290); D1 draw_range DrawRange.as_dict omits config on a store-only record (seam (a)).

## Coverage gaps

- none

## Sub-seat method and verification

Five parallel sub-seats each ran in its own detached worktree at the baseline and wrote harnesses under `dev/audit/rounds/round12/D2/k3/<tag>/` (copied here under `harnesses/`). Production and tests unmodified; every perturbation is in memory (mock.patch). The seat lead re-ran both readings of at least one finding per sub-seat (capacity_once, pv_settle, peak_jump, predicted_cost_approach, draw_censored, tank_fall, m3save_unvalved_buffer) and got the quoted numbers. Notes from re-runs: predicted-cost-sum (approach) perturbed run reads dhw_recv_mismatch=38, space_recv_mismatch=10 (the harness recv column is independent of the patch); draw-range-censored perturbation moves seam (c) only.

All numbers are counts, ratios or money/energy identities; no timing claims. thread_factor 0.996-1.003 in every run; load1 1.6-15.8 (quoted, not gated).
Exposure: none (no docs/ or GitHub read). DX0 matters: 0.
