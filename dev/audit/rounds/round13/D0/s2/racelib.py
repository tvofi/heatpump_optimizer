"""Shared builders of round 13 D0-s2's harnesses (not a harness itself; import after the thread pin).

Grid cells are built by round 11 D0-s3's `d0s3_lib.build` (tests/golden.py:make plus the plant table), reused
unchanged. Every arm is one whole `HeatPumpOptimizer.optimize` call; an arm only appends seeds to the candidates
of `optimizer._multi_start_minimize` and may tighten `ftol` in `optimizer._scoped_minimize`. So a challenger is
shipped, projected, committed and scored by production's own code.
V = objective_value + _ranked_dhw_breach_cost (else dhw_breach_cost): what `optimizer._better_objective` ranks by.
"""
from __future__ import annotations

import os
import sys
import time
import zlib
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round11/D0/s3"))
import d0s3_lib as L  # noqa: E402
from golden import START  # noqa: E402,F401
from heatpump_optimizer import optimizer as om  # noqa: E402

DT = 0.25
WINTER = ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate")
COORDS = L.COORD_NAMES
_MS, _SCOPED = om._multi_start_minimize, om._scoped_minimize


def problem(cell, price=None):
    """(fresh optimizer, inputs) of a grid cell, or of `coord/<capture>/<price>`."""
    if cell.startswith("coord/"):
        _, name, pr = cell.split("/")
        return coord_record(name, price or pr)
    b = L.build(cell, price=price)
    return b["optimizer"], L.inputs_of(b)


def value(r):
    ranked = getattr(r, "_ranked_dhw_breach_cost", None)
    return float(r.objective_value) + float(r.dhw_breach_cost if ranked is None else ranked)


class Seeded:
    """Append `seeds` to every multi-start's candidates; `ftol` replaces production's where given."""

    def __init__(self, seeds=(), ftol=None):
        self.seeds, self.ftol, self.calls = [np.asarray(s, float) for s in seeds], ftol, 0

    def _ms(self, objective, candidates, bounds, *a, **kw):
        self.calls += 1
        lo, hi = (np.array(v, float) for v in zip(*bounds))
        extra = [np.clip(s, lo, hi) for s in self.seeds if s.size == lo.size]
        return _MS(objective, [*candidates, *extra], bounds, *a, **kw)

    def _scoped(self, *a, **kw):
        if self.ftol is not None:
            kw = {**kw, "options": {**(kw.get("options") or {}), "ftol": self.ftol}}
        return _SCOPED(*a, **kw)

    def __enter__(self):
        self._p = [mock.patch.object(om, "_multi_start_minimize", self._ms)]
        if self.ftol is not None:
            self._p.append(mock.patch.object(om, "_scoped_minimize", self._scoped))
        for p in self._p:
            p.start()
        return self

    def __exit__(self, *exc):
        for p in reversed(self._p):
            p.stop()
        return False


def run(opt, inputs, seeds=(), ftol=None):
    t = time.process_time()
    with Seeded(seeds, ftol) as s:
        r = opt.optimize(inputs=inputs)
    return r, time.process_time() - t, s.calls


def plan_of(r):
    s = np.asarray(r.power_schedule, float)
    d = np.asarray(r.dhw_power_schedule, float)
    return s, (d if d.size == s.size else np.zeros_like(s))


def structured(prices, base, plan, pmax):
    """Bang-bang on the cheapest steps at three energy fractions of the shipped plan, the thermostat baseline,
    full power, and the shipped plan's energy spread evenly."""
    n = plan.size
    order, out = np.argsort(prices[:n], kind="stable"), []
    e = max(float(plan.sum()), 0.05 * n * pmax)
    for f in (0.6, 1.0, 1.4):
        x, k = np.zeros(n), min(n, int(round(f * e / pmax)))
        x[order[:k]] = pmax
        out.append(x)
    out += [np.full(n, pmax), np.full(n, e / n)]
    if base is not None and len(base) == n:
        out.append(np.asarray(base, float))
    return out


def hops(plan, prices, pmax, cell, k=2):
    """The plan itself and k seeded variants: hour blocks moved, half of them towards cheaper hours."""
    rng = np.random.default_rng(zlib.crc32(cell.encode()))
    n, out = plan.size, [plan.copy()]
    b = 4
    nb = n // b
    pb = prices[: nb * b].reshape(nb, b).mean(axis=1)
    for j in range(k):
        x = plan.copy()
        for _ in range(max(2, nb // 6)):
            i, m = rng.integers(nb, size=2)
            if j % 2 == 0 and pb[i] < pb[m]:
                i, m = m, i
            si, sm = slice(i * b, i * b + b), slice(m * b, m * b + b)
            x[si], x[sm] = x[sm].copy(), x[si].copy()
        out.append(np.clip(x, 0, pmax))
    return out


def comfort(opt, inputs, r):
    """Degree-hours below and above the configured band over the plan's own walk, coldest and warmest zone."""
    h0 = inputs.start_time.hour + inputs.start_time.minute / 60.0
    zones = [np.asarray(z, float) for z in (
        [r.upper_temp_trajectory, r.lower_temp_trajectory] if opt.model.params.two_zone_enabled
        else [r.room_temp_trajectory]) if len(z)]
    if not zones:
        return 0.0, 0.0
    below = above = 0.0
    for z in zones:
        for i, t in enumerate(z[1:]):
            lo, hi = opt.config.get_temp_bounds((h0 + (i + 1) * DT) % 24)[:2]
            below += max(0.0, lo - t) * DT
            above += max(0.0, t - hi) * DT
    return below, above


def row(opt, inputs, r, cpu):
    s, d = plan_of(r)
    p = np.asarray(inputs.forecast.prices, float)[: s.size]
    lo, hi = comfort(opt, inputs, r)
    return dict(V=value(r), obj=float(r.objective_value), breach=float(r.dhw_breach_cost), status=str(r.status),
                energy=float(np.sum((s + d) * p) * DT), kwh=float((s + d).sum() * DT), below=lo, above=hi,
                starts=int(r.compressor_starts), cpu=cpu, s=np.round(s, 5).tolist(), d=np.round(d, 5).tolist())


def footer(t0):
    pc, tc = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={pc / max(tc, 1e-9):.3f} ratio")
    print(f"RESULT load1={L.load1():.2f} load")
    print(f"RESULT swapins={L.swapins()} count")


def coord_record(name: str, price: str):
    """Round 11 D0-s3's `coord_record` without the `_warm_seeded` the baseline no longer has (a first solve has no
    plan in hand to warm from). The coordinator's own SolveRecord, built through `coordinator._solve_record` with the
    capture's injected 48 h feed, its prices replaced by
    `profiles.prices(price)` (hourly means of the 15-min curve, tiled)."""
    import asyncio
    from datetime import timedelta
    from golden import coordinator_scenarios, SCENARIO_ZONE
    from harness import FakeEntry, FakeHass
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    from heatpump_optimizer.plan_step import plan_step_start
    from profiles import prices as price_curve
    cfg = coordinator_scenarios()[name]
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    start = START.replace(tzinfo=SCENARIO_ZONE)
    dt_util.freeze(start)
    try:
        coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
        hourly = np.asarray(price_curve(price, START), dtype=float).reshape(24, 4).mean(axis=1)
        coord._prices = [{"total": float(hourly[h % 24]), "starts_at": (START + timedelta(hours=h)).isoformat(),
                          "level": "NORMAL"} for h in range(48)]
        coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(),
                                    "temperature": -5.0 + 3.0 * (h % 24) / 24.0, "wind_speed": 3.0,
                                    "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
        coord._solar_radiation_forecast = [max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)]
        now = dt_util.now()
        horizon = coord._forecast_arrays(now)
        try:
            asyncio.run(coord._resolve_away())
        except Exception:  # noqa: BLE001 - away is off in all but one capture
            pass
        record = coord._solve_record(plan_step_start(now), horizon)
        # coordinator.py's own SolveReads.optimizer: HeatPumpOptimizer(ThermalModel(record.params), record.config)
        return om.HeatPumpOptimizer(L.tm.ThermalModel(record.params), record.config), record.inputs
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved
