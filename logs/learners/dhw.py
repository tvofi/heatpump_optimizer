"""Drives the production DhwProfileLearner.async_learn_dynamics. Arms: current (0.25 h + _is_falling) / plain 0.5 h / plain 0.25 h."""
import asyncio, datetime as dt
from unittest.mock import MagicMock
from custom_components.heatpump_optimizer import dhw_learning as D
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
FALL, H = D._is_falling, D.DHW_CHARGE_SETTLE_HOURS
ARMS = {"current": (H, FALL), "plain30": (0.5, lambda *a: False), "plain15": (H, lambda *a: False)}
TIN = 10.0
async def noop(*a, **k): return None
def run(arm, cad, fall_at, back_at, depth, draw_at, litres, phase):
    D.DHW_CHARGE_SETTLE_HOURS, D._is_falling = ARMS[arm]
    p = ThermalParameters(); p.dhw_enabled = True; p.dhw_tank_volume = 200.0
    heating = [False]
    L = D.DhwProfileLearner(MagicMock(), "x", lambda: p, publish=lambda **k: None, frozen=lambda *a, **k: None,
                            heating_active=lambda: heating[0], external_heat_active=lambda: False)
    L.standby.async_learn = noop; L.async_save_draws = noop; L.async_save_profile = noop
    cap = p.dhw_store.capacity_kwh_per_c; rate = L.standby.at(50.0)
    usage = [0.0]; stats = [0.0]
    async def usage_spy(prev, drop, dt_h, hour, heated, weekend=False):
        if drop < 0.15 or heated: return
        i = drop / dt_h - L.standby.at(prev)
        if i > 0.05: usage[0] += i * dt_h
    L.async_learn_usage = usage_spy
    fold, take = L.draw_stats.fold, L.draw_stats.take_back
    def f2(when, label, e, *, charge=False): stats[0] += e / cap; return fold(when, label, e, charge=charge)
    def t2(e): got = take(e); stats[0] -= got / cap; return got
    L.draw_stats.fold, L.draw_stats.take_back = f2, t2
    t0 = dt.datetime(2026, 1, 15, 6, tzinfo=dt.timezone.utc)
    draw_k = litres / 200.0 * (50.0 - TIN)
    def temp(m):
        if m <= 0: return 50.0
        x = 0.0
        if depth: x = -depth * min(1.0, m / fall_at) if m <= fall_at else -depth * max(0.0, 1 - (m - fall_at) / (back_at - fall_at))
        if litres: x -= draw_k * min(1.0, max(0.0, (m - draw_at) / 5.0))
        return 50.0 + x - rate * m / 60
    async def go():
        for m in range(-60 - phase, 301, cad):
            D.dt_util.now = lambda: t0 + dt.timedelta(minutes=m)
            heating[0] = m <= 0
            await L.async_learn_dynamics(temp(m))
    asyncio.run(go())
    return usage[0], stats[0], draw_k
def mean(xs): return sum(xs) / len(xs)
def cell(*a):
    cad = a[0]
    r = {arm: [run(arm, *a, ph) for ph in range(0, cad, 5 if cad > 5 else 1)] for arm in ARMS}
    return {k: (mean([x[0] for x in v]), mean([x[1] for x in v]), v[0][2]) for k, v in r.items()}
print("A real draw (5 min long), K booked as share of true draw: usage/drawstats; mean over sample phases")
print("litres\tat_min\tdip\tcadence\t" + "\t".join(ARMS))
for litres in (20, 60):
    for at in (10, 25):
        for depth, fa, ba in ((0, 1, 2), (3, 10, 25)):
            for cad in (5, 10, 15, 30):
                r = cell(cad, fa, ba, depth, at, litres)
                print(litres, at, "3K/25min" if depth else "none", cad, *(f"{r[a][0]/r[a][2]:.2f}/{r[a][1]/r[a][2]:.2f}" for a in ARMS), sep="\t")
print("B 90 min mixing dip, no draw: K booked (truth 0): usage/drawstats")
print("fall_min\trecover_min\tdepth\tcadence\t" + "\t".join(ARMS))
for fa, ba in ((20, 90), (45, 90), (75, 90)):
    for depth in (1, 3):
        for cad in (5, 10, 15, 30):
            r = cell(cad, fa, ba, depth, 0, 0)
            print(fa, ba, depth, cad, *(f"{r[a][0]:.2f}/{r[a][1]:.2f}" for a in ARMS), sep="\t")
