# Metric: for each Quick setup field, whether its documented effect
#   (strings.json config.step.quick_setup.data_description.<field>) is present in a
#   coordinator built from the entry the real flow creates (Quick setup -> skip
#   pre-fill -> Finish setup now -> review -> create), and absent/different with
#   the answer changed. One RESULT per field: 1 = oracle holds.
#   Count key: coordinator.thermal_params / coordinator config / the published
#   external_heat.wood_energy_kwh after one input cycle.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_quick_setup.py [--break-derive]
# Expected (baseline): oracles_held=13 of 13; restart_identical=1.
#   --break-derive (quick_setup.derive swapped for one that drops the answers:
#   returns {}) prints oracles_held well below 13.
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_quick_setup,
#   quick_setup:derive, thermal_model:ThermalParameters, coordinator:
#   HeatPumpOptimizerCoordinator._update_current_state (external heat detector).
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_common import (  # noqa: E402
    FakeHass, FakeState, const, coordinator, env_results, first_two, new_flow,
    presented, run, step,
)
from heatpump_optimizer import quick_setup, wood_fuel  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

BREAK = "--break-derive" in sys.argv
SENSORS = {
    "sensor.wood_top": "80.0", "sensor.wood_bottom": "60.0",
    "sensor.buffer": "40.0", "sensor.indoor": "21.0", "sensor.outdoor": "-2.0",
}


async def entry(answers, sensors=None):
    hass = FakeHass()
    for eid, val in SENSORS.items():
        hass.states.set(eid, FakeState(val, unit="°C"))
    flow = new_flow(hass)
    await first_two(flow)
    if sensors:
        flow._data.update(sensors)
    form = await step(flow, "quick_setup", None)
    await step(flow, "quick_setup", {**presented(form), **answers})
    await step(flow, "device_prefill", {})          # leave the device empty: skip
    await step(flow, "finish_now", None)
    created = await step(flow, "setup_overview", {})
    assert created.get("type") == "create_entry", created
    return hass, created


async def probe(answers, sensors=None, cycle=False):
    hass, created = await entry(answers, sensors)
    coord = coordinator(created, hass)
    eff = {**created["data"], **(created.get("options") or {})}
    energy = None
    if cycle:
        await coord._update_current_state()
        coord._update_external_heat_detection()
        energy = coord._external_heat.state.wood_energy_kwh
    return coord.thermal_params, eff, energy


def main():
    real = quick_setup.derive
    ctx = mock.patch.object(quick_setup, "derive", lambda a: {}) if BREAK else mock.patch.object(quick_setup, "derive", real)
    held = {}
    with ctx:
        base, base_eff, _ = run(probe({}))
        p, _, _ = run(probe({"two_zone": True}))
        held["two_zone"] = p.two_zone_enabled and not base.two_zone_enabled
        p, _, _ = run(probe({"buffer_tank": True}))
        held["buffer_tank"] = (p.buffer_tank_volume == 500.0 and base.buffer_tank_volume == 35.0
                               and not p.buffer_is_store)
        p, _, _ = run(probe({"dhw_tank": False}))
        held["dhw_tank"] = base.dhw_enabled and not p.dhw_enabled
        _p, eff, _ = run(probe({"wood_furnace": True}))
        held["wood_furnace"] = wood_fuel.wood_furnace_on(eff) and not wood_fuel.wood_furnace_on(base_eff)
        wood = {"wood_furnace": True, "wood_buffer_tank": True}
        p, eff, _ = run(probe(wood))
        held["wood_buffer_tank"] = (const.CONF_WOOD_TANK_VOLUME in eff and not p.two_tank_modelled
                                    and const.CONF_WOOD_TANK_VOLUME not in base_eff)
        bufsens = {const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
                   const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
                   const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
        both = {**wood, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
                const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bottom"}
        p_both, eff_b, e_both = run(probe(both, bufsens, cycle=True))
        top_only = {**wood, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"}
        _p, _e, e_top = run(probe(top_only, bufsens, cycle=True))
        bot_only = {**wood, const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bottom"}
        _p, _e, e_bot = run(probe(bot_only, bufsens, cycle=True))
        vol_l = float(eff_b.get(const.CONF_WOOD_TANK_VOLUME, 0) or 0)
        c = const.WATER_SPECIFIC_HEAT  # kWh per litre-kelvin, the model constant
        exp_both = (70.0 - 42.0) * vol_l * c
        exp_top = (75.0 - 42.0) * vol_l * c
        print(f"# wood energy: both={e_both} (doc {exp_both:.2f}) top_only={e_top} (doc {exp_top:.2f}) bottom_only={e_bot} (doc None)")
        held["wood_tank_top_entity"] = e_both is not None and abs(e_both - exp_both) < 0.2 and e_top is not None and abs(e_top - exp_top) < 0.2
        held["wood_tank_bottom_entity"] = e_bot is None and e_both is not None
        for field, alt in ((const.CONF_BUILDING_STRUCTURE, "masonry"),
                           (const.CONF_BUILDING_ERA, "pre_1960"),
                           (const.CONF_BUILDING_FOUNDATION, "crawlspace"),
                           (const.CONF_HEATED_AREA, 220.0)):
            p, _, _ = run(probe({field: alt}))
            moved = (p.room_thermal_mass, p.heat_loss_coefficient, p.slab_thermal_mass) != (
                base.room_thermal_mass, base.heat_loss_coefficient, base.slab_thermal_mass)
            held[field] = moved
            print(f"# {field}={alt}: mass={p.room_thermal_mass} ua={p.heat_loss_coefficient} slab={p.slab_thermal_mass} (base {base.room_thermal_mass}/{base.heat_loss_coefficient}/{base.slab_thermal_mass})")
        # Upper emitter: ignored on a single-zone house, used on a two-zone one.
        s_rad, _, _ = run(probe({const.CONF_UPPER_EMITTER: "radiators"}))
        s_flo, _, _ = run(probe({const.CONF_UPPER_EMITTER: "floor"}))
        t_rad, _, _ = run(probe({"two_zone": True, const.CONF_UPPER_EMITTER: "radiators"}))
        t_flo, _, _ = run(probe({"two_zone": True, const.CONF_UPPER_EMITTER: "floor"}))
        fields = ("room_thermal_mass", "heat_loss_coefficient", "slab_thermal_mass",
                  "slab_heat_transfer", "upper_floor_thermal_mass", "radiator_power_fraction", "upper_floor_heat_loss", "lower_floor_thermal_mass", "lower_floor_heat_loss")
        diff_single = [f for f in fields if getattr(s_rad, f) != getattr(s_flo, f)]
        diff_two = [f for f in fields if getattr(t_rad, f) != getattr(t_flo, f)]
        print(f"# upper emitter: single-zone fields that move={diff_single}; two-zone={diff_two}")
        held[const.CONF_UPPER_EMITTER] = not diff_single and bool(diff_two)
        l_flo, _, _ = run(probe({const.CONF_LOWER_EMITTER: "floor"}))
        l_rad, _, _ = run(probe({const.CONF_LOWER_EMITTER: "radiators"}))
        print(f"# lower emitter: slab mass floor={l_flo.slab_thermal_mass} radiators={l_rad.slab_thermal_mass}")
        held[const.CONF_LOWER_EMITTER] = l_flo.slab_thermal_mass > l_rad.slab_thermal_mass
        # Restart: a second coordinator from the same entry reads the same physics.
        hass, created = run(entry({"two_zone": True, "buffer_tank": True}))
        a = coordinator(created, hass).thermal_params
        b = coordinator(created, hass).thermal_params
        restart = a == b or all(getattr(a, f) == getattr(b, f) for f in fields + ("two_zone_enabled", "buffer_tank_volume"))
    for k, v in held.items():
        print(f"RESULT holds_{k}={int(bool(v))} bool")
    print(f"RESULT oracles_held={sum(bool(v) for v in held.values())} of_{len(held)}")
    print(f"RESULT restart_identical={int(bool(restart))} bool")
    env_results()


main()
