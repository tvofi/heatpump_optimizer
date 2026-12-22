# Round 12 Intake Re-verification: R12V-D12-1

- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Counts: **STILL_OPEN: 5** | **FIXED: 0** | **HARNESS_BROKEN: 0**

| Issue | Sev | Finding IDs | Status | Key Baseline Measurement | Perturbation / Null Control |
|---|---|---|---|---|---|
| #4585 | low | D12-k1-1 | STILL_OPEN | `phantom_rows=10 count` (minimal=2, dhw=1, two_zone=1, two_zone_dhw=0, wood=2, pv=2, onoff=2) | `--gate`: `phantom_rows=0 count`; null `two_zone_dhw`: `0` |
| #4586 | medium | D12-k2-3 | STILL_OPEN | `nowrite_adopted_steps_per_cycle=[96, 96, 96]`, `nowrite_adopted_cycles=3`, `nowrite_valve_writes=0`, `nowrite_model_mode=smart_write`, `savings=33.1536` | `--perturb gate`: `nowrite_adopted_cycles=0`, `nowrite_model_mode=manual`, `savings=32.2724`; null `write`: `adopted_cycles=3`, `writes=1`, `savings=33.1536` (unchanged) |
| #4587 | medium | D12-k3-1 | STILL_OPEN | `unseen_mode_noprobe_absorbed_kw=4.000 kW` (`span_space_kw=[3.0, 7.0, 3.0]`, `cop_refusal=[None]`) | `--perturb`: `-0.217 kW` (`blended_duty`); null: `no_charge=0.000`, `seen_mode_noprobe=-0.283`, `unseen_mode_probe=0.000` (`span_open`, no house fold) |
| #4588 | medium | D12-k3-2 | STILL_OPEN | `switch_only_cold=2 steps` (`0.155 kWh`), `climate_switch_only_cold=2` (`0.155 kWh`), `switch_only_mild=4` (`0.835 kWh`), `climate_switch_only_mild=4` (`0.835 kWh`) | `perturb_add_setpoint`, `perturb_on_off`, `perturb_monotone`: all `0`; nulls `null_all_features*`: all `0` |
| #4589 | low | D12-k2-2,D12-k3-3 | STILL_OPEN | `k3_B_ecl_attrs`: `fabricated_fields=6 count`; `m2_setup` (shimmed `C.PLATFORMS`): `--arm minimal` `lever_claims=3 hits`, `writes=0` | `k3_B_ecl_attrs --perturb=gate`: `0`, `--null`: `0`; `m2_setup` (shimmed) `--perturb honest_publish`: `2`, `--arm ref`: `0` (`writes=17`) |

## Harness Notes

- Harnesses for #4586, #4587, #4588, and #4589 live on `refs/heads/r12pre/find/D12-k2` and `refs/heads/r12pre/find/D12-k3` in addition to `refs/heads/r12pre/find/D12-k1` (#4585).
- #4586 (`m4_valve.py`): the combined baseline + perturb shell call timed out at 600s under host contention (`load1=11.33-21.82`). Per-arm execution completed cleanly with identical readings to the r12pre judge run.
- #4587: `refs/heads/prework/r12/4587` exists unmerged and was treated strictly as a lead, not applied to the baseline.
- #4589 (`m2_setup.py`): unmodified execution exits `1` at import time in `m2_slots.py:143` with `AttributeError: module 'heatpump_optimizer.const' has no attribute 'PLATFORMS'` (removed in commit `0fb23b7499` / #4674; now `heatpump_optimizer.PLATFORM_LIST`). An in-memory `C.PLATFORMS` shim reproduced `lever_claims=3 -> 2` cleanly, `k3_B_ecl_attrs.py` exited `0` unmodified, and `heat_curve.py:326` still returns `True` unconditionally when no arm is configured.
