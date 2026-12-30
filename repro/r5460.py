"""Reviewer's own reproductions for (54.2) and (60 d)."""
import os, random, sys
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from heatpump_optimizer import const as C, wood_fuel as wf, scenario_offer as so, scenario_savings as ss
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.grid_fee import GridFeeSchedule

t0 = datetime(2026, 1, 15, tzinfo=timezone.utc)
K = wf.liters_to_kwh(20.0, "birch", "packed", 75.0)
def share(start, end, dt=0.25, n=96, base=t0):
    ts = [base + timedelta(hours=dt * i) for i in range(n)]
    s = [{"start": start.isoformat(), "end": end.isoformat(), "liters": 20.0}]
    return round(sum(wf.wood_slots_to_kw(s, ts, dt, "birch", "packed", 75.0)) * dt / K, 4)
m = lambda x: t0 + timedelta(minutes=x)
print("energy booked / energy burnt: mid-step 60 min", share(m(7.5), m(67.5)), "| 5 min inside a step", share(m(65), m(70)),
      "| aligned hour (null)", share(m(60), m(120)), "| hour steps, 30 min slot", share(m(75), m(105), 1.0, 24), "| starts 30 min before the horizon", share(m(-30), m(30)))
rng, worst = random.Random(1), 0.0
for _ in range(400):
    a = rng.uniform(0, 1000); b = a + rng.uniform(1, 400)
    worst = max(worst, abs(share(m(a), m(b)) - 1.0))
print("worst error over 400 random slots", worst)
z = ZoneInfo("Europe/Stockholm"); d = datetime(2026, 10, 25, 0, 0, tzinfo=z)
print("across the autumn clock change", share(datetime(2026, 10, 25, 1, 7, tzinfo=z), datetime(2026, 10, 25, 4, 7, tzinfo=z), base=d.astimezone(timezone.utc)))

H = 1768435200
def maps(kwh=None, kunit="kWh", field="change", kind="tot_id", tout=None, tunit="°C", price=None, punit="SEK/kWh", raw=None, runit="SEK/kWh", cur=None, fee=None, funit="SEK/kWh"):
    st, me = {}, {}
    def put(s, f, v, u):
        if v is not None: st[s] = [{"start": H, f: v}]; me[s] = (1, {"unit_of_measurement": u})
    put("s.e", field, kwh, kunit); put("s.t", "mean", tout, tunit); put("s.p", "mean", price, punit); put("s.r", "mean", raw, runit); put("s.c", "mean", cur, punit); put("s.f", "mean", fee, funit)
    t = {"tot_id": None, "eng_id": None, "pwr_id": None, "tout_id": "s.t", "tout_fb_id": None, "scen_ent_id": "s.p", "ext_stat_id": None, "cur_price_id": "s.c", "raw_price_id": "s.r"}
    t[kind] = "s.e"
    ec = EntryConfig.from_mapping({C.CONF_GRID_FEE_ENTITY: "s.f"} if fee is not None else {})
    x = ss.BackfillContext(cfg=ec, schedule=GridFeeSchedule.from_config(ec), opt_config=None, thermal_model=None, vat=1.0, surcharge=0.0)
    r = so._build_hourly_maps(st, me, t, x, timezone.utc)
    return {k: list(v.values()) for k, v in r.items() if isinstance(v, dict) and v}
for name, kw in {
    "3.5 kWh": dict(kwh=3.5), "3500 Wh, handed over as 3.5": dict(kwh=3.5, kunit="Wh"), "0.0035 MWh, as 3.5": dict(kwh=3.5, kunit="MWh"),
    "power 3500 W, as 3.5": dict(kwh=3.5, kunit="W", field="mean", kind="pwr_id"), "power 3.5 kW": dict(kwh=3.5, kunit="kW", field="mean", kind="pwr_id"),
    "large house 120 kWh": dict(kwh=120), "standby -0.01 kW (meter offset)": dict(kwh=-0.01, kunit="kW", field="mean", kind="pwr_id"),
    "outdoor -52": dict(tout=-52.0), "outdoor -71.2 (record)": dict(tout=-71.2), "outdoor -58 F, as -50": dict(tout=-50.0, tunit="°F"), "outdoor 104 F, as 40": dict(tout=40.0, tunit="°F"), "outdoor 999": dict(tout=999.0),
    "SEK 1.2/kWh": dict(price=1.2), "EUR 800/MWh": dict(price=800, punit="EUR/MWh"), "HUF 1600/kWh (cap hour 4 EUR)": dict(price=1600, punit="HUF/kWh"),
    "HUF 60000/MWh": dict(price=60000, punit="HUF/MWh"), "KRW 180": dict(price=180, punit="KRW/kWh"), "IDR 1445/kWh (house tariff)": dict(price=1445, punit="IDR/kWh"), "VND 2500/kWh": dict(price=2500, punit="VND/kWh"), "COP 900/kWh": dict(price=900, punit="COP/kWh"),
    "raw 45000 HUF/MWh": dict(raw=45000, runit="HUF/MWh"), "raw 120 EUR/MWh": dict(raw=120, runit="EUR/MWh"),
    "spike 1e6": dict(price=1e6), "spike 50000 kWh": dict(kwh=50000), "spike 500 SEK/kWh": dict(price=500), "spike 90 kWh in one hour": dict(kwh=90),
}.items():
    try: print(f"{name:36s} {maps(**kw)}")
    except Exception as e: print(name, "ERR", repr(e))  # noqa: BLE001
