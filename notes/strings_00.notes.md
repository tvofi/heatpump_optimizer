# D6 strings_00 notes (baseline 20d2f3a9)

## Counts
- units 1629 (one ledger row each; `awk -F'\t' 'NF!=7'` = 0)
- no-claim 572 (labels, titles, menu items, pure instructions)
- claim 1057: true 996, false 6, stale 2, unverifiable 53

## Findings (3)
1. medium: pump duty Off/Observe and the mode-entity text say the operating mode is never written outside Control. With No cooling circuit on, `supply_hold.return_heating` writes it (cooling to heating) under Off and Observe too. Harness `s00/h3.py 1 off` gives MODE_WRITES=1 (observe: 1; no_cooling off: 0). Units 8c9a6d4543(.1,.2), 61125bab1a, b6c5358b63.
2. low/stale: the tibber_token text says "hourly electricity prices". Tibber is asked for quarter-hourly first (price_model.py:952). Units 0a2f06617f(.1).
3. low: the device_prefill dhw_setpoint text says "register (0194H), times 0.1". The Tuya route maps DHWSET at scale 1.0 (device_prefill.py:132). Unit 332ac3f569.

## Notable non-findings (checked, held)
- Night floor 0.5 K below: optimizer.get_temp_bounds `min_temp - 0.5`. Economy 1.5 K, window 1 K, 15 °C floor: coordinator._floor_widening plus away.solve_bands.
- Horizon 24 h: optimizer.py:2927.
- Preset arithmetic at 100 m² from `presets.derive`: radiator loop mass 0.2 and transfer 0.2; floor slab mass 10 and transfer 1.0. Fast mass 0.020 for timber and 0.055 for masonry.
- GCHV register text against modbus_prefill: 0194H/0195H/0196H = 404/405/406, ×0.1. 02C8H/02C9H = 712/713, gated on 711. 02CAH = 714, 7//days. 0206H/0207H = 518/519. 100DH = 4109. Max power = capacity/COP. 601 = 7 means no heater.
- Fault hold after 10 min, on by default (fault_hold.py:45). 12 K floor-return refusal (slab_seed.py:30).
- 500 L quick-setup buffer against the 35 L default. Store from 100 L (BUFFER_STORE_MIN_VOLUME).
- Wood tank: top−5 °C, mean of two probes, +2 °C margin. Loose wood billed at 0.60 of packed (1140/1900). Furnace efficiency 10–95 %. Flue probe trusted 60 min (const.py:1871).
- Assistant: hpo-suggest/1 with at most 12 items; AI Task times out at 60 s. MIN_WINDOW_MINUTES=15. Fewer than four price steps refused. REFIT_SETTLED_DAYS=3. BLOCK_HOURS=2.
- Pump arbiter: flow gate 25 °C, return 20 °C (25−5). Feedback start hold 5 min, deadband 10 %. FLOW_HEAT_C_MAX 70; flow_heat_c min 30. Flow-curve offset clamp 15 K, supply max 75 °C.
- Combi: presets 0.85/0.95/0.75 and 30/150/0 L; effectiveness range 0.1–1; potable limit 3 L; needs dhw on, buffer as store and no coil (thermal_model.py:316). ErP S/45 K = 65−20.
- Heat curve: writes_today+2 > budget, so 0 or 1 writes nothing. 12×365=4380 < 7000; 19×365=6935, 20×365=7300. Dwell 60 min; offset band 3 K.
- Partload derate limit band/(band+p_max) (thermal_model.py:2519). Modulation auto rule = can_duty_cycle.
- COP sensor range 0.5–10 (flow_meter.py:49). "estimat" id mark. Up to 8 PV forecast entities, stale after 1440 min, spellings forecast/detailedForecast/detailedHourly/watts.
- Rooms up to 32, lift cap 1 °C, gates economy/window/away/manual/two-zone/holiday.
- Freq writes at most once per 300 s. No-cooling retry 5 min. Duty ledger 24 h (log_steps). Debug collection 7 d, 1-min trace, 15-min self-test budget. Sysid sweep 5 levels × 0.5 h = 2.5 h. Price tiles 75 % cap over 30 days.
- All-settings redaction: TO_REDACT = token, name, location keys, presence/return/holiday-calendar entities.
- VAT: total×vat+surcharge (price_model.py:840).

## Unverifiable (53 rows), with reasons
External market or product facts: Swedish tariff habits, Nord Pool 13:00, glazing g-values, typical COP ranges, Luxtronik hysteresis, air-to-air ~3. Advice or qualitative wording: comfort-weight magnitudes, "0 is fine for almost everyone" (the QoS default is 1). One statement about a release older than this tree. The disclaimer sentence. A global negative ("the only insight feature that changes plans"), which was not enumerated.

## Gaps
- Behavioural claims are marked true on a targeted read of the deciding symbol. No runtime harness was driven for each one; numeric claims were each checked against a constant or a schema.
- The longer pump_duty_mode description continues in strings_01.
- Options strings.json:1996 has the same dhw_setpoint text on the modbus_prefill (GCHV-only) page, where it is true.
- Translations are out of this chunk.
- `$SP/wt` has gitignored `__pycache__` dirs written by Python imports (this seat's and parallel seats'). `git status` shows no tracked change. Perturbations ran in `$SP/wt_strings_00` and were restored with `git checkout -- .` (clean).
