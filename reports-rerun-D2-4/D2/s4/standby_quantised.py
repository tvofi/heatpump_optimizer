"""D2.M5 (added identity): the tank and buffer standby learners under a quantised or noisy reading of a pure decay.

Metric: learned cooling rate / true cooling rate after 60 quiet days (no draw, no charge while observed; the tank
        is reset to 55 C whenever it reaches 45 C, that interval being flagged heated).
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/standby_quantised.py
Expected: exact (seeded). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, 4 cpu.
Hooks: dhw_learning.StandbyCooling.async_learn through DhwProfileLearner.async_learn_dynamics.
Perturbation: --count-flat folds an interval whose reading did not move (or rose by at most one sensor step) as a zero
        rate instead of refusing it (in-memory patch); the ratio must fall towards 1.
Buffer arm: --buffer runs the same decay through fabric_learning.fold_buffer_cooling (300 L tank, its own bounds).
Key: the published ThermalParameters.dhw_cooling_rate.
"""
import _pin
from _pin import result, close
import itertools, sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
import numpy as np

FLAT = "--count-flat" in sys.argv
BUF = "--buffer" in sys.argv

def cell(a):
    true_rate, res, noise, cad = a
    import _coord
    from heatpump_optimizer import dhw_learning as dl
    if FLAT:
        real = dl.StandbyCooling.async_learn
        async def patched(self, prev, now, dt_h):
            if dt_h >= dl.DHW_COOLING_MIN_SAMPLE_HOURS and prev <= now <= prev + max(res, 3 * noise) + 1e-9:
                self.apply((1 - dl.DHW_COOLING_ALPHA_UP) * self.rate); self.samples += 1; return
            await real(self, prev, now, dt_h)
        dl.StandbyCooling.async_learn = patched
    c = _coord.coord(dhw_enabled=True, dhw_tank_volume=300.0, dhw_temp_entity="sensor.tank")
    L = c._dhw_learner; heat = {"on": False}; L._heating_active = lambda: heat["on"]
    async def nosave(*a, **k): return None
    L.standby._save = nosave
    L.async_save_draws = nosave; L.async_save_profile = nosave
    rng = np.random.default_rng(7); room = c._thermal_params.tank_room_temp
    t = datetime(2026, 1, 5, tzinfo=timezone.utc); T = 55.0; start = L.standby.rate; tail = []
    import asyncio
    async def go():
        nonlocal T, t
        for i in range(int(60 * 24 * 60 / cad)):
            _coord.freeze(t)
            r = T + (rng.normal(0, noise) if noise else 0.0)
            if res: r = round(r / res) * res
            await L.async_learn_dynamics(float(r))
            heat["on"] = T < 45.0
            T = 55.0 if heat["on"] else room + (T - room) * np.exp(-true_rate / 25.0 * cad / 60)
            t += timedelta(minutes=cad)
            if i > 0.5 * 60 * 24 * 60 / cad: tail.append(c._thermal_params.dhw_cooling_rate)
    asyncio.run(go()); _coord.freeze(None)
    return a, start, float(np.mean(tail)), L.standby.samples

def buffer_cell(a):
    from heatpump_optimizer.fabric_learning import fold_buffer_cooling
    from heatpump_optimizer.const import buffer_cooling_rate_bounds, default_buffer_cooling_rate
    _, res, noise, cad = a; b = buffer_cooling_rate_bounds(300.0); true = default_buffer_cooling_rate(300.0); rate = true
    rng = np.random.default_rng(7); T, prev, n, tail = 50.0, None, 0, []
    for i in range(int(60 * 24 * 60 / cad)):
        r = T + (rng.normal(0, noise) if noise else 0.0); r = round(r / res) * res if res else r
        if prev is not None:
            f = fold_buffer_cooling(rate, prev, r, cad / 60, b, 20.0, longest_h=1.5)
            if f is not None: rate, n = float(np.clip(f[1], *b)), n + 1
        prev, T = r, 20.0 + (T - 20.0) * np.exp(-true / 25.0 * cad / 60)
        if T < 35.0: T, prev = 50.0, None
        if i > 0.5 * 60 * 24 * 60 / cad: tail.append(rate)
    return (round(true, 3), res, noise, cad), true, float(np.mean(tail)), n

if __name__ == "__main__":
    grid = [(tr, r, n, cad) for tr in ((0.2,) if BUF else (0.2, 0.4)) for r, n in ((0, 0), (0.1, 0), (0.5, 0), (1.0, 0), (0, 0.05)) for cad in (15, 30, 60)]
    with ProcessPoolExecutor(3) as ex: rows = list(ex.map(buffer_cell if BUF else cell, grid))
    by = {}
    for a, s, v, n in rows:
        print(f"  true={a[0]} step={a[1]} white={a[2]} cadence={a[3]}min default={s:.3f} learned={v:.3f} ratio={v/a[0]:.2f} samples={n}")
        by.setdefault((a[1], a[2]), []).append(v / a[0])
    for (r, n), v in by.items():
        k = sorted(v); result(f"ratio.step{r}.white{n}.mean_min_max_dropbest", f"{np.mean(v):.2f}/{k[0]:.2f}/{k[-1]:.2f}/{np.mean(k[:-1]):.2f}", "ratio")
    close()
