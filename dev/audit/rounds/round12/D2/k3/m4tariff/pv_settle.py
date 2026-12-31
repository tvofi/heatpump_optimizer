"""M4 currency-pv-export, settlement side: is the PV export price applied piecewise
when a settled interval's energy was covered by surplus?

Metric (one line): per price_source (entity, tibber) and price_shape, ratio =
(money the real `HeatPumpOptimizerCoordinator._accumulate_energy` books into
`_energy_totals["total_cost"]` for a 30-min, 2 kW interval at 12:00 local, pending
snapshot priced by `_get_current_price()`) / (the plan's own price for the same
energy at the same step, `HeatPumpOptimizer._energy_cost_fn` with forecast surplus
s = 3 kW and export 0.40 SEK/kWh, i.e. export*min(P,s)+import*max(P-s,0)).
Count key: the booked money in total_cost vs the closure's returned cost.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/pv_settle.py [--surplus KW]
Expected if the export price were applied piecewise on both sides: ratio = 1 (tol 1e-9).
Null control / perturbation: --surplus 0 (no sun) must give ratio 1 in every cell.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import asyncio
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _rig  # noqa: E402
from _rig import np, datetime, timedelta, dt_util, STHLM, UTC, PROFILES  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from unittest import mock  # noqa: E402
import profiles  # noqa: E402
from harness import FakeState  # noqa: E402
import heatpump_optimizer.coordinator as C  # noqa: E402
import heatpump_optimizer.price_model as PM  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402

SURPLUS = float(sys.argv[sys.argv.index("--surplus") + 1]) if "--surplus" in sys.argv else 3.0
DAY = datetime(2026, 5, 20, tzinfo=STHLM)
N = 96
P_KW = 2.0
EXPORT_ORE = "40"


def rows(profile):
    p = profiles.prices(profile, DAY.replace(tzinfo=None))
    out = []
    for d in (-1, 0, 1):
        for q in range(96):
            t = (DAY + timedelta(days=d)).astimezone(UTC) + timedelta(minutes=15 * q)
            out.append((t.astimezone(STHLM).isoformat(), float(p[q])))
    return out


def build(profile, source):
    r = rows(profile)
    states = {"sensor.export": FakeState(EXPORT_ORE, unit="öre/kWh")}
    cfg = dict(pv_enabled=True, pv_peak_kw=6.0, pv_export_price_entity="sensor.export")
    if source == "entity":
        states["sensor.price"] = FakeState(str(r[96][1]), attributes={
            "raw_today": [{"start": s, "value": v} for s, v in r], "unit_of_measurement": "SEK/kWh"})
        c = _rig.coord([], states=states, price_source="entity", price_entity="sensor.price",
                       tibber_token="", **cfg)
        asyncio.run(c._fetch_tibber_prices())
    else:
        payload = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
            "today": [{"total": v, "startsAt": s} for s, v in r]}}}]}}}

        async def fake_post(session, token, body):
            return 200, payload
        c = _rig.coord([], states=states, price_source="tibber", **cfg)
        with mock.patch.object(PM, "_tibber_post", fake_post), \
             mock.patch.object(C, "async_get_clientsession", lambda hass: object()):
            asyncio.run(c._fetch_tibber_prices())
    return c


def cell(profile, source):
    c = build(profile, source)
    noon = DAY.replace(hour=12)
    dt_util.freeze(noon)
    try:
        prices = c._price_series(N, DAY, 0)[0]
        pend = {"when": dt_util.now(), "price": c._get_current_price(), "spot_price": c._current_spot_price(),
                "grid_fee": 0.0, "power": P_KW, "space_power": P_KW, "dhw_power": 0.0}
        export = c._pv_export_price()
    finally:
        dt_util.freeze(None)
    c._accumulate_energy(SimpleNamespace(actual_power_kw=P_KW), 0.5, pend)
    booked = c._energy_totals["total_cost"]
    opt = HeatPumpOptimizer(ThermalModel(ThermalParameters()), OptimizationConfig(pv_export_price=export))
    surplus = np.zeros(N)
    surplus[48:50] = SURPLUS  # the two quarters 12:00-12:30
    opt._pv_surplus = surplus
    power = np.zeros(N)
    power[48:50] = P_KW
    planned = float(opt._energy_cost_fn(prices, 0.25)(power))
    return booked, planned, export, prices[48]


print(f"RESULT surplus_kw={SURPLUS}")
for source in ("entity", "tibber"):
    rs = []
    for prof in PROFILES:
        b, pl, ex, imp = cell(prof, source)
        r = b / pl if abs(pl) > 1e-12 else float("nan")
        rs.append(r)
        print(f"cell price_source={source} price_shape={prof}: import={imp:.3f} export={ex:.3f} "
              f"booked={b:.4f} SEK plan_priced={pl:.4f} SEK ratio={r:.4f}")
    rs = np.array(rs)
    print(f"RESULT {source}_ratio_range=[{np.nanmin(rs):.4f},{np.nanmax(rs):.4f}] ratio")
    print(f"RESULT {source}_cells_off_by_1e-9={int(np.sum(np.abs(rs - 1) > 1e-9))} of {rs.size}")
_rig.footer()
