"""D2.M5 cross-covariate and power-entity-own-estimate: house heat-loss and COP learners driven together on one coordinator.

Metric: learned house_heat_loss_scale and cop_scale (truth 1.0 each) after DAYS days of 30 min cycles; cop baseline and
        capacity evidence counts. A learner is confounded when |scale-1| > 0.10.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/learners_together.py
Expected: seeded, +-0.02. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
Hooks: ThermalLearning._async_learn_house / _close_interval / _learn_cop on the production coordinator.
Perturbation: --scale S multiplies every injected sensor error (0 = perfect sensors); |scale-1| must fall to ~0 at S=0.
The off-loop replay runs inline here (coordinator._await_off_loop patched); the replay function is production's.
"""
import _pin
from _pin import result, close
import asyncio, copy, sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
import numpy as np
S = float(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1.0
DAYS = 45

def arm(a):
    name, noise, where, pid, gain = a
    import _coord
    from harness import learners_of
    from heatpump_optimizer import coordinator as cm, thermal_model as tm
    async def inline(hass, fn, *args): return fn(*args)
    cm._await_off_loop = inline
    cfg = {"indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out", "capacity_curve_enabled": True, "dhw_enabled": False}
    if pid: cfg["heat_pump_power_entity"] = pid
    c = _coord.coord(**cfg); L = learners_of(c); p = c._thermal_params; plant = tm.ThermalModel(copy.deepcopy(p))
    rng = np.random.default_rng(11); st = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0)
    t = datetime(2026, 1, 5, tzinfo=timezone.utc); refus = {}; tail = []
    def err(kind, i):
        d = i / 48
        if noise == "none" or (where != "all" and where != kind): return 0.0
        if noise == "white": return S * rng.normal(0, {"indoor": .05, "outdoor": .5, "power": .03}[kind])
        if noise == "drifting": return S * {"indoor": .3 * np.sin(2 * np.pi * d / 10), "outdoor": 2.0 * d / DAYS, "power": -.15 * d / DAYS}[kind]
        return 0.0
    async def go():
        nonlocal st, t
        integ = 0.0
        for i in range(DAYS * 48):
            out = 7.5 + 2.0 * np.sin(2 * np.pi * i / 48) if i % 480 < 240 else -4.0 + 3.0 * np.sin(2 * np.pi * i / 48)
            integ = float(np.clip(integ + .02 * (21 - st.room_temperature), -1, 2))
            need = (p.heat_loss_coefficient if False else plant.params.heat_loss_coefficient) * (21 - out) - plant.params.internal_gains
            ask = float(np.clip(need / plant.compute_cop(out) + 1.0 * (21 - st.room_temperature) + integ, 0, plant.params.max_electrical_power))
            if ask < plant.params.min_electrical_power * .5: ask = 0.0
            c._pipeline.hub.run_action({"power": ask, "dhw_power": 0.0})
            st = plant.simulate_step(st, ask, out, dt_hours=0.5); t += timedelta(minutes=30); _coord.freeze(t)
            r, o = st.room_temperature + err("indoor", i), out + err("outdoor", i)
            if noise.startswith("quant") and S: r, o = round(r, 1), round(o, 1)
            c._current_state = tm.ThermalState(room_temperature=float(r), slab_temperature=st.slab_temperature, outdoor_temperature=float(o))
            c._measured_power = None if not pid else ask * (1 + (gain - 1) * S) * (1 + err("power", i))
            c._weather_forecast = [{"wind_speed": 0.0, "precipitation": 0.0}]
            await L._async_learn_house(L._close_interval())
            L._learn_cop(c._accuracy.draw); refus[L.measured_cop.refusal] = refus.get(L.measured_cop.refusal, 0) + 1
            if i > DAYS * 40: tail.append((L.house_heat_loss_scale, L.cop_scale))
    asyncio.run(go()); _coord.freeze(None)
    m = np.mean(tail, axis=0)
    return name, float(m[0]), float(m[1]), L.house_heat_loss_samples, L.cop_samples, sum(int(v[1]) for v in L.cop_baseline.values()), len(L.capacity_envelope), tm.heat_loss_basis(c._config), refus

M = "sensor.pump_meter"
ARMS = [("control.perfect", "none", "all", M, 1.0), ("no_power_entity", "none", "all", None, 1.0)] + \
       [(f"{n}.{w}", n, w, M, 1.0) for n in ("white", "drifting") for w in ("indoor", "outdoor", "power", "all")] + \
       [("quantised_0.1C.all", "quantised", "all", M, 1.0), ("metered_reads_0.75", "none", "all", M, .75),
        ("pump_estimate_reads_0.75", "none", "all", "sensor.estimated_power", .75), ("pump_estimate_reads_1.25", "none", "all", "sensor.estimated_power", 1.25)]
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(arm, ARMS):
            result(f"{r[0]}.house_scale/cop_scale", f"{r[1]:.3f}/{r[2]:.3f}", f"samples={r[3]}/{r[4]} measured_cop_baseline={r[5]} capacity_buckets={r[6]} basis={r[7]}")
            print("    cop refusals", r[8])
    close()
