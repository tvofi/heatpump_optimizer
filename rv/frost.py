"""Frost weather: one 6-minute defrost every <every> half hours (0 = none), always ended before the cycle reads. What still learns?
COMMAND (tree root): PYTHONPATH=tests/hastub python3 frost.py <house> <every> [cycles]"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from datetime import timedelta
house, every = sys.argv[1], int(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 200
CFG = {"plain": {}, "counter": {"heat_pump_heat_energy_entity": "sensor.kwh"}, "heatmeter": {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"},
       "counter_nodefrost": {"heat_pump_heat_energy_entity": "sensor.kwh", "heat_pump_defrost_entity": None}}[house]
r = M.Rig(**CFG); kwh = [1000.0]; put = r.put
def p(t):
    put(t); s = r.co.hass.states
    if "counter" in house: s.set("sensor.kwh", M.FakeState(f"{kwh[0]:.3f}", last_updated=t, unit="kWh", attributes={"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}))
    s.get("select.mode").last_changed = M.START - timedelta(days=2)
r.put = p; M.watch(); why = {}
for i in range(n):
    M.ASKS.clear(); r.cycle()
    for _, k, w in M.ASKS:
        d = why.setdefault(k, [0, 0]); d[w is None] += 1
    r.interval(r.hold(), [("defrost", 8 + (i * 7) % 12, 14 + (i * 7) % 12)] if every and i % every == every - 1 else []); kwh[0] += r.heat * .5
L = r.co._learned
print(f"FROST {house:18s} defrost every {every * 30:3d} min: house folds {L.house_heat_loss_samples:3d} scale {L.house_heat_loss_scale:.4f} earned {L._meter.earned} cop folds {L.cop_samples} | asks let through", {k: f"{v[1]}/{sum(v)}" for k, v in why.items() if k in ("metered_space_heat", "store", "ceiling", "comfort", "space_heat")})
