"""One sub-step of nzone_substeps' own length: is any store pushed the wrong way by a warmer one? Central differences of simulate_step."""
import sys, dataclasses, json, numpy as np
from heatpump_optimizer import zone_physics as Z, zone_groups as G
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
F = ("upper_floor_temperature", "lower_floor_temperature", "slab_temperature", "buffer_tank_temperature")
def matrix(p, h, tank=60.):
    m = ThermalModel(p); two = p.two_zone_enabled; names = F if two else ("room_temperature", "slab_temperature", "buffer_tank_temperature")
    def st(x): 
        k = dict(zip(names, x)); 
        if two: k["room_temperature"] = k["upper_floor_temperature"]
        return ThermalState(outdoor_temperature=0., **k)
    x0 = np.array([21.]*(len(names)-2)+[25., tank]); J = np.zeros((len(names),)*2)
    f = lambda x: np.array([getattr(m.simulate_step(st(x), 0., 0., dt_hours=h), n) for n in names])
    for j in range(len(names)): e = np.zeros(len(names)); e[j] = 1e-3; J[:, j] = (f(x0+e)-f(x0-e))/2e-3
    return names, J
def build(cfg, over):
    p = ThermalParameters.from_config(cfg)
    for k, v in {"internal_gains": 0., **over}.items(): setattr(p, k, v)
    return p
V = {"upper_floor_thermal_mass": .25, "upper_floor_heat_loss": .3, "two_zone_mode": "on", "mixing_valve_mode": "manual", "buffer_tank_volume": 750.}
if __name__ == "__main__":
    z = G.zone_arrays(ThermalParameters.from_config(V).zones); print("ZoneArrays", {f: (np.asarray(getattr(z, f)).tolist() if isinstance(getattr(z, f), (np.ndarray, tuple, float)) else getattr(z, f)) for f in (z.__dataclass_fields__ if hasattr(z, "__dataclass_fields__") else z._fields)})
    for nm, cfg, o in (("dT 0.5", V, {"emitter_design_delta_t": .5}), ("COP 0.5 dT 0.5", V, {"emitter_design_delta_t": .5, "cop_nominal": .5}), ("dT 0.5 mass 1", {**V, "upper_floor_thermal_mass": 1.}, {"emitter_design_delta_t": .5}),
            ("50 L tank", {**V, "upper_floor_thermal_mass": 4., "buffer_tank_volume": 50.}, {}), ("35 L tank one zone", {"mixing_valve_mode": "manual", "buffer_tank_volume": 35.}, {})):
        p = build(cfg, o); n = Z.nzone_substeps(p, G.zone_arrays(p.zones), .25, False)
        names, J = matrix(p, .25/n); i = np.unravel_index(J.argmin(), J.shape)
        print(f"{nm:20} n={n:3} min entry {J.min():+.4f} ({names[i[1]][:12]} -> {names[i[0]][:12]}) radius {abs(np.linalg.eigvals(J)).max():.4f}  min at n+1 {matrix(p,.25/(n+1))[1].min():+.4f} n+2 {matrix(p,.25/(n+2))[1].min():+.4f}")
