"""M4 price-folding, settlement side: realised cost of a settled interval vs the
exact integral of the price series against the drawn power.

Metric (one line): per cell (price_shape x resolution), over one plain day of
settlement cycles (default 30-min optimization_interval, cycles at :07/:37 — the
DataUpdateCoordinator interval is not clock-aligned), rel_err =
(sum of `_energy_totals["total_cost"]` booked by the real
`HeatPumpOptimizerCoordinator._accumulate_energy` from a pending snapshot priced by
`_get_current_price()` at the interval start) / (integral of entry price x power
at 1-minute resolution) - 1.
Count key: the money the production settlement books (_energy_totals total_cost).
Arms: power=responsive (3 kW in quarters at or below the day's 40th price
percentile, else 0.5 kW: the shape a cost-minimising plan takes) and
power=constant (2 kW, null control for price-responsiveness).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/price_settle.py [--interval MIN] [--phase MIN]
Expected if folding were lossless: rel_err = 0 (tol 1e-12) in every cell.
Perturbation: --interval 15 --phase 0 (cycles on the quarter grid) must move
every cell to 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _rig  # noqa: E402
from _rig import np, datetime, timedelta, dt_util, STHLM, UTC, PROFILES  # noqa: E402
from types import SimpleNamespace  # noqa: E402
import profiles  # noqa: E402
from heatpump_optimizer import coordinator as CO  # noqa: E402


def arg(name, default):
    return int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


INTERVAL = arg("--interval", 30)
PHASE = arg("--phase", 7)
DAY = datetime(2026, 1, 14, tzinfo=STHLM)
FIRST = (DAY - timedelta(days=1)).astimezone(UTC)
_cache = {}


def price(profile, t_utc, res):
    loc = t_utc.astimezone(STHLM)
    d0 = loc.replace(hour=0, minute=0, second=0, microsecond=0)
    key = (profile, d0.date())
    if key not in _cache:
        _cache[key] = profiles.prices(profile, d0.replace(tzinfo=None))
    q = (loc.hour * 60 + loc.minute) // 15
    if res == "15min":
        return float(_cache[key][q]) + 0.013 * ((q % 4) - 1.5)
    return float(np.mean(_cache[key][(q // 4) * 4:(q // 4) * 4 + 4]))


def run(profile, res, arm):
    minutes = 15 if res == "15min" else 60
    entries = _rig.entries_from(lambda t: price(profile, t, res), FIRST, 72, minutes)
    c = _rig.coord(entries)
    day_q = [price(profile, (DAY + timedelta(minutes=15 * q)).astimezone(UTC), res) for q in range(96)]
    cut = float(np.percentile(day_q, 40))

    def power(t_utc):
        if arm == "constant":
            return 2.0
        return 3.0 if price(profile, t_utc, res) <= cut + 1e-12 else 0.5

    t = DAY.astimezone(UTC) + timedelta(minutes=PHASE)
    end = t + timedelta(hours=24)
    exact = 0.0
    while t < end:
        dt_util.freeze(t.astimezone(STHLM))
        pend = {"when": dt_util.now(), "price": c._get_current_price(),
                "spot_price": c._current_spot_price(), "grid_fee": 0.0,
                "price_steps": __import__("heatpump_optimizer.ledger",fromlist=["x"]).price_steps(dt_util.now(), CO._price_reads(c)) , "power": 0.0, "space_power": 1.0, "dhw_power": 0.0}
        pend["price_steps"] = [(*r, None) for r in pend["price_steps"]]
        dt_util.freeze(None)
        mins = [t + timedelta(minutes=m) for m in range(INTERVAL)]
        pw = [power(m) for m in mins]
        exact += sum(price(profile, m, res) * p for m, p in zip(mins, pw)) / 60.0
        c._accumulate_energy(SimpleNamespace(actual_power_kw=float(np.mean(pw))), INTERVAL / 60.0, pend)
        t += timedelta(minutes=INTERVAL)
    booked = c._energy_totals["total_cost"]
    return booked / exact - 1.0, booked, exact


print(f"interval={INTERVAL} min phase={PHASE} min")
summary = {}
for arm in ("responsive", "constant"):
    vals = []
    for prof in PROFILES:
        for res in ("15min", "hourly"):
            r, b, e = run(prof, res, arm)
            vals.append((r, prof, res))
            print(f"arm={arm} price_shape={prof} resolution={res}: booked={b:.4f} exact={e:.4f} rel_err={r:+.4%}")
    rs = np.array([v[0] for v in vals])
    # leave-one-out: drop the cell most favourable to the claim (largest |rel_err|)
    j = int(np.argmax(np.abs(rs)))
    loo = np.delete(rs, j)
    summary[arm] = (rs, loo, vals[j])
    print(f"RESULT {arm}_mean_rel_err={rs.mean():+.5f} ratio")
    print(f"RESULT {arm}_range_rel_err=[{rs.min():+.5f},{rs.max():+.5f}] ratio")
    print(f"RESULT {arm}_max_abs_rel_err={np.max(np.abs(rs)):.5f} ratio")
    print(f"RESULT {arm}_loo_mean_rel_err={loo.mean():+.5f} ratio (dropped {vals[j][1]}/{vals[j][2]})")
    print(f"RESULT {arm}_cells_nonzero={int(np.sum(np.abs(rs) > 1e-12))} of {rs.size}")
_rig.footer()
