"""Start law probe, on the product's own step. usage: start.py <tree>"""
import sys, dataclasses as dc
import types
_pkg = types.ModuleType("heatpump_optimizer"); _pkg.__path__ = [sys.argv[1] + "/custom_components/heatpump_optimizer"]
sys.modules["heatpump_optimizer"] = _pkg  # the package without its Home Assistant entry point
from heatpump_optimizer import thermal_model as tm, valve_store as vs
P = tm.ThermalParameters
T_IN, T_OUT = 21.0, -15.0
HALF = 0.5 ** (0.3 / 1.3)  # a radiator's conductance at half its design heat, exponent 1.3, as a part of that at full
def circuit(load, flow, k_slab=None):
    dt = max(flow - T_IN - (load / k_slab if k_slab else 0.0), 5.0)
    return load / dt * (1.0 if k_slab else HALF)
def start(p, flow_rad=55.0, flow_floor=35.0):
    loss = p.upper_floor_heat_loss + p.lower_floor_heat_loss
    load = loss * (T_IN - T_OUT); r = p.radiator_power_fraction
    old = vs.two_zone_uas(p)
    return (min(old[0], circuit(r*load, flow_rad)), min(old[1], circuit((1-r)*load, flow_floor, p.slab_heat_transfer)))
if __name__ == "__main__":
    base = P(two_zone_enabled=True, mixing_valve_mode="manual")
    print("defaults", base.max_electrical_power, base.cop_nominal, base.radiator_power_fraction, base.upper_floor_heat_loss, base.lower_floor_heat_loss, base.slab_heat_transfer, base.buffer_tank_volume)
    print("old uas", vs.two_zone_uas(base), "new", start(base))
    for loss in (0.12, 0.18, 0.35):
        for pw, cop in ((2.0, 3.5), (3.0, 4.0), (5.0, 4.0)):
            p = P(two_zone_enabled=True, mixing_valve_mode="manual", upper_floor_heat_loss=loss*.55, lower_floor_heat_loss=loss*.45, max_electrical_power=pw, cop_nominal=cop, radiator_power_fraction=.5)
            o, n = vs.two_zone_uas(p), start(p)
            print(f"loss {loss:.2f} nameplate {pw*cop:4.0f} kW  old rad/floor {o[0]:.3f}/{o[1]:.3f}  new {n[0]:.3f}/{n[1]:.3f}")
    # Product step, pump off, tank lukewarm: the room one hour on, old law, start law and a truth of 0.08 / 0.15 kW/K
    def with_ua(p, rad, floor):
        n = p.max_electrical_power * p.cop_nominal_floored
        return dc.replace(p, emitter_design_delta_t=n / (rad + floor), radiator_power_fraction=rad / (rad + floor))
    def hour(p, tank, steps, kw):
        m = tm.ThermalModel(p)
        s = tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, upper_floor_temperature=21.0,
                            lower_floor_temperature=21.0, buffer_tank_temperature=tank)
        for _ in range(steps): s = m.simulate_step(s, electrical_power=kw, outdoor_temp=0.0, dt_hours=0.25)
        return s
    for tank in (28.0, 32.0, 38.0):
        for vol in (100, 500):
            b = P(two_zone_enabled=True, mixing_valve_mode="manual", max_electrical_power=5.0, cop_nominal=4.0, radiator_power_fraction=.5,
                  upper_floor_heat_loss=.10, lower_floor_heat_loss=.08, upper_floor_thermal_mass=3.0, buffer_tank_volume=vol, mixing_valve_target=24.0)
            t, o, n = hour(with_ua(b, .08, .15), tank, 4, 0.), hour(b, tank, 4, 0.), hour(with_ua(b, *start(b)), tank, 4, 0.)
            print(f"tank {tank} vol {vol}: upper error K old {o.upper_floor_temperature-t.upper_floor_temperature:+.2f} start {n.upper_floor_temperature-t.upper_floor_temperature:+.2f}; tank error old {o.buffer_tank_temperature-t.buffer_tank_temperature:+.1f} start {n.buffer_tank_temperature-t.buffer_tank_temperature:+.1f}")
    for out in (10., 0., -15.):
        def flow(p): return vs.valve_flow_set(p, 21.0, out, .10, vs.valve_ua(p), .08)
        print("curve at", out, "old", round(flow(b),1), "start", round(flow(with_ua(b, *start(b))),1), "truth", round(flow(with_ua(b,.08,.15)),1))
