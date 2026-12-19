# Lens-2 harness for D17-k2-6. Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k2-6.py
# Promise: strings.json day_end_hour "Hour of the evening when the night-time temperature
# takes over"; comfort_weight "20 or more behaves almost like an ordinary thermostat".
# Own metric (an ordinary setback thermostat holds the day setpoint until the switch):
#   lead_h = hours before day_end_hour at which the planned room first sits >= 0.3 K
#            below the configured day comfort and stays below it until day_end (0 = held);
#   last_hour_gap = mean(day comfort - T) over the final day hour, K.
# House from the questionnaire path (describe), default emitters, flat price 1.0,
# comfort_weight 20 (the slider maximum). Controls: no setback (night = day), and cw 5.
import os, sys, asyncio
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round12/D17/k2"))
import c_rig as rig
import numpy as np

def run(day, night, end, cw, emitter):
    temp = {"comfort_temp_day": day, "comfort_temp_night": night, "day_end_hour": end, "day_start_hour": 7,
            "target_temperature": day, "min_temperature": 19.0}
    data, options = asyncio.run(rig.walk(path="describe", temp=temp, quest={"lower_floor_emitter": emitter}))
    options = {**options, "comfort_weight": cw}
    _h, _e, c = rig.build(data, options, price_kind="flat", indoor=str(day))
    reason, res, T, P, hrs, pr = rig.solve(c)
    ts = res.timestamps
    # first evening in the horizon
    idx_end = next(i for i, t in enumerate(ts) if t.hour == end % 24 and t.minute == 0 and i > 0)
    step_h = (ts[1] - ts[0]).total_seconds() / 3600
    gap = day - T[:idx_end]
    lead = 0.0
    i = idx_end - 1
    while i >= 0 and gap[i] >= 0.3:
        lead += step_h; i -= 1
    nlast = int(round(1 / step_h))
    return lead, float(gap[idx_end - nlast:idx_end].mean()), float(gap[max(0, idx_end - int(8 / step_h)):idx_end - int(4 / step_h)].mean())

for emitter in ("floor", "radiators"):
    for (day, night, end, cw, tag) in ((21.0, 19.5, 22, 20.0, "setback_cw20"), (21.0, 21.0, 22, 20.0, "null_nosetback_cw20"),
                                      (21.0, 19.5, 22, 5.0, "setback_cw5"), (21.0, 20.5, 20, 20.0, "setback0.5_end20_cw20")):
        lead, last, mid = run(day, night, end, cw, emitter)
        print(f"RESULT {emitter}_{tag}: lead_h={lead:.2f} h last_hour_gap={last:.3f} K gap_8to4h_before={mid:.3f} K")
