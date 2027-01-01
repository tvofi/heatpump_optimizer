"""A house whose heat and electricity are counted in kWh (or read by a heat meter), one 6-minute defrost every <every> half hours that ends before the read.
METRIC: the COP the model plans with after 200 half hours, over the COP the house's own counters measured. 1.00 is right.
NULL: every=0. PERTURBATION (prototype): 'fold' takes the metered kind out of _INSTANT_KINDS; the ratio must go back to the base's.
COMMAND (tree root): PYTHONPATH=tests/hastub python3 cop_frost.py <counters|meter> <out C> <every> [fold]"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from heatpump_optimizer import learning_freeze as F
cfg, out, every = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
if "fold" in sys.argv: F._INSTANT_KINDS = F._INSTANT_KINDS - {F.Sample.METERED_SPACE_HEAT}
C = {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"} if cfg == "meter" else {"heat_pump_heat_energy_entity": "sensor.kwh", "heat_pump_energy_entity": "sensor.el"}
r = M.Rig(out=out, **C); k = [1000., 500.]; put = r.put
def p(t):
    put(t); s = r.co.hass.states
    for e, v in (("sensor.kwh", k[0]), ("sensor.el", k[1])): s.set(e, M.FakeState(f"{v:.3f}", last_updated=t, unit="kWh", attributes={"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}))
    s.get("select.mode").last_changed = M.START - M.timedelta(days=2)
r.put = p
for i in range(200):
    r.cycle(); r.interval(r.hold(), [("defrost", 8 + (i * 7) % 12, 14 + (i * 7) % 12)] if every and i % every == every - 1 else []); k[0] += r.heat * .5; k[1] += r.mean * .5
L = r.co._learned; real = (k[0] - 1000) / (k[1] - 500); got = r.co._thermal_model.compute_cop(out, humidity=90.)
print(f"COPFROST {cfg:8s} {out:+.0f} C defrost every {every * 30:3d} min: COP folds {L.cop_samples:3d} scale {L.cop_scale:.3f}; counted COP {real:.3f}, planned with {got:.3f}, ratio {got / real:.3f}")
