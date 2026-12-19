"""M4 currency-pv-export: currency/unit conversion and the PV export price applied piecewise.

Metric (one line): per price_source, (a) max |step price from the real
`HeatPumpOptimizerCoordinator._fetch_tibber_prices` -> `_price_series` - stated price|,
where stated = raw x unit_scale x VAT + surcharge (entity; units SEK/kWh, kr/kWh,
öre/kWh, c/kWh, EUR/MWh, SEK/Wh, VAT 1.25, surcharge 0.10) or raw total untouched
(tibber; VAT 1.25 configured, must not apply); (b) |`_pv_export_price()` - 0.60| for an
export entity "60" "öre/kWh"; (c) max |`HeatPumpOptimizer._energy_cost_fn` - sum(export*min(P,s)
+ import*max(P-s,0))*dt| over 64 seeded draws of P and a midday surplus s, scalar and
[B,n] batch, on summer_negative and summer_typical prices (negative-import steps included).
Count key: prices the production seam delivers; the closure's returned cost.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/currency_pv.py [--perturb nounit|tibbervat|floormargin]
Expected: (a) 0 (tol 1e-12 SEK/kWh), (b) 0 (tol 1e-12), (c) < 1e-9 SEK.
Perturbations: nounit (price_model.normalize_price_per_kwh -> identity) moves entity (a) > 0;
tibbervat (Tibber rows also get VAT) moves tibber (a) > 0; floormargin (pv.import_margin
floored at 0, the pre-R9 rule) moves (c) > 0 on summer_negative.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import asyncio
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _rig  # noqa: E402
from _rig import np, datetime, timedelta, dt_util, STHLM, UTC  # noqa: E402
from unittest import mock  # noqa: E402
import profiles  # noqa: E402
from harness import FakeState  # noqa: E402
import heatpump_optimizer.coordinator as C  # noqa: E402
import heatpump_optimizer.price_model as PM  # noqa: E402
import heatpump_optimizer.pv as PV  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402

PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
DAY = datetime(2026, 7, 15, tzinfo=STHLM)
N = 96
UNITS = {"SEK/kWh": 1.0, "kr/kWh": 1.0, "öre/kWh": 0.01, "c/kWh": 0.01, "EUR/MWh": 0.001, "SEK/Wh": 1000.0}


def raw_rows(profile, scale):
    p = profiles.prices(profile, DAY.replace(tzinfo=None))
    rows = []
    for d in (-1, 0, 1):
        for q in range(96):
            t = (DAY + timedelta(days=d)).astimezone(UTC) + timedelta(minutes=15 * q)
            rows.append((t.astimezone(STHLM).isoformat(), float(p[q]) / scale))
    return rows, np.asarray(p, dtype=float)


def fetch(coord):
    asyncio.run(coord._fetch_tibber_prices())


def series(coord):
    dt_util.freeze(DAY.replace(minute=7))
    try:
        return coord._price_series(N, DAY, 0)[0]
    finally:
        dt_util.freeze(None)


def run_entity(profile, unit, scale):
    rows, truth = raw_rows(profile, scale)
    attrs = {"raw_today": [{"start": s, "value": v} for s, v in rows], "unit_of_measurement": unit}
    states = {"sensor.price": FakeState(str(rows[96][1]), attributes=attrs),
              "sensor.export": FakeState("60", unit="öre/kWh")}
    c = _rig.coord([], states=states, price_source="entity", price_entity="sensor.price",
                   price_vat=1.25, price_surcharge=0.10, pv_export_price_entity="sensor.export",
                   tibber_token="")
    fetch(c)
    got = series(c)
    want = truth * 1.25 + 0.10
    return float(np.max(np.abs(got - want))), c, got


def run_tibber(profile):
    rows, truth = raw_rows(profile, 1.0)
    payload = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
        "today": [{"total": v, "startsAt": s, "level": "NORMAL"} for s, v in rows[:192]],
        "tomorrow": [{"total": v, "startsAt": s, "level": "NORMAL"} for s, v in rows[192:]]}}}]}}}

    async def fake_post(session, token, body):
        return 200, payload
    states = {"sensor.export": FakeState("60", unit="öre/kWh")}
    c = _rig.coord([], states=states, price_source="tibber", price_vat=1.25, price_surcharge=0.10,
                   pv_export_price_entity="sensor.export")
    with mock.patch.object(PM, "_tibber_post", fake_post), \
         mock.patch.object(C, "async_get_clientsession", lambda hass: object()):
        fetch(c)
    return float(np.max(np.abs(series(c) - truth))), c, series(c)


def piecewise_err(prices, export):
    rng = np.random.default_rng(20261219)
    h = np.arange(N) * 0.25
    surplus = np.clip(4.0 * np.sin(np.pi * (h - 6.0) / 14.0), 0.0, None)
    cfg = OptimizationConfig(pv_export_price=export)
    opt = HeatPumpOptimizer(ThermalModel(ThermalParameters()), cfg)
    opt._pv_surplus = surplus
    fn = opt._energy_cost_fn(np.asarray(prices, dtype=float), 0.25)
    P = rng.uniform(0.0, 6.0, size=(64, N))
    want = np.array([np.sum(export * np.minimum(p, surplus) + prices * np.maximum(p - surplus, 0.0)) * 0.25
                     for p in P])
    scalar = np.array([fn(p) for p in P])
    batch = np.asarray(fn(P))
    neg = int(np.sum(np.asarray(prices) < 0))
    return float(max(np.max(np.abs(scalar - want)), np.max(np.abs(batch - want)))), neg


patches = []
if PERTURB == "nounit":
    patches.append(mock.patch.object(PM, "normalize_price_per_kwh", lambda v, u: v))
elif PERTURB == "tibbervat":
    orig = PM.prices_from_tibber_payload
    patches.append(mock.patch.object(PM, "prices_from_tibber_payload",
                                     lambda d: PM.apply_price_adjustments(orig(d), 1.25, 0.0)))
elif PERTURB == "floormargin":
    orig_m = PV.import_margin
    patches.append(mock.patch.object(PV, "import_margin", lambda p, e: np.maximum(orig_m(p, e), 0.0)))
for p in patches:
    p.start()

print(f"RESULT perturb={PERTURB}")
worst = {"entity": [0.0, 0.0, 0.0], "tibber": [0.0, 0.0, 0.0]}
for profile in ("summer_negative", "summer_typical"):
    for unit, scale in UNITS.items():
        err, c, got = run_entity(profile, unit, scale)
        exp = c._pv_export_price()
        pw, neg = piecewise_err(got, exp)
        print(f"cell price_source=entity profile={profile} unit={unit}: price_err={err:.3e} "
              f"export={exp:.4f} piecewise_err={pw:.3e} neg_import_steps={neg}")
        w = worst["entity"]
        w[0], w[1], w[2] = max(w[0], err), max(w[1], abs(exp - 0.60)), max(w[2], pw)
    err, c, got = run_tibber(profile)
    exp = c._pv_export_price()
    pw, neg = piecewise_err(got, exp)
    print(f"cell price_source=tibber profile={profile}: price_err={err:.3e} export={exp:.4f} "
          f"piecewise_err={pw:.3e} neg_import_steps={neg}")
    w = worst["tibber"]
    w[0], w[1], w[2] = max(w[0], err), max(w[1], abs(exp - 0.60)), max(w[2], pw)
for src, (a, b, cc) in worst.items():
    print(f"RESULT {src}_max_price_err={a:.3e} SEK/kWh")
    print(f"RESULT {src}_export_err={b:.3e} SEK/kWh")
    print(f"RESULT {src}_max_piecewise_err={cc:.3e} SEK")
for p in patches:
    p.stop()
_rig.footer()
