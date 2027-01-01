"""verify-D14-2 / D14-s3-71 (own harness). Metric: capacity line (SEK) of the frozen January receipt against the bill computed
here from the raw hourly means (top-N distinct days x price), by the phase at which cycles fall after the clock's half hour.
The load is built from a seeded profile, not from the production tracker. Full production cycles, unpatched order.
Run: cd <audit tree>; PYTHONPATH=tests/hastub python3 $HOME/verify-D14-2/v_receipt.py   (4 child processes, about a minute)
Expected: phase 0 -> gap 0; a later phase -> gap > 0 only when the last hour of the month is a billed peak."""
import os
for v in ("OMP_NUM", "OPENBLAS_NUM", "MKL_NUM", "NUMEXPR_NUM", "VECLIB_MAXIMUM"): os.environ.setdefault(v + "_THREADS", "1")
import sys, json, asyncio, pathlib, tempfile, subprocess, time
R = pathlib.Path.cwd(); sys.path[:0] = [str(R / x) for x in ("tests/hastub", "tests", "custom_components")]
def child(phase_s, last_kw, n, fix):
    os.environ["HPO_PLANDATA"] = tempfile.mkdtemp()
    from datetime import datetime, timedelta, timezone as tz
    import replay
    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.util import dt as du
    from heatpump_optimizer import coordinator as cm
    w = replay.InProcessWorker(); cm._ensure_worker = lambda: w
    src = json.loads((R / "tests/replay/synthetic-dhw-only.json").read_text())["entry"]
    o = dict(src["options"], peak_tariff_enabled=True, peak_tariff_price_per_kw=45.0, peak_tariff_window_minutes=60,
             peak_tariff_peaks_averaged=n, optimization_interval=30, house_power_entity="sensor.house_power")
    h = FakeHass()
    async def fc(_): return {"weather.weather": {"forecast": [{"datetime": (du.utcnow() + timedelta(hours=i)).isoformat(), "temperature": 0.0, "wind_speed": 2.0, "precipitation": 0.0, "condition": "cloudy"} for i in range(48)]}}
    h.services.async_register("weather", "get_forecasts", fc)
    c = cm.HeatPumpOptimizerCoordinator(h, FakeEntry(data=dict(src["data"]), options=o))
    async def ns(): c._open_meteo = None
    c._fetch_solar_forecast = ns
    if fix:
        real = c._record_accuracy
        def rec(): c._track_realised_peak(); return real()
        c._record_accuracy = rec
    t = datetime(2026, 1, 31, 20, tzinfo=tz.utc) + timedelta(seconds=phase_s); hours = {}
    while t < datetime(2026, 2, 1, 1, 30, tzinfo=tz.utc):
        du.freeze(t); kw = last_kw if (t.month, t.hour) == (1, 23) else 4.0
        if t.month == 1: hours.setdefault(t.hour, []).append(kw)
        for e, s, u in (("indoor_temp", 21, "°C"), ("outdoor_temp", 0, "°C"), ("dhw_temp", 52, "°C"), ("heat_pump_power", 1, "kW"), ("house_power", kw, "kW")):
            h.states.set("sensor." + e, FakeState(str(float(s)), last_updated=t, last_reported=t, attributes={"unit_of_measurement": u}))
        h.states.set("select.heat_pump_mode", FakeState("auto", last_updated=t, last_reported=t))
        h.states.set("weather.weather", FakeState("cloudy", last_updated=t, last_reported=t, attributes={"temperature": 0.0, "wind_speed": 2.0}))
        d = t.replace(hour=0, minute=0, second=0); day = lambda k: [{"startsAt": (d + timedelta(hours=i + 24 * k)).isoformat(), "total": 1.0, "level": "NORMAL"} for i in range(24)]
        h.states.set("sensor.price", FakeState("1.0", last_updated=t, last_reported=t, attributes={"raw_today": day(0), "raw_tomorrow": day(1), "unit_of_measurement": "SEK/kWh"}))
        c.data = asyncio.run(c._async_update_data()); t += timedelta(minutes=30)
    bill = 45.0 * max(sum(v) / len(v) for v in hours.values())  # one day seen: its top hour is the whole statement
    r = c._month_reports["2026-01"]["lines"]["capacity"]["sek"]; l = c._ledger.months["2026-01"]["lines"]["capacity"]["sek"]
    print(f"RESULT phase={phase_s}s last_hour_kw={last_kw} peaks={n} fixed={fix} bill={bill:.1f} receipt={r:.1f} ledger={l:.1f} gap={bill - r:.1f} SEK", flush=True)
if __name__ == "__main__":
    if len(sys.argv) > 2: child(int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])); sys.exit()
    J = [(0, 8, 1, 0), (5, 8, 1, 0), (900, 8, 1, 0), (900, 8, 1, 1), (900, 3, 1, 0), (900, 8, 3, 0)]; ps = []
    for j in J:
        while sum(p.poll() is None for p in ps) >= 2: time.sleep(.2)
        ps.append(subprocess.Popen([sys.executable, __file__, *map(str, j)], stderr=subprocess.DEVNULL))
    print("exits", [p.wait() for p in ps]); print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0 (counts only)")
