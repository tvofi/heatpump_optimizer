"""Own harness, D2-k3-6 (lens 2). Run from repo root:
OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components HASTUB_TZ=Europe/Stockholm python3 SCR/own/D2-k3-6.py [--aligned]
Metric: one settled interval through the real pending snapshot (_get_current_price at start) and
_accumulate_energy at constant measured power 2 kW, over a price list with a step every 15 min
alternating 1.0/3.0 SEK/kWh; err = booked total_cost / sum_quarters(price_q * kWh_q) - 1, swept over
interval start phases 0..14 min (30-min interval). Month arm: 30-min interval starting 23:45 Jan 31
local (when ledger books), kWh booked under 2026-02 vs kWh drawn after midnight.
--aligned: interval starts on the quarter grid (phase 0) and length 15 min -> err must be 0.
"""
import os, sys
os.environ.setdefault("HASTUB_TZ", "Europe/Stockholm")
from types import SimpleNamespace
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

TZ = ZoneInfo("Europe/Stockholm"); UTC = timezone.utc
ALIGNED = "--aligned" in sys.argv
L = 15 if ALIGNED else 30
phases = [0] if ALIGNED else list(range(15))

def make(start_local, hours=48):
    prices = []
    for i in range(hours * 4):
        t = start_local + timedelta(minutes=15 * i)
        prices.append({"total": 1.0 if i % 2 == 0 else 3.0, "starts_at": t.isoformat(), "level": "NORMAL"})
    c = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
        "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0}))
    c._prices = prices
    return c

def p_at(start_local, t):
    i = int((t - start_local).total_seconds() // 900)
    return 1.0 if i % 2 == 0 else 3.0

def settle(c, t0, minutes, kw=2.0):
    dt_util.freeze(t0)
    pend = {"when": dt_util.now(), "price": c._get_current_price(), "spot_price": c._current_spot_price(),
            "grid_fee": c._current_grid_fee(t0), "power": kw, "space_power": kw, "dhw_power": 0.0}
    dt_util.freeze(None)
    before = c._energy_totals["total_cost"]
    c._accumulate_energy(SimpleNamespace(actual_power_kw=kw), minutes / 60.0, pend)
    return c._energy_totals["total_cost"] - before

base = datetime(2026, 1, 14, 0, 0, tzinfo=TZ)
errs = []
for ph in phases:
    c = make(base)
    t0 = base + timedelta(hours=10, minutes=ph)
    booked = settle(c, t0, L)
    exact = sum(p_at(base, t0 + timedelta(minutes=m)) * 2.0 / 60.0 for m in range(L))
    errs.append(booked / exact - 1.0)
print(f"RESULT own_interval_min={L} phases={len(phases)}")
print(f"RESULT own_err_range=[{min(errs):+.4f},{max(errs):+.4f}] nonzero={sum(abs(e)>1e-12 for e in errs)}/{len(errs)}")
# month arm
mstart = datetime(2026, 1, 31, 0, 0, tzinfo=TZ)
c = make(mstart)
t0 = mstart + timedelta(hours=23, minutes=(45 if not ALIGNED else 45))
settle(c, t0, L)
feb = c._ledger.line("2026-02", "space")["kwh"]; jan = c._ledger.line("2026-01", "space")["kwh"]
drawn_feb = 2.0 * max(0, L - 15) / 60.0
print(f"RESULT own_month jan_kwh={jan:.4f} feb_kwh={feb:.4f} drawn_after_midnight={drawn_feb:.4f} misbooked={drawn_feb - feb:.4f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
