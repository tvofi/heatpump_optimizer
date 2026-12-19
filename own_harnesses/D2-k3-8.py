"""Own harness, D2-k3-8 (lens 2). From repo root:
OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components HASTUB_TZ=Europe/Stockholm python3 SCR/own/D2-k3-8.py [--pv KW]
Metric: a PV-enabled coordinator (pv_peak 8 kW, export 0.30 SEK/kWh static, pv_production_entity reading
--pv kW fresh, house baseline 0.5 kW) settles one 30-min interval at 12:00 at 2 kW measured heat-pump draw
through the real pending snapshot and _accumulate_energy; own value = booked SEK per kWh
(total_cost / total_energy_kwh) vs the economic marginal price export*min(P, max(0,pv-0.5))/P + import*rest/P.
Reported: booked_per_kwh, economic_per_kwh, ratio, and whether booked moves between --pv 0 and --pv 6.
"""
import os, sys
os.environ.setdefault("HASTUB_TZ", "Europe/Stockholm")
from types import SimpleNamespace
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
TZ = ZoneInfo("Europe/Stockholm")
PV = float(sys.argv[sys.argv.index("--pv") + 1]) if "--pv" in sys.argv else 6.0
DAY = datetime(2026, 6, 10, tzinfo=TZ); NOON = DAY.replace(hour=12)
IMPORT = 0.90
prices = [{"total": IMPORT, "starts_at": (DAY + timedelta(minutes=15 * i)).isoformat(), "level": "NORMAL"} for i in range(96 * 2)]
dt_util.freeze(NOON)
states = {"sensor.pv": FakeState(str(PV * 1000), unit="W")}
try:
    states["sensor.pv"].last_updated = NOON; states["sensor.pv"].last_reported = NOON
except Exception:
    pass
c = HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
    "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0,
    "pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.30, "pv_production_entity": "sensor.pv"}))
c._prices = prices
pend = {"when": dt_util.now(), "price": c._get_current_price(), "spot_price": c._current_spot_price(),
        "grid_fee": c._current_grid_fee(NOON), "power": 2.0, "space_power": 2.0, "dhw_power": 0.0}
export = c._pv_export_price()
dt_util.freeze(NOON + timedelta(minutes=30))
c._accumulate_energy(SimpleNamespace(actual_power_kw=2.0), 0.5, pend)
dt_util.freeze(None)
booked = c._energy_totals["total_cost"] / c._energy_totals["total_energy_kwh"]
surplus = max(0.0, PV - 0.5)
cov = min(2.0, surplus)
econ = (export * cov + IMPORT * (2.0 - cov)) / 2.0
spot_line = c._ledger.line("2026-06", "spot")
print(f"RESULT pv_kw={PV} export={export:.2f} import={IMPORT:.2f}")
print(f"RESULT own_booked_per_kwh={booked:.4f} economic_per_kwh={econ:.4f} ratio={booked/econ:.4f} spot_line_sek_per_kwh={spot_line['sek']/spot_line['kwh']:.4f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
