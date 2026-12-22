# Round 12 Intake Re-verification: `R12V-D17-1`

- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Counts: **STILL_OPEN: 15**, **FIXED: 1**, **HARNESS_BROKEN: 0** (total: 16)
- Harness refs: `r12pre/find/D17-k1` (`edc7aeaf650a`), `r12pre/find/D17-k2` (`223450318690`)

| Issue | Sev | Finding IDs | Status | Key baseline vs perturbation measurement |
|---|---|---|---|---|
| #4430 | high | D17-k1-C1,D17-k2-7,D17-k3-3 (duplicate) | **STILL_OPEN** | k1 away10 econ-auto +3.668 K (window +3.668 K, 50.620 vs 16.355 kWh) -> --perturb -0.210 K (-0.176 K, 15.956 kWh); k2 night min 14.499 C (32 steps <15) / cw1 14.473 C (39) -> --clamp-night 15.000 C (1) / 14.996 C (5); null auto 0/0 |
| #4431 | medium | D17-k1-A1 | **STILL_OPEN** | curve_delta=0.00 K (25.63 vs 25.63 C), plan_keys_hl060=0 -> --perturb 13.88 K (39.51 C), plan_keys_hl060=1; valve null 34.14 K |
| #4432 | low | D17-k1-A2 | **STILL_OPEN** | assistant_empty_to_menu=0 (assistant_no_source), nav_fail=1 -> --perturb 1 (menu_overview_setup), nav_fail=0 |
| #4433 | medium | D17-k1-B1 | **STILL_OPEN** | windows_saved=1, dhw_planned=0, hot_water_page_dhw_planned=0 -> --perturb 1, 1 |
| #4434 | low | D17-k1-B2 | **STILL_OPEN** | rescues_booked=0 (30m, 4 cycles) -> --perturb 3 (5m, 23 cycles); spanning_rescues=1 both |
| #4435 | low | D17-k1-B3 | **STILL_OPEN** | offers_on_first=1, closes=0 (menu), offer_carried=1 -> --perturb closes=1 (create_entry) |
| #4436 | medium | D17-k1-B4 | **STILL_OPEN** | planned_both_steps=6, room_below_plan=1, max_dhw_only_min=173.0 -> --perturb 91.0; null room 23 C: 300.0 min |
| #4437 | medium | D17-k1-C2 | **STILL_OPEN** | away_dhw_kwh=1.677 kWh (max 47.19 C, dhw_preheat) -> --perturb 0.000 kWh (39.94 C, -); home null 4.885 kWh |
| #4438 | medium | D17-k1-C3 | **STILL_OPEN** | wknd shortfall=1.462 K (start 9.25 h) -> --perturb 0.396 K (16.00 h, delta 1.066 K); wkday null 0.069 -> -0.074 K (delta 0.143 K) |
| #4439 | medium | D17-k1-D1 | **STILL_OPEN** | refused=8/8, misplanned=8/8 (null 0/8) -> --fix 0/8, 0/8 (baseline rc=124 after full stdout; --fix rc=0) |
| #4440 | medium | D17-k1-D2 | **STILL_OPEN** | edits_lost=6/6, selection_writes=2/2 (null 0/6) -> --fix 0/6, 2/2 |
| #4441 | low | D17-k1-D3 | **FIXED** | fuse_blamed=0/192 (null 0, fuse_true=192) -> --no-silent 0/192; fixed by 9b02fb8330c2 |
| #4442 | medium | D17-k1-E1 | **STILL_OPEN** | cases=19, ignored=4 -> --perturb ignored=1 |
| #4443 | medium | D17-k1-E2 | **STILL_OPEN** | wiring_lost=3 (null 0, unticked 0) -> --perturb wiring_lost=0 |
| #4444 | medium | D17-k1-E3 | **STILL_OPEN** | learned_survivors=1 (coeff 0.9 vs 0.08, samples 40; null 0) -> --perturb 0 |
| #4445 | low | D17-k1-E4 | **STILL_OPEN** | zone_fields=5, not_turned_on=2 -> --perturb not_turned_on=0 |

## Notes

- Every harness ran against a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` with extracted `r12pre/find/D17-k1` and `r12pre/find/D17-k2` scripts and `PYTHONPATH=tests/hastub`.
- `#4441` is verified `FIXED`: `silent_cap_reason.py` reports `fuse_blamed=0` on unconfigured fuse with silent mode enabled while still reporting `fuse_true=192` with a real 16 A fuse guard, matching ancestor commit `9b02fb8330c27c2984874cf15034d841c515019e` (closing `#4441`).
- Wrapper-timeout notes: `#4434` `--perturb` and all four `#4438` arms ran past the 600 s shell wrapper limit on a contended 4-CPU host (load average 14-22) and completed writing full `RESULT` lines through `RESULT swapins=0` afterward; `#4439` baseline printed all `RESULT` lines through `RESULT swapins=0` before `timeout 180` fired (`rc=124`), and `#4439` `--fix` exited `0`.
- Prework refs `prework/r12/4430`, `prework/r12/4436`, and `prework/r12/4439` were inspected only as leads and not applied.
