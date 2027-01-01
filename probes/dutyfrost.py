"""The design's defrost house (spike/cop_frost.py) with a pump that names its duty: "heating", and "defrost" for the six minutes.

A 6-minute defrost every EVERY half hours, over before the read; 200 half hours. The heat and electricity counters hold what it cost.
METRIC: folds of the house loss and of the COP scale; the COP the model plans with at the end over the COP the counters measured (1 is right).
ARMS: none = no duty sensor (the design's own row); steady = a duty sensor that always says heating (null control); duty = it names the defrost.
cwd: a tree. usage: dutyfrost.py <counters|meter> <outdoor C> <every> <none|steady|duty> [minutes an interval: 30]
"""
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shim import M  # noqa: E402

house, out, every, arm = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
step = int(sys.argv[5]) // 30 if len(sys.argv) > 5 else 1
CFG = {
    "counters": {"heat_pump_heat_energy_entity": "sensor.kwh", "heat_pump_energy_entity": "sensor.el"},
    "meter": {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"},
}[house]
if arm not in ("none",):
    CFG = {**CFG, "heat_pump_duty_entity": "sensor.duty"}
r = M.Rig(out=out, optimization_interval=30.0 * step, **CFG)
k = [1000.0, 500.0]
put = r.put
duty = ["heating", M.START - timedelta(days=2)]


def p(t):
    put(t)
    s = r.co.hass.states
    for e, v in (("sensor.kwh", k[0]), ("sensor.el", k[1])):
        s.set(e, M.FakeState(f"{v:.3f}", last_updated=t, unit="kWh", attributes={"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}))
    s.get("select.mode").last_changed = M.START - timedelta(days=2)
    d = M.FakeState(duty[0], last_updated=t)
    d.last_changed = duty[1]
    s.set("sensor.duty", d)


r.put = p
M.watch()
asks = {}
for i in range(200):
    if i % step in (0,):
        M.ASKS.clear()
        r.cycle()
        for _, kind, why in M.ASKS:
            n = asks.setdefault(kind, {})
            n[str(why)] = n.get(str(why), 0) + 1
    hit = bool(every and i % every in (every - 1,))
    a = 8 + (i * 7) % 12
    kw = r.hold()
    if hit and arm in ("duty",):
        duty[1] = r.t + timedelta(minutes=a + 6)  # it said "defrost" from a to a + 6, and says "heating" again since
    r.interval(kw, [("defrost", a, a + 6)] if hit else [])
    k[0] += r.heat * 0.5
    k[1] += r.mean * 0.5
L = r.co._learned
real = (k[0] - 1000) / (k[1] - 500)
got = r.co._thermal_model.compute_cop(out, humidity=90.0)
print(f"DUTYFROST {house:8s} {out:+.0f} C {30 * step:3d} min, defrost every {every * 30:3d} min, duty sensor {arm:6s}: house folds {L.house_heat_loss_samples:3d}, "
      f"COP folds {L.cop_samples:3d} of {200 // step}, counted {real:.3f}, planned {got:.3f}, ratio {got / real:.3f};",
      {n: asks[n] for n in ("space_heat", "metered_space_heat") if n in asks})
