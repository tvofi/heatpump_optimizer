"""D6 c_en_00 harness: en.json quick_setup wood_furnace says "The optimizer only plans around the
fire's heat once a throttling mixing valve is set up too". Does a plant with NO mixing valve get the
fire's heat into its plan?
Usage (from a tree root): PYTHONPATH=tests/hastub python3 h_woodvalve.py [ROOT]
Drives, with no valve configured (mixing_valve_mode 'none'):
 1. external_heat.ExternalHeatDetector (enabled, as coordinator.py:5115 enables it: wood furnace on +
    detection on; no valve term) with a lit fire and the mix probes -> forecast_free_heat (the array
    coordinator._external_heat_forecast hands the solve; no valve predicate there either);
 2. thermal_model.ThermalModel.simulate_step on the same no-valve parameters with that forecast's first
    step as external_heat_kw, against 0.
Key: the slab+room temperature change (the house's heat store) the production step delivers from the fire's heat.
Null control: with the fire's heat at 0 the delta is exactly 0.
RESULT false_rows = en.json units stating the valve gate, counted when the no-valve delta > 0."""
import sys, os, datetime as dt
root = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(root, 'tests/hastub')); sys.path.insert(0, root)
from custom_components.heatpump_optimizer import external_heat as e
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState
t0 = dt.datetime(2026, 12, 19, tzinfo=dt.timezone.utc)
d = e.ExternalHeatDetector(e.ExternalHeatConfig(enabled=True))
st = d.update(e.ExternalHeatObservation(now=t0, override=True, outlet_temp=50.0, hp_tank_temp=35.0,
    wood_top=70.0, wood_bottom=60.0, space_demand_kw=4.0))
fc = d.forecast_free_heat(8, 0.25)
p = ThermalParameters.from_config({"mixing_valve_mode": "none", "wood_furnace_enabled": True,
    "external_heat_detection_enabled": True, "wood_tank_top_entity": "sensor.top"})
m = ThermalModel(p)
def room(ext):
    s = m.simulate_step(ThermalState(), 0.0, 0.0, dt_hours=0.25, external_heat_kw=ext)
    return s.room_temperature, s.slab_temperature
(br, bs), (fr, fs) = room(0.0), room(fc[0])
base, fire = br + bs, fr + fs
delta = (fr - br) + (fs - bs)
en = open(os.path.join(root, 'custom_components/heatpump_optimizer/translations/en.json')).read()
n = en.count("only plans around the fire's heat once a throttling mixing valve is set up too")
print('valve mode', p.mixing_valve_mode, 'detector active', st.active, 'free_heat_kw', round(st.free_heat_kw, 3))
print('forecast_free_heat[:4]', [round(x, 3) for x in fc[:4]])
print('after 15 min: slab delta', round(fs - bs, 4), 'room delta', round(fr - br, 4), 'sum_K', round(delta, 4))
z = room(0.0); print('null control ext=0 vs ext=0 delta', round(sum(z) - base, 6))
print('claim_units', n)
print('RESULT false_rows=%d' % (n if delta > 1e-9 else 0))
