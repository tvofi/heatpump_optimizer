"""A heat counter, a pump that idles 6 h a day, and a mode entity that flaps (or is silent) only while it idles: does the house keep its metered spans?
COMMAND: PYTHONPATH=tests/hastub python3 idle_flap.py none|flap|silent"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from datetime import timedelta
arm = sys.argv[1]; r = M.Rig(heat_pump_heat_energy_entity="sensor.kwh", dhw_temp_entity="sensor.tank"); kwh = [1000.0]; put = r.put; off = [False]
def p(t):
    put(t); s = r.co.hass.states
    s.set("sensor.kwh", M.FakeState(f"{kwh[0]:.3f}", last_updated=t, unit="kWh", attributes={"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}))
    silent = off[0] and arm == "silent"; st = M.FakeState("unavailable" if silent else "Heat", last_updated=t, attributes={"options": ["Heat", "Cool"]})
    st.last_changed = t if silent else t - timedelta(minutes=5) if off[0] and arm == "flap" else M.START - timedelta(days=2); s.set("select.mode", st)
r.put = p
for i in range(240):
    r.cycle(); idle = (i // 2) % 4 == 3; was = off[0]; off[0] = idle
    r.interval(0.0 if idle else r.hold() * 4 / 3); kwh[0] += r.heat * .5
L = r.co._learned; print(f"IDLEFLAP {arm} house_folds={L.house_heat_loss_samples} scale={L.house_heat_loss_scale:.4f} basis_earned={L._meter.earned}")
