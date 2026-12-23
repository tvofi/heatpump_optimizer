"""Judge, round 12 late D5/D6: D5-s4-07 (night window ending at midnight) and D6-s11-07 (silent cap from a live reading).
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 j_quiet.py [--perturb]
Metric A: 5-minute instants of a week that the spec calls silent and next_gchv_window's window does not cover.
Metric B: silent_cap_kw at fraction 0.9, nameplate 4 kW, per live heat-pump power reading.
--perturb: A, an end of 24 h is 00:00 of the next day; B, the live reading is not read."""
import sys, os
from datetime import datetime, timedelta, timezone
from harness import FakeState
from heatpump_optimizer import quiet_windows as Q, const as C
P = "--perturb" in sys.argv
if P:
    old = Q._gchv_at
    Q._gchv_at = lambda d, h, tz: old(d + timedelta(days=1), h - 24, tz) if h >= 24 else old(d, h, tz)
    Q.measured_ceiling_kw = lambda *a: None
cov = lambda w, h: w is not None and (w[0] <= h < w[1] if w[0] < w[1] else h >= w[0] or h < w[1])
for spec in ("10:00-11:00, 20:00-24:00", "Mon 20:00-24:00, Tue-Sun 20:00-23:00", "10:00-11:00, 20:00-23:00", "20:00-24:00", "22:00-06:00"):
    s = m = 0
    for i in range(7 * 288):
        t = datetime(2026, 1, 5, tzinfo=timezone.utc) + timedelta(minutes=5 * i)
        if Q.inside_silent(spec, None, t):
            s += 1; m += not cov(Q.next_gchv_window(t, spec), t.hour + t.minute / 60)
    print(f"RESULT A spec='{spec}' silent={s} not_held={m}")
cfg = {"heat_pump_power_entity": "sensor.hp", C.CONF_SILENT_MODE_FRACTION: 0.9}
for kw in (None, 0.0, 0.02, 1.0, 2.6, 3.0, 3.6, 4.0):
    st = None if kw is None else FakeState(str(kw), unit="kW", last_updated=datetime.now(timezone.utc))
    print(f"RESULT B reading={kw} cap={Q.silent_cap_kw(cfg, lambda e: st if e == 'sensor.hp' else None, 4.0)}")
print("RESULT load1=%.2f" % os.getloadavg()[0])
