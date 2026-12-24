"""First-value probe, on the product's own functions. usage: start.py <tree>
first() is the one law of design.md section 2; flow_target(fixed=True) is the cure of flow_target_for_indoor."""
import sys, dataclasses as dc, types
if "heatpump_optimizer" not in sys.modules:
    _pkg = types.ModuleType("heatpump_optimizer"); _pkg.__path__ = [sys.argv[1] + "/custom_components/heatpump_optimizer"]
    sys.modules["heatpump_optimizer"] = _pkg  # the package without its Home Assistant entry point
from heatpump_optimizer import thermal_model as tm, valve_store as vs, presets
P = tm.ThermalParameters
T_IN, T_OUT = 21.0, -15.0
HALF = 0.5 ** (0.3 / 1.3)  # a radiator's conductance at half its design heat, exponent 1.3, as a part of that at full
CAP = 4.0  # an emitter in series with its slab or loop is never put over this many times the output wanted


def circuit(load, kind, k=None):
    """One circuit's conductance and its output in series with its node, kW/K. k: the slab's or loop's transfer, None on air."""
    want = load / 34.0 * HALF if kind == "radiators" else load / 14.0
    if k is None:
        return want, want
    ua = min(want * k / (k - want) if k > want else float("inf"), CAP * want)
    return ua, ua * k / (ua + k)


def first(p, lower="floor"):
    """(radiators, floor) kW/K of two zones; (emitter, its output in series) of one."""
    k = p.slab_heat_transfer_floored
    if not p.two_zone_enabled:
        return circuit(p.heat_loss_coefficient * (T_IN - T_OUT), lower, k)
    load, r = (p.upper_floor_heat_loss + p.lower_floor_heat_loss) * (T_IN - T_OUT), p.radiator_power_fraction
    return circuit(r * load, "radiators")[0], circuit((1 - r) * load, "floor", k)[0]


def with_ua(p, a, b=0.0):
    n = p.max_electrical_power * p.cop_nominal_floored
    if not p.two_zone_enabled:
        return dc.replace(p, emitter_design_delta_t=n / a)
    return dc.replace(p, emitter_design_delta_t=n / (a + b), radiator_power_fraction=a / (a + b))


def flow_target(model, target, outdoor, fixed):
    """The written flow as it is, and cured: every throttling layout asks the plan's own curve."""
    p = model.params
    if not fixed:
        return model.flow_target_for_indoor(target, outdoor)
    return vs.valve_flow_set(p, target, outdoor, *(lambda z: (z[0], vs.valve_ua(p), z[1]))(model._zone_loss(0.0, 0.0)))


if __name__ == "__main__":
    print("two zones, half each, slab transfer 0.8: today rad/floor, first rad/floor, kW/K")
    for loss in (0.12, 0.18, 0.35):
        for pw, cop in ((2.0, 3.5), (5.0, 4.0)):
            p = P(two_zone_enabled=True, mixing_valve_mode="manual", upper_floor_heat_loss=loss * .55, lower_floor_heat_loss=loss * .45,
                  max_electrical_power=pw, cop_nominal=cop, radiator_power_fraction=.5)
            o, n = vs.two_zone_uas(p), first(p)
            print(f"loss {loss:.2f} nameplate {pw*cop:3.0f} kW  {o[0]:.3f}/{o[1]:.3f}  {n[0]:.3f}/{n[1]:.3f}")
    print("one zone, 20 kW nameplate, slab or loop transfer from presets.py, no gains; curve = flow at -15 C for 21 C")
    for area, loss in ((120, .12), (150, .18), (200, .35)):
        for kind, per in (("radiators", presets._EMITTER_RADIATOR_TRANSFER_PER_M2), ("floor", presets._EMITTER_SLAB_TRANSFER_PER_M2)):
            p = P(two_zone_enabled=False, mixing_valve_mode="manual", heat_loss_coefficient=loss, internal_gains=0.,
                  max_electrical_power=5., cop_nominal=4., slab_heat_transfer=max(.05, per * area))
            def curve(q): return vs.valve_flow_set(q, 21., -15., loss, vs.valve_ua(q))
            want = circuit(loss * 36, kind)[0]; ua, series = first(p, kind)
            print(f"{area} m2 loss {loss:.2f} {kind:9s} transfer {p.slab_heat_transfer:.2f}: emitter {ua:.3f}, in series {series:.3f} of {want:.3f} wanted = {series/want:.2f}; "
                  f"curve today {curve(p):.1f}, first {curve(with_ua(p, ua)):.1f}, loop left out {curve(with_ua(p, want)):.1f}")
    print("written against planned flow, target 21")
    for layout in ("valve_upper_direct_slab", "single_tank_valve"):
        b = P(two_zone_enabled=True, mixing_valve_mode="smart_write", max_electrical_power=5., cop_nominal=4., radiator_power_fraction=.5,
              upper_floor_heat_loss=.10, lower_floor_heat_loss=.08, topology_layout_override=layout)
        assert b.topology_layout == layout
        for name, p in (("today's value", b), ("first value", with_ua(b, *first(b)))):
            m = tm.ThermalModel(p)
            left = tm.ThermalModel(b if layout == "valve_upper_direct_slab" else p)  # the last branch, left on the pump's figure
            for o in (10., 0., -15.):
                q = vs.two_zone_flow_set(p, 21., o, m._zone_loss(0., 0.)); a, f = flow_target(left, 21., o, False), flow_target(m, 21., o, True)
                print(f"{layout:23s} {name:13s} {o:4.0f} C: written if left as it is {a:.2f}, cured {f:.2f}, planned {q:.2f} {'EQUAL' if f == q else 'DIFFER'}")
