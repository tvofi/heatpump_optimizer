"""D2.M4 price-folding, dst-and-month-days, capacity-peak-once, grid-fee-windows, currency-pv-export: 32 cells.

Metric: residual = |production - brute-force oracle| per cell (currency, currency/kWh or kW); each oracle walks real
minutes or steps in UTC and shares no production code.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_tariff.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (linux x86-64): every residual <= 1e-9.
Key: delivered step prices, bills and ledger lines. --perturb adds 1 % to finite prices known_prices_for returns,
fees interval_fee returns, peaks billed_peak_kw returns and pv.paid_price's result: every family's residual rises.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import profiles
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from harness import FakeHass, FakeEntry
from heatpump_optimizer import coordinator as K, tariff as TF, grid_fee as GF, price_model as PM, ledger as LG, const as KC, pv as PV
from homeassistant.util import dt as dt_util
UTC, TZ = timezone.utc, ZoneInfo("Europe/Stockholm")
try:
    dt_util.set_default_time_zone(TZ)
except AttributeError:
    dt_util.DEFAULT_TIME_ZONE = TZ
dt_util.as_local = lambda d: d.astimezone(TZ)
if "--perturb" in sys.argv:
    k0 = K.known_prices_for; K.known_prices_for = lambda *a, **k: [1.01 * v for v in k0(*a, **k)]
    f0 = GF.GridFeeSchedule.interval_fee; GF.GridFeeSchedule.interval_fee = lambda *a, **k: (lambda v: None if v is None else v * 1.01)(f0(*a, **k))
    b0 = TF._billed_peak_kw; TF._billed_peak_kw = lambda *a: b0(*a) * 1.01
    p0 = LG.paid_price; LG.paid_price = lambda *a: p0(*a) * 1.01
W = {}


def cell(fam, name, res, note=""):
    W.setdefault(fam, []).append(abs(res))
    print(f"CELL {fam} {name} residual={abs(res):.2e} {note}", flush=True)


def coord(**cfg):
    return K.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={**profiles.house(), "tibber_token": "x", "weather_entity": "weather.home", **cfg}))


def entries(shape, day, ndays, res):
    """Real-time entries over ndays local days; quarters ripple so an hour is not flat."""
    base = profiles.prices(shape, datetime(2026, 1, 15))
    t = datetime(day.year, day.month, day.day, tzinfo=TZ).astimezone(UTC)
    e = day + timedelta(days=ndays)
    end = datetime(e.year, e.month, e.day, tzinfo=TZ).astimezone(UTC)
    out = []
    while t < end:
        lo = t.astimezone(TZ)
        q = [base[lo.hour * 4 + i] * (1 + 0.07 * i) + 0.001 * lo.day for i in range(4)]
        out.append((t, sum(q) / 4, 1.0)) if res == "hourly" else out.extend((t + timedelta(minutes=15 * i), q[i], 0.25) for i in range(4))
        t += timedelta(hours=1)
    return out


def feed(es):
    return [{"total": v, "starts_at": t.astimezone(TZ).isoformat(), "level": "NORMAL"} for t, v, _ in es]


SH = ["flat", "shoulder", "summer_negative", "summer_typical", "winter_extreme", "winter_moderate", "winter_narrow", "winter_typical"]
day = datetime(2026, 1, 15)
for shape in SH:
    for res in ("15min", "hourly"):
        es = entries(shape, day, 2, res)
        c = coord(); c._prices = feed(es)
        got = c._price_series(192, day.replace(tzinfo=TZ), 0)
        bill = abs(got[0].sum() * .25 - sum(v * h for _, v, h in es))
        off = c._price_series(100, day.replace(tzinfo=TZ), 37)[0]
        want = [next(v for t, v, h in reversed(es) if t <= day.replace(tzinfo=TZ).astimezone(UTC) + timedelta(minutes=15 * (37 + i))) for i in range(100)]
        cell("price-folding", f"{shape}/{res}", max(bill, float(np.abs(off - want).max()), 0.0 if got[1].all() else 9.0))

for label, d in (("23h", datetime(2026, 3, 29)), ("25h", datetime(2026, 10, 25)), ("month_boundary", datetime(2026, 1, 31))):
    worst, notes = 0.0, []
    for res in ("15min", "hourly"):
        es = entries("winter_typical", d, 2, res)
        c = coord(grid_fee_mode="rules", grid_fee_rules="mon-sun 06:30-21:15 = 0.31\nsat-sun = 0.07\nfeb = 0.05"); c._prices = feed(es)
        n = int(sum(h for *_, h in es) * 4)
        pr, known, _, fee = c._price_series(n, d.replace(tzinfo=TZ), 0)
        starts = K.utc_step_starts(d.replace(tzinfo=TZ), n, timedelta(minutes=15), 0)
        assert len({s.astimezone(UTC) for s in starts}) == n and known.all()
        def f(m):
            lo = m.astimezone(TZ); h = lo.hour + lo.minute / 60
            return .31 * (6.5 <= h < 21.25) + .07 * (lo.weekday() >= 5) + .05 * (lo.month == 2)
        of = np.array([np.mean([f(s.astimezone(UTC) + timedelta(minutes=j)) for j in range(15)]) for s in starts])
        worst = max(worst, abs((pr - fee).sum() * .25 - sum(v * h for _, v, h in es)), float(np.abs(fee - of).max()))
        notes.append(f"{n}steps")
    # a settled interval across the day's seams and the month end books its kWh once, by month
    led, oracle, w = LG.MonthlyLedger(), {}, datetime(d.year, d.month, d.day, 0, 10, tzinfo=TZ).astimezone(UTC)
    es = entries("winter_typical", d, 3, "15min")
    for _ in range(90):
        rows = tuple((t.astimezone(TZ), v, 0.2, None, None) for t, v, _ in es if w - timedelta(minutes=15) < t < w + timedelta(minutes=30))
        for p in LG.interval_parts({"when": w.astimezone(TZ), "price_steps": rows}, 0.5):
            LG.book_metered(led, p, LG.Metered(1.0, 0.0, 0.0, ("", 0.0), 2.0), p.hours / 0.5, {})
        for j in range(30):
            m = w + timedelta(minutes=j)
            v = next(v for t, v, _ in reversed(es) if t <= m) + 0.2
            a = oracle.setdefault(m.astimezone(TZ).strftime("%Y-%m"), [0, 0]); a[0] += 1 / 30; a[1] += v / 30
        w += timedelta(minutes=30)
    for mo, (kwh, sek) in oracle.items():
        l = led.line(mo, "space"); worst = max(worst, abs(l["kwh"] - kwh), abs(l["sek"] - sek), abs(led.line(mo, "spot")["sek"] + led.line(mo, "grid_fee")["sek"] - sek))
    mh = LG.month_hours(d.replace(day=15, tzinfo=TZ))
    cell("dst-and-month-days", label, worst, f"{notes} month_hours={mh:g} months={sorted(oracle)}")

for shape in SH:
    b = G.make(price_profile=shape, opt_overrides=dict(peak_price_per_kw=20.0, peak_threshold_kw=6.5, baseline_load_kw=1.5))
    r = b["optimizer"].optimize(inputs=profiles.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], start_time=G.START))
    plan = np.array(r.power_schedule) + np.array(r.dhw_power_schedule)
    # a month of metered days through the tracker, booked every sample
    tar, trk, led, days = TF.CapacityTariff(enabled=True, price_per_kw=60.0), TF.PeakTracker(), LG.MonthlyLedger(), {}
    rng, t = np.random.default_rng(3), datetime(2026, 1, 1, tzinfo=TZ).astimezone(UTC)
    for i in range(96 * 34):
        lo = t.astimezone(TZ); f = 0.6 + 0.5 * np.random.default_rng(lo.toordinal()).random()
        kw = 1.5 + plan[(lo.hour * 4 + lo.minute // 15) % 96] * f
        trk.observe(lo, kw, tar)
        for mo, pk in trk.billing_statements(tar):
            led.book_capacity(mo, pk, tar.price_per_kw)
        days.setdefault(lo.strftime("%Y-%m"), {}).setdefault(lo.date(), {}).setdefault(lo.hour, []).append(kw)
        t += timedelta(minutes=15)
    top = sorted((max(np.mean(q) for q in d.values()) for d in days["2026-01"].values()), reverse=True)[:3]
    res = abs(led.line("2026-01", "capacity")["sek"] - 60.0 * np.mean(top))
    # the published plan charge against a brute top-k of day peaks (also whether D2-s3-06 reproduces)
    house, st = plan + 1.5, G.START
    win = {}
    for i, v in enumerate(house):
        s = st + timedelta(minutes=15 * i); win.setdefault((s.date(), s.hour), []).append(v)
    dp = {}
    for (dd, _), v in win.items():
        dp[dd] = max(dp.get(dd, 0.0), np.mean(v) - 6.5)
    xs = sorted(dp.values())
    want, small = 20.0 * sum(sorted(dp.values(), reverse=True)[:3]), 20.0 * xs[0]
    res2 = abs(r.peak_cost - round(want, 3))
    # five synthetic days with k=3: largest-k and smallest-k differ
    bill = TF.PeakBilling(threshold_kw=5.0, price_per_kw=20.0, window_minutes=60, dt_hours=.25, window_days=np.repeat(np.arange(5), 24))
    syn = np.concatenate([5.0 + (j + 1) * plan / max(plan.max(), 1e-9) for j in range(5)])
    dmax = [max(np.mean(syn[96 * j + 4 * q:96 * j + 4 * q + 4]) - 5.0 for q in range(24)) for j in range(5)]
    pc = TF.peak_cost(syn, np.zeros(480), bill)
    res3 = abs(pc - 20.0 * sum(sorted(dmax)[-3:]))
    # the published path (_grid_report) over 48 h, three dates, a threshold every date exceeds, k = 1 and 2
    from dataclasses import replace
    o, two, res4, seen = b["optimizer"], np.concatenate([plan, plan * .8]), 0.0, []
    for kk in (1, 2):
        o.config = replace(o.config, peak_threshold_kw=1.6, peak_count=kk)
        dp = {}
        for i in range(0, 192, 4):
            s = st + timedelta(minutes=15 * i); dp[s.date()] = max(dp.get(s.date(), 0.0), float(np.mean(two[i:i + 4]) + 1.5 - 1.6))
        w4 = 20.0 * sum(sorted(dp.values(), reverse=True)[:kk]); g4 = o._grid_report(two, np.full(192, 1.5), .25, st)["peak_cost"]
        res4 = max(res4, abs(g4 - round(w4, 3))); seen.append((g4, round(20.0 * sum(sorted(dp.values())[:kk]), 3)))
    cell("capacity-peak-once", shape, max(res, res2, res3, res4), f"published={r.peak_cost} oracle={want:.3f} 48h_published_vs_smallest={seen} five_days={pc:.3f} smallest3={20 * sum(sorted(dmax)[:3]):.3f}")

RULE = "nov-mar mon-fri 06:00-22:00 = 0.40\napr-oct 22:30-05:15 = -0.05\nsat-mon 11:20-13:00 = 0.11"
def orule(m):
    lo = m.astimezone(TZ); h = lo.hour + lo.minute / 60; r = 0.10
    if lo.month in (11, 12, 1, 2, 3) and lo.weekday() < 5 and 6 <= h < 22: r += .40
    if 4 <= lo.month <= 10 and (h >= 22.5 or h < 5.25): r -= .05
    if lo.weekday() in (5, 6, 0) and 11 + 20 / 60 - 1e-9 <= h < 13: r += .11
    return r
for mode, cfg, ent in (("none", {}, None), ("entity", {"grid_fee_mode": "entity", "grid_fee_fixed": .1}, .37), ("rules", {"grid_fee_mode": "rules", "grid_fee_fixed": .1, "grid_fee_rules": RULE}, None)):
    s, worst = GF.GridFeeSchedule.from_config(cfg), 0.0
    for d in (datetime(2026, 1, 16), datetime(2026, 3, 28), datetime(2026, 3, 31), datetime(2026, 10, 24), datetime(2026, 10, 31), datetime(2026, 7, 5)):
        st = K.utc_step_starts(d.replace(tzinfo=TZ), 288, timedelta(minutes=15), 3)
        o = np.array([np.mean([0.0 if mode == "none" else .47 if mode == "entity" else orule(x.astimezone(UTC) + timedelta(minutes=j)) for j in range(15)]) for x in st])
        worst = max(worst, float(np.abs(s.fee_vector(st, ent) - o).max()))
        t0 = st[7].astimezone(UTC) + timedelta(minutes=4)
        if mode == "rules":
            worst = max(worst, abs(s.interval_fee(t0.astimezone(TZ), (t0 + timedelta(minutes=47)).astimezone(TZ)) - np.mean([orule(t0 + timedelta(minutes=j)) for j in range(47)])))
    cell("grid-fee-windows", mode, worst, f"rules={len(s.rules)}")

for src in ("tibber", "entity"):
    worst, es = 0.0, entries("summer_negative", day, 1, "15min")
    if src == "tibber":
        pay = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [{"total": v, "startsAt": t.astimezone(TZ).isoformat(), "level": "NORMAL"} for t, v, _ in es], "tomorrow": []}}}]}}}
        for q in (pay, pay["data"]):
            rows = PM.prices_from_tibber_payload(q)
            if isinstance(rows, list): break
        assert isinstance(rows, list), rows
        worst = max(abs(a["total"] - v) for a, (_, v, _) in zip(rows, es)) if len(rows) == len(es) else 9.0
    else:
        for unit, sc in (("SEK/kWh", 1), ("öre/kWh", 100), ("EUR/MWh", 1000), ("cent/kWh", 100)):
            rows = PM.prices_from_entity_attributes({"unit_of_measurement": unit, "raw_today": [{"start": t.astimezone(TZ).isoformat(), "end": (t + timedelta(minutes=15)).astimezone(TZ).isoformat(), "value": v * sc} for t, v, _ in es]}, 1.25, 0.08)
            assert isinstance(rows, list), rows
            worst = max(worst, max(abs(a["total"] - (v * 1.25 + .08)) for a, (_, v, _) in zip(rows, es)) if len(rows) == len(es) else 9.0)
    b = G.make(); o = b["optimizer"]; rng = np.random.default_rng(5)
    c = coord(); c._prices = rows; pr = c._price_series(96, day.replace(tzinfo=TZ), 0)[0]
    for ex in (-0.1, 0.0, 0.2, 0.9):
        sur, dr = np.maximum(0, rng.normal(1, 2, 96)), rng.uniform(0, 6, 96)
        o._pv_surplus, o.config.pv_export_price = sur, ex
        orc = sum(.25 * (ex * min(d, s) + p * max(d - s, 0)) for p, d, s in zip(pr, dr, sur))
        fn = o._energy_cost_fn(pr, .25)
        lp = sum(.25 * d * LG.drawn(((.25, float(p), float(s)),), ex, float(d))[0] for p, d, s in zip(pr, dr, sur))
        worst = max(worst, abs(fn(dr) - orc), abs(fn(dr[None])[0] - orc), abs(lp - orc))
    cell("currency-pv-export", src, worst, f"rows={len(rows)}")
for k, v in W.items():
    print(f"RESULT {k.replace('-', '_')}_max_residual={max(v):.3e} currency_or_kW cells={len(v)}")
print(f"RESULT cells={sum(map(len, W.values()))} cells")
footer()
