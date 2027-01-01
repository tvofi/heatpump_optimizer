"""verify-D14-2 / D14-s3-72, 73, 74, 75 (own harness).
Run: cd <audit tree>; PYTHONPATH=tests/hastub python3 $HOME/verify-D14-2/v_gap.py
73/74 metric: house-power row (currency/month) the real sensor publishes from payloads built by the production seams
  (_track_realised_peak + _record_accuracy + _build_data_dict), over house meter yes/no x tariff on/off x interval; an absent entity reads None, as its reader does.
75 metric: mean(series)*720 h over the energy the advisor prices (outdoor_load_kw*outdoor_hours), on the two recorded meters' interval means.
72 metric: the outdoor row's kWh after n settled intervals over the same row after the whole recording, over every start time, both as shipped
  and with 75 corrected (so the two findings are not counted twice)."""
import os
for v in ("OMP_NUM", "OPENBLAS_NUM", "MKL_NUM", "NUMEXPR_NUM", "VECLIB_MAXIMUM"): os.environ.setdefault(v + "_THREADS", "1")
import sys, json, pathlib, statistics as st, tempfile
from datetime import timedelta
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
R = pathlib.Path.cwd(); sys.path[:0] = [str(R / x) for x in ("tests/hastub", "tests", "custom_components")]
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as du
from heatpump_optimizer import sensor as S, topology as T, coordinator as cm, tariff as tf
import replay
def payload(meter, tariff_on, interval):
    d = {"heat_pump_power_entity": "sensor.hp", "peak_tariff_enabled": tariff_on, "peak_tariff_price_per_kw": 90.0, "optimization_interval": interval}
    if meter: d["house_power_entity"] = "sensor.house"
    h = FakeHass(); h.config.currency = "EUR"; e = FakeEntry(data=d); c = cm.HeatPumpOptimizerCoordinator(h, e)
    for k in range(4):
        c._measured_power = 2.5; c._measured_house_power = (10.0 if k < 2 else 0.0) if meter else None
        c._track_realised_peak()
        c._pending_prediction = {"when": du.now() - timedelta(minutes=interval), "power": 2.0, "space_power": 2.0, "dhw_power": 0.0, "price": 1.0, "spot_price": 1.0, "predicted_temp": 21.0}
        c._record_accuracy()
    c.data = c._build_data_dict(); s = S.SensorGapAdvisorSensor(c, e); s.hass = h
    row = next(g for g in s._gaps() if g["key"] == "house_power_entity")
    return row["sek_per_month"], len(c.data["house_power_series"]), len(c.data["heat_pump_power_series"])
cells = {(m, t, i): payload(m, t, i) for m in (0, 1) for t in (0, 1) for i in (15, 30, 60)}
for k, v in cells.items(): print("  cell meter,tariff,interval", k, "-> row, house samples, pump samples", v)
print(f"RESULT house_row_nonzero_cells={sum(v[0] > 0 for v in cells.values())} of {len(cells)}")
t = tf.PeakTracker(); t.house_samples = [9.0]
print(f"RESULT house_samples_survive_restart={int(any('house' in k for k in t.as_dict()))} (1 would let a removed meter leave a series behind)")
print(f"RESULT seeded_house_row_15min={T.peak_miss_sek([10]*4+[0]*4,[0]*8,45,60,count=3):.1f} vs own 1 h mean 10 kW*45/3=150.0; 30min series same call={T.peak_miss_sek([10,10,0,0],[0]*4,45,60,count=3):.1f}")
def means(fx, minutes=30):
    f = json.loads((R / f"tests/replay/{fx}.json").read_text()); c = {**f["entry"]["data"], **f["entry"]["options"]}; e = c.get("heat_pump_power_entity")
    if not e or e not in f["states"]: return e, None
    rows = [(replay._ts(r[0]), replay._num(r[1]), (r[2] or {}).get("unit_of_measurement")) for r in f["states"][e]]
    a, b = replay._ts(f["window"]["start"]), replay._ts(f["window"]["end"]); out = []
    while a + timedelta(minutes=minutes) <= b:
        z = a + timedelta(minutes=minutes); num = den = 0.0
        for i, (at, v, u) in enumerate(rows):
            s, x = max(a, at), min(z, rows[i + 1][0] if i + 1 < len(rows) else b)
            if x > s and v is not None: w = (x - s).total_seconds(); num += w * v * (0.001 if u == "W" else 1); den += w
        if den: out.append(num / den)
        a = z
    return e, out
kwh = lambda s: (lambda g: g["outdoor_load_kw"] * g["outdoor_hours"])(S._gap_probe_terms({}, s, [], 1.0))
def q(x): x = sorted(x); return f"min {x[0]:.2f} median {st.median(x):.2f} max {x[-1]:.2f}"
for fx in ("synthetic-dhw-only", "install-away"):
    e, m = means(fx)
    if not m: print(f"RESULT {fx}: no recorded heat pump meter ({e})"); continue
    on = sum(x > 0 for x in m) / len(m); true = sum(m) / len(m) * 720
    print(f"RESULT {fx} intervals={len(m)} nonzero_share={on:.3f} lowest_kw={min(m):.4f} understate_ratio={true / kwh(m) if kwh(m) else float('nan'):.3f}")
    sb = [max(x, 0.02) for x in m]; print(f"RESULT {fx}_with_20W_standby understate_ratio={sum(sb) / len(sb) * 720 / kwh(sb):.3f}")
    for n in (1, 4, 48):
        if n < len(m):
            W = [(m + m)[i:i + n] for i in range(len(m))]
            print(f"RESULT {fx} n={n} shipped estimate/full-window estimate: {q([kwh(w) / kwh(m) for w in W])}; with 75 fixed: {q([sum(w) / n * 720 / true for w in W])}; zero starts {sum(kwh(w) == 0 for w in W)}/{len(W)}")
print("RESULT null constant load understate_ratio=%.3f" % (3 * 720 / kwh([3.0] * 48)))
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0 (counts only)")
