"""A heat counter beside a mode entity that is silent or that flaps, and a tank warmed by something else, by what the house can read.
COMMAND: PYTHONPATH=tests/hastub python3 meter.py <case>   counter_<steady|silent2|silent3|silent10|flap2|flap3> | coil_<power|nopower> | sun_idle_null_<power|nopower>"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M, numpy as np
from datetime import timedelta
case = sys.argv[1]; rng = np.random.default_rng(0)
if case.startswith("counter"):
    arm = case[8:]; r = M.Rig(heat_pump_heat_energy_entity="sensor.kwh", dhw_temp_entity="sensor.tank"); kwh = [1000.0]; put = r.put
    n = int("".join(c for c in arm if c.isdigit()) or 0)
    def p(t):
        put(t); s = r.co.hass.states
        s.set("sensor.kwh", M.FakeState(f"{kwh[0]:.3f}", last_updated=t, unit="kWh", attributes={"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}))
        bad = n and r.i % n == n - 1; silent = bad and arm.startswith("silent")
        st = M.FakeState("unavailable" if silent else "Heat", last_updated=t, attributes={"options": ["Heat", "Cool"]})
        st.last_changed = t if silent else t - timedelta(minutes=5) if bad else M.START - timedelta(days=2); s.set("select.mode", st)
    r.put = p
    for i in range(200): r.cycle(); r.interval(r.hold()); kwh[0] += r.heat * .5
    L = r.co._learned; print(f"METER {case} house_folds={L.house_heat_loss_samples} scale={L.house_heat_loss_scale:.4f} basis_earned={L._meter.earned}")
else:
    warm = case.startswith("coil"); cfg = {"heat_pump_mode_entity": None, **({} if case.endswith("_power") else {"heat_pump_power_entity": None})}
    r = M.Rig(**cfg); idle = 0
    for i in range(240):
        h = (i // 2) % 24; r.cycle(); off = 17 <= h < 21; idle += off
        r.interval(0.0 if off else float(np.clip(r.hold() * rng.uniform(.4, 1.6), .9, 5.0)))
        if warm: r.tank += 1.62 if off else -0.2
    L = r.co._learned; print(f"METER {case} idle={idle} house_folds={L.house_heat_loss_samples} scale={L.house_heat_loss_scale:.4f}")
