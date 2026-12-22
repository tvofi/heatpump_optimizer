# Round 12 Intake Re-verification: `R12V-D3-1`

- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Total findings: 14
- `STILL_OPEN`: 13
- `FIXED`: 1
- `HARNESS_BROKEN`: 0

Baseline `tests/guard_pins.py` passed (`rc=0`, `ALL 614 GUARD PIN CHECKS PASSED`).
All 18 finding probes reproduced their `20d2f3a9e5` behavior deltas against baseline (5 `D3-k1` lines shifted by -3 to -15 / +4 lines and were re-run at the exact moved production line).
Slow closure drivers (`tests/features.py`, `tests/entities.py`, `tests/features_plan.py`, `tests/env_drift.py`) were not re-run per mutant; diff inspection from `20d2f3a9e5` to `3b7bae2f98` confirmed only `#4717` received a pinning test (PR `#4812`, `tests/guard_pins.py:8170`).

| Issue | Sev | Finding IDs | Status | Key Measurement |
|---|---|---|---|---|
| #4716 | high | D3-k1-5 | `STILL_OPEN` | `dhw_kwh` `5.3254 -> 2.1000 kWh`, `dhw_min_0600_0830` `45.860 -> 30.512 degC` (null unchanged); `guard_pins.py` rc=0 |
| #4717 | high | D3-k1-7 | `FIXED` | line 5430->5435; `cop_scale_after_10` `1.000000 -> 0.737424`; mutated `guard_pins.py` rc=1 (`4 of 614 GUARD PIN CHECKS FAILED`) |
| #4718 | medium | D3-k1-1 | `STILL_OPEN` | line 3094->3091; end `plan_cost` `65.5893 -> 66.3734 SEK` (`2.917e+00 kW`); start `73.7033 -> 73.2797 SEK` (`1.171e+00 kW`); null `0.000e+00`; `guard_pins.py` rc=0 |
| #4719 | medium | D3-k1-8 | `STILL_OPEN` | line 582->586; lo/hi `current_displace` `-20.0/+20.0 -> 0.0`, `boundary_resend_skipped` `False -> True`; null unchanged; `guard_pins.py` rc=0 |
| #4720 | medium | D3-k2-2 | `STILL_OPEN` | `setpoint_step` `1.0 -> 0.0`, `exception` `none -> ZeroDivisionError`; `guard_pins.py` rc=0 |
| #4721 | medium | D3-k2-1,D3-k2-6 | `STILL_OPEN` | `reason_keys_in_frozen_lines` `0 -> 1` (`features_surface.py` rc=0, `guard_pins.py` rc=0); `receipts_kept_after_roll` `24 -> 25` (`guard_pins.py` rc=0) |
| #4722 | low | D3-k2-3,D3-k2-5,D3-k2-7 | `STILL_OPEN` | `sigma3_varying_errors` `0.43 -> 0.46`; `promise_95step_tank` `96 -> 0`; `promises_kept_after_4_midnights` `2 -> 4` (`suite_check_len_eq_constant=1`); `guard_pins.py` rc=0 |
| #4723 | low | D3-k2-9 | `STILL_OPEN` | `unconfigured_text_is_none` `1 -> 0` (`ok=0` both); `guard_pins.py` rc=0 |
| #4724 | low | D3-k1-2,D3-k1-3 | `STILL_OPEN` | line 1453->1445 `lp_shape` `192x192 -> 288x288` (`features_model.py` rc=0, `guard_pins.py` rc=0); line 1979->1964 `extend_calls` `2 -> 80` (`guard_pins.py` rc=0) |
| #4725 | low | D3-k1-4 | `STILL_OPEN` | `sign_issue_source` `fixed -> rules` (`-0.10 SEK/kWh`); null unchanged; `guard_pins.py` rc=0 |
| #4726 | medium | D3-k3-1 | `STILL_OPEN` | `dhwl510` `differs=1` (null `differs=0`); `guard_pins.py` rc=0 |
| #4727 | medium | D3-k3-2 | `STILL_OPEN` | `away293` `base=1.0 mutant=24.0 differs=1` (null `differs=0`); `guard_pins.py` rc=0, `features_inputs.py` rc=0 |
| #4728 | medium | D3-k3-4 | `STILL_OPEN` | `freq165` `base=[0.05] mutant=[0.042] differs=1` (null `differs=0`); `guard_pins.py` rc=0 |
| #4729 | medium | D3-k3-7 | `STILL_OPEN` | `presets264` `upper_floor_thermal_mass` `4.55 -> 1.4` `differs=1` (null `differs=0`); `guard_pins.py` rc=0, `features_model.py` rc=0 |
