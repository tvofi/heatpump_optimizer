Round 3 spike (never to merge). Run from the root of a checkout at main d8f38327b8
(with commit 853350e6f2 fetched for house3.py):

  python3 <spike/r3>/gen3.py <out>/rows3.json
  python3 <spike/r3>/read3.py <out>/rows3.json > <out>/read3.out
  python3 <spike/r3>/combi_check3.py > <out>/combi_check3.out
  HOUSE3_WORKERS=1 python3 -u <spike/r3>/house3_fast.py <spike/r2>/rows2.json <out>/measured_r2_worst.jsonl --source-r2 --idx 130
  HOUSE3_WORKERS=1 python3 -u <spike/r3>/house3_fast.py <spike/r2>/rows2.json <out>/measured_r2_worst.jsonl --source-r2 --no-twin --idx 136
  HOUSE3_WORKERS=2 python3 -u <spike/r3>/house3_fast.py <out>/rows3.json <out>/measured_r3.jsonl --idx 1,3,7,11,13,14,17,20,24,29,85,99
  HOUSE3_WORKERS=2 python3 -u <spike/r3>/house3_fast.py <out>/rows3.json <out>/measured_r3_small_valve.jsonl --no-twin --idx 25,28,32,116
  HOUSE3_WORKERS=1 python3 -u <spike/r3>/house3_fast.py <out>/rows3.json <out>/measured_r3_small_valve.jsonl --no-twin --idx 130,133,144
  HOUSE3_WORKERS=1 python3 -u <spike/r3>/house3_fast.py <out>/rows3.json <out>/measured_r3_small_valve.jsonl --no-twin --idx 112
  python3 -u <spike/r3>/verify_days3.py <out>/rows3.json > <out>/verify_days3.out

Committed outputs in spike/r3/:
- rows3.json: 163 houses, 0 refused (gate_switches_by_forms in gen3.py:main()),
  0 twin_confounded (grid_fee_mode owned by day), 0 companion clobbers.
- read3.out: CopyFilter self-test PASS, baseline oc_diff=[]/tp_diff=[]/cap_diff=False,
  5/5 coordinator-internal drop controls (ec_diff=[]) refused, unread list-valued
  entity control (pv_forecast_entities) refused, 12/12 round-2 controls refused.
- combi_check3.out: 8/8 pump_mode.cooling_spellings() hold+resume OK
  (CONF_NO_COOLING_CIRCUIT=False) and 8/8 return_heating OK (CONF_NO_COOLING_CIRCUIT=True).
- measured_r2_worst.jsonl: r2 i=130 and r2 i=136 measured individually (note: r2 i=130
  ran before exp_peak_thresh = float("inf") was fixed in read3.py, giving oc=1 from
  peak_threshold_kw; r2 i=136 and all 20 r3 runs have oc=0, tp=0, capd=False).
- measured_r3.jsonl: 12 unconfounded special-day houses (confound_keys=[] on 12/12).
- measured_r3_small_valve.jsonl: 8 small-buffer valve houses across all 3 valve layouts
  (oc=0, tp=0, capd=False on 8/8).
- i119_probe.txt: per-cycle trace of r3 i=119 (two_tank_4way, small, max, winter_mild),
  cycle 0 = 143.82 s CPU (218.98 s wall at load 8.36); cycle 1 exceeded 240 s wall cap.
- verify_days3.out: unconfounded alive proof for own_solar (with _solar_radiation_forecast)
  and power_tariff (with seeded monthly peak_tracker peaks).

Note (verdict Note 7): quiet-window cap checks in setup_outcomes.py must drive quiet
caps through the coordinator (quiet_windows.py), not pass np.full(96, 3.0) straight
to solve_inputs.
