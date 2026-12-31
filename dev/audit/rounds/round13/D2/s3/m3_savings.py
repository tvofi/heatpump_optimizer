"""D2.M3 savings-identity on 60 cells: layout x mixing_valve_mode x month, through the coordinator's own booking.

Metric: residual = |published row - oracle| over savings_sek, baseline_sek, actual_sek (currency), the oracle adding
baseline minus realised cost interval by interval: baseline_kw*dt*price*(metered/planned) + stored/cop at the
realised price - metered*price - fuel. An old-basis month must state no saving (None) and keep its actual cost.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_savings.py [--shard i/n] [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (linux x86-64): residual <= 0.011 (rows round to cents).
Key: the published row. --perturb prices the reference 1 % high in add_savings_settlement: residual rises.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import asyncio, copy, json, profiles
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from harness import FakeHass, FakeEntry
from heatpump_optimizer import coordinator as K, ledger as LG
from heatpump_optimizer.accuracy import AccuracySample
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
from homeassistant.util import dt as dt_util
UTC, TZ = timezone.utc, ZoneInfo("Europe/Stockholm")
dt_util.as_local = lambda d: d.astimezone(TZ)
if "--perturb" in sys.argv:
    _b = LG.book_priced
    LG.book_priced = lambda l, w, line, kwh, at, ex: _b(l, w, line, kwh, (at[0] * (1.01 if line == "savings_baseline" else 1), at[1]), ex)
LAY = {"no_valve": {}, "single_tank_valve": {}, "slab_shunt": {}, "valve_upper_direct_slab": {},
       "two_tank_4way": {"wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0, "wood_furnace_enabled": True}}
MODES = ("manual", "none", "smart_read", "smart_write")
MONTHS = ("whole", "upgraded_mid_month_from_previous_release", "buffer_above_curve")


def plan(layout, mode, hot):
    cfg = {**profiles.house(two_zone=True, dhw=False), "tibber_token": "x", "weather_entity": "weather.home", "topology_layout": layout,
           "mixing_valve_mode": mode, "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0, **LAY[layout]}
    if mode == "smart_write":
        cfg["mixing_valve_write_entity"] = "number.valve_write"
    c = K.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    b = G.make(two_zone=True, dhw=False, config_overrides={k: v for k, v in cfg.items() if k not in ("tibber_token", "weather_entity")},
               state_overrides={"buffer_tank_temperature": 60.0 if hot else 32.0, **({"wood_tank_temperature": 55.0} if layout == "two_tank_4way" else {})})
    r = b["optimizer"].optimize(inputs=profiles.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"],
                                wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"], start_time=G.START))
    return c, b, r


cells = [(l, m, mo) for l in LAY for m in MODES for mo in MONTHS]
worst, ratios, unsettled = 0.0, [], 0
cache = {}
for layout, mode, month in shard(cells):
    hot = month == "buffer_above_curve"
    key = (layout, mode, hot)
    c, b, r = cache[key] = cache.get(key) or plan(*key)
    c = K.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=dict(c.config_entry.data)))
    wood = layout == "two_tank_4way"
    rng = np.random.default_rng(7)
    acc = dict(b=0.0, a=0.0, bk=0.0, ak=0.0, pk=0.0, st=0.0, cop=0.0, n=0, fuel=0.0)
    acts = [O._settlement_at(r, i) for i in range(96)]
    t, end, half = datetime(2026, 1, 1, tzinfo=TZ).astimezone(UTC), datetime(2026, 2, 1, tzinfo=TZ).astimezone(UTC), datetime(2026, 1, 14, tzinfo=TZ).astimezone(UTC)
    upg = month.startswith("upgraded")
    old_basis_from = LG.REFERENCE_BASIS - 1
    first = True
    while t < end:
        if upg and first and t >= half:   # the previous release's file: JSON round trip, its own basis stamp, v1 migration
            first = False
            doc = json.loads(json.dumps({"ledger": c._ledger.as_dict()}))
            for m in doc["ledger"]["months"].values():
                m["meta"][LG.REFERENCE_BASIS_META] = {"sum": float(old_basis_from), "count": 1}
                m["meta"].pop(LG.FUEL_ACCOUNT_META, None)
            async def ld(_d=doc):
                return _d
            c._ledger_store.async_load = ld
            asyncio.run(c._async_load_ledger())
        lo = t.astimezone(TZ); i = (lo.hour * 4 + lo.minute // 15 - (G.START.hour * 4 + G.START.minute // 15)) % 96
        s = acts[i]; P = r.power_schedule[i]; act = max(0.0, P * (0.93 + 0.1 * rng.random())); price, fee = r.prices[i] * (1 + .01 * lo.day), 0.25
        fuel = {"fuel": {"wood": [1.5, 0.4]}, "wood_heated": False} if wood else {}
        c._accumulate_energy(AccuracySample(when=lo, actual_power_kw=act), 0.25,
                             {"when": lo, "power": P, "space_power": P, "dhw_power": 0.0, "spot_price": price, "grid_fee": fee, **{k: s.get(k) for k in LG.SETTLEMENT_KEYS}, **fuel})
        if s.get("baseline_kw") is None:
            unsettled += 1
        p = price + fee
        acc["b"] += s["baseline_kw"] * .25 * p; acc["a"] += act * .25 * p; acc["ak"] += act * .25; acc["pk"] += P * .25; acc["bk"] += s["baseline_kw"] * .25
        if s.get("stored_kw_th") is not None and s.get("steady_cop") is not None:
            acc["st"] += s["stored_kw_th"] * .25; acc["cop"] += s["steady_cop"]; acc["n"] += 1
        acc["fuel"] += 1.5 * .25 * .4 if wood else 0.0
        t += timedelta(minutes=15)
    rows = {x["month"]: x for x in c._ledger.savings_months(datetime(2026, 2, 3, tzinfo=TZ), wood_configured=wood)}
    row = rows["2026-01"]
    cal = acc["ak"] / acc["pk"] if acc["pk"] >= 1 else 1.0
    st = cal * acc["st"] / (acc["cop"] / acc["n"]) * acc["a"] / acc["ak"] if acc["n"] and acc["ak"] else 0.0
    wb = acc["b"] * cal + st
    want = wb - acc["a"] - acc["fuel"]
    res = max(abs(row["baseline_sek"] - wb), abs(row["actual_sek"] - acc["a"]))
    if upg:
        ok = row["savings_sek"] is None and row["old_basis"]
        res = max(res, 0.0 if ok else 99.0)
    elif row["below_meter_floor"]:
        ok = row["savings_sek"] is None and acc["bk"] < .5 * acc["ak"]
        res = max(res, 0.0 if ok else 99.0)
    else:
        res = max(res, abs((row["savings_sek"] if row["savings_sek"] is not None else 1e3) - want))
    worst = max(worst, res)
    one = sum(a["baseline_kw"] * .25 * q for a, q in zip(acts, r.prices)) - r.predicted_cost + sum((a.get("stored_kw_th") or 0) * .25 / max(a.get("steady_cop") or 1e9, 1e-3) for a in acts) * r.predicted_cost / max(sum(r.power_schedule) * .25, 1e-9)
    ratios.append(one - r.predicted_savings)
    print(f"CELL {layout} {mode} {month} modelled={b['optimizer'].model.params.topology_layout} residual={res:.4f} savings={row['savings_sek']} oracle={want:.2f} "
          f"base={row['baseline_sek']} actual={row['actual_sek']} cal={row['meter_calibration']} below={row['below_meter_floor']} | plan_day booked={one:.2f} predicted={r.predicted_savings:.2f} deferred={r.deferred_energy_cost:.2f}", flush=True)
print(f"RESULT cells={len(ratios)} cells\nRESULT max_residual={worst:.4f} currency\nRESULT unsettled_intervals={unsettled} intervals")
print(f"RESULT booked_minus_predicted_day_max_abs={max(map(abs, ratios)):.3f} currency")
footer()
