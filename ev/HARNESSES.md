# The finders' harnesses, base c30f79a4c5 against the work in progress

Unchanged harness from its audit commit, unless it says "ported": then only the moved names were replaced (the copies in `harness/`).

| finding | harness | base | now | |
|---|---|---|---|---|
| D1-s2-01 | D1/s2/h2_weather_fallback.py | empty and none first: 20.0 K, 7.66 kWh; ended: 16.0 K, 36.86 kWh | 0.0 K, 46.08 kWh; 0.0 K, 8.2 kWh | degC as published, kWh ported |
| D1-s3-01 | D1/s3/weather_unusable.py | 17.01 and 17.30 K, stale None, 0 warnings | 0.00 K, stale 0.0, 1 warning | ported |
| D1-s3-02 | D1/s3/cycle_faults.py | 12 pump and 7 fee warnings in 6 cycles | 2 (one a pump) and 1 | ported |
| D1-s3-71 | D1/s3-twin/m6_tibber_shape.py | 3 crashes (7 before R13-FIX-TIBBER-HOME) | 0 | ported |
| D1-s3-72 | D1/s3-twin/m6_tibber_token.py | 3 | 0 | |
| D1-s3-78 | D1/s3-twin/m5_ecl110_sub.py | silent 1 | 0 | ported: reads the package's logger, not the coordinator's alone |
| D1-s3-79 | D1/s3-twin/m5_open_meteo_fence.py | 2 | 0 | |
| D10-s1-02 | D10/s1/auth_shape.py | missed 2, flow disagrees 1 | 0, 0 | |
| D10-s1-74 | D10/s1-twin/bronze_silver_checks.py | other account 1, wrong entry 1 | 1, 0 | the first reads flat: it replaces validate_tibber_token by "ok", so no account is named; the check "reauthentication takes a new token of the same account" in tests/features_cycle.py asks it through the session |
| D14-s1-02 | D14/s1/static_seams.py | 9 | 5 | left: PRICE_SOURCE_ENTITY (pinned equal by tests/debug_collect.py), and KEEP_MONTHS, MODE_NONE, _SLACK, _TALLY_MAX, each two separate rules |
| D2-s3-71 | D2/s3-twin/h_m4_dup_last_slot.py | 1 and 4 steps dropped | 0 and 0 | ported |
| D2-s3-72 | D2/s3-twin/h_m4_neg_sigma.py | -0.834305 | 0.233465 | |
| D2-s3-78 | D2/s3-twin/h_m4_cent_symbol.py | 15.0 | 0.15 | |
| D9-s1-75 | D9/s1-twin/open_meteo_scan.py --perturb scale_10x | 266.3 ms | 1.4 ms | its iteration count is calls times length, so it reads flat |
