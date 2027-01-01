"""Three small cures, on the delivered functions: #5098 (writes named on an on/off compressor), #5375 (a silent lower sensor and the
heat-curve learner), #5349 (hot-water promises filed before leaving, scored in the empty house). Run on base and prototype."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M, asyncio
from datetime import timedelta
from heatpump_optimizer.thermal_model import probe_install
base = {"compressor_freq_entity": "number.hz", "freq_control_mode": "control"}
print("SMALL writes named: on/off", sorted(probe_install({**base, "compressor_modulation": "on_off"}).writes), "| null, modulating", sorted(probe_install(base).writes))
two = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07}
for label, ent in (("lower silent", "sensor.gone"), ("null, lower read", "sensor.lower")):
    M.ASKS.clear(); r = M.Rig(**two, lower_floor_temp_entity=ent, heating_curve_mode="ecl110", ecl110_displace_entity="number.d")
    for _ in range(3): r.cycle(); r.interval(r.hold())
    print("SMALL comfort keys,", label, "->", r.co._learning_frozen(*[k for k in ("indoor_temp_entity", "lower_floor_temp_entity")], sample=M.C.learning_freeze.Sample.COMFORT))
r = M.Rig()
for _ in range(3): r.cycle(); r.interval(r.hold())
for h in (1, 2, 3): r.co._dhw_accuracy.note_lead_prediction(r.t + timedelta(hours=h), 1.0, 50.0)
r.co._away_state = r.co._away_state
r.flags["away"] = "not_home"; r.cycle()
print("SMALL promises from before leaving still waiting:", len(r.co._dhw_accuracy.lead_pending), "away:", bool(r.co._away_state.active))
n = M.Rig(no_hot_water=1)
n_slab = M.Rig(heat_pump_power_entity=None)
for _ in range(40): n_slab.cycle(); n_slab.interval(n_slab.hold())
w = M.Rig()
for _ in range(40): w.cycle(); w.interval(w.hold())
print("SMALL slab estimate less true slab, K: no power meter %.2f, with one %.2f" % tuple(x.co._ctx._current_state.slab_temperature - x.state.slab_temperature for x in (n_slab, w)))
