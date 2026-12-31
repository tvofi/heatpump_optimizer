"""D2.M5 covariate-moved: what a sensor's evidence does when its config key is pointed at another entity.

Metric: (a) per covariate, stored learners still carrying their old value after a reload with that sensor's entity
        changed, among learners whose observation reads it; (b) the emitter strength taught through a valve-outlet
        probe reading low (truth 1.0), before the swap, at the reload, and after N days on a correct probe.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/covariate_moved.py
Expected: exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
Hooks: thermal_learning.ThermalLearning.async_load, fabric_learning.without_swapped, emitter_learning.EmitterLearner.observe.
Perturbation: --row adds the outlet and house-supply keys, and "emitter_output" to the indoor, outdoor and buffer rows,
        of fabric_learning.SENSOR_LEARNERS in memory; the retained strength must return to 1.0.
Key: the published ThermalParameters.emitter_output after the load.
"""
import _pin
from _pin import result, close
import sys
import numpy as np
import _coord
from heatpump_optimizer import const as k, fabric_learning as fl, emitter_learning as el
if "--row" in sys.argv:
    for key in (k.CONF_INDOOR_TEMP_ENTITY, k.CONF_OUTDOOR_TEMP_ENTITY, k.CONF_BUFFER_TANK_TEMP_ENTITY, k.CONF_VALVE_OUTLET_TEMP_ENTITY, k.CONF_HOUSE_SUPPLY_TEMP_ENTITY):
        fl.SENSOR_LEARNERS[key] = (*fl.SENSOR_LEARNERS.get(key, ()), "emitter_output")
CFG = {k.CONF_INDOOR_TEMP_ENTITY: "sensor.in", k.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", k.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf",
       k.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.outlet", k.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup",
       k.CONF_DHW_TEMP_ENTITY: "sensor.tank", k.CONF_POWER_ENTITY: "sensor.p", k.CONF_THERMAL_POWER_ENTITY: "sensor.q",
       "mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "dhw_enabled": True}

def teach(lr, p, days, err, start=0.0, cad=0.5):
    """A house at truth scale 1.0: the store loses exactly what the emitters draw at the true outlet; the probe reads err off."""
    specs = el.zone_specs(p); n = len(specs); h, tank = start, 50.0; slab = [23.0] * n
    for i in range(int(days * 24 / cad)):
        out = 38.0 + 4 * np.sin(2 * np.pi * h / 24)
        q = kw = 0.0
        for j, sp in enumerate(specs):
            u = el._zone_unit_draw(sp, out, 21.0, slab[j] if sp.has_slab else None, 1.0); kw += u[0]
            if sp.has_slab: slab[j] += (u[1] - sp.slab_transfer_kw_per_k * (slab[j] - 21.0)) * cad / sp.slab_mass_kwh_per_k
        pump = 6.0 if tank < 46 else (0.0 if tank > 52 else (6.0 if i % 8 < 4 else 0.0))
        s = el.make_sample(p, h, tank_c=tank, outlet_c=out + err, rooms_c=(21.0,) * n, outdoor_c=0.0, pump_heat_kw=pump,
                           pump_on=pump > 0, has_heat_meter=True, has_outlet=True, room_frozen=True)
        lr.observe(p, s)
        tank += (pump - kw - s.tank_loss_kw) * cad / s.tank_capacity_kwh_per_k; h += cad
    return h

def reload(payload, cfg):
    c = _coord.coord(**cfg); L = c._learned
    async def load(): return payload
    async def none(*a, **kw): return None
    L.store.async_load = load; L.async_save = none
    _coord.run(L.async_load())
    return c

c0 = _coord.coord(**CFG); L0 = c0._learned; p = c0._thermal_params
ctl = el.EmitterLearner(); teach(ctl, p, 60, 0.0)
result("control.honest_probe.scale", round(float(ctl.scales[0]), 3), f"windows={ctl.count}")
end = teach(L0.emitter_learner, p, 60, -5.0)
result("outlet_reads_5K_low.scale", round(float(L0.emitter_learner.scales[0]), 3), f"windows={L0.emitter_learner.count}")
L0.house_heat_loss_scale, L0.house_heat_loss_samples = 1.4, 300; L0.cop_scale, L0.cop_samples = 1.2, 300
L0.capacity_envelope[0] = [6.0, 9]; L0.cop_baseline.update({"space:0": [3.3, 50]}); L0.internal_gains_profile = [0.5] * 24
L0.curve_learner.bias = -1.0; L0.flow_bias.bias_k, L0.flow_bias.samples = 2.0, 50
pay = L0.payload()
def view(c):
    L = c._learned; return {"house_scale": L.house_heat_loss_scale != 1.0, "cop_scale": L.cop_scale != 1.0, "capacity": bool(L.capacity_envelope),
        "gains": L.internal_gains_profile not in (None, []) and any(abs(x - .5) < 1e-9 for x in L.internal_gains_profile), "flow_bias": L.flow_bias.samples > 0,
        "emitter": bool(c._thermal_params.emitter_output) and abs(c._thermal_params.emitter_output[0][1] - 1) > .02}
same = view(reload(pay, CFG)); print("  unchanged", same); result("control.unchanged.retained", sum(same.values()))
READS = {"indoor": (k.CONF_INDOOR_TEMP_ENTITY, ("house_scale", "gains", "emitter")), "outdoor": (k.CONF_OUTDOOR_TEMP_ENTITY, ("house_scale", "gains", "cop_scale", "capacity", "flow_bias", "emitter")),
         "flow(pump supply)": (k.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, ("cop_scale", "capacity", "flow_bias")), "flow(valve outlet)": (k.CONF_VALVE_OUTLET_TEMP_ENTITY, ("emitter",)),
         "buffer tank": (k.CONF_BUFFER_TANK_TEMP_ENTITY, ("emitter",))}
for name, (key, reads) in READS.items():
    c = reload(pay, {**CFG, key: "sensor.other"}); v = view(c); kept = [r for r in reads if v[r] and same[r]]
    result(f"moved.{name}.retained", len(kept), f"{kept} of {reads}")
c = reload(pay, {**CFG, k.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.other"}); lr = c._learned.emitter_learner; pp = c._thermal_params
result("moved.outlet.published_scale_at_reload", round(float(pp.emitter_output[0][1]) if pp.emitter_output else 1.0, 3))
h = end
for d in (30, 60, 180):
    h = teach(lr, pp, d if d == 30 else d - {60: 30, 180: 60}[d], 0.0, start=h); result(f"moved.outlet.scale_after_{d}_days_on_true_probe", round(float(lr.scales[0]), 3), f"reason={lr.reason}")
# hot-water tank: its own store check
from heatpump_optimizer import dhw_learning as dl
D = _coord.coord(**CFG)._dhw_learner
result("moved.dhw_tank.other_tank_detected", dl._other_tank({"tank_entity": "sensor.old"}, "sensor.tank"), "(profile, draws and cooling rate are not loaded)")
close()
