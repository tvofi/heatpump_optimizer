import sys, copy, dataclasses
def load(r):
    sys.path[:0] = [r + "/tests", r + "/tests/hastub", r + "/custom_components"]
    import harness  # noqa
    import heatpump_optimizer
    assert heatpump_optimizer.__file__.startswith(r + "/"), heatpump_optimizer.__file__
def houses():
    from heatpump_optimizer.thermal_model import ThermalParameters as P, ThermalState as S
    from heatpump_optimizer.zone_groups import ZoneGroupSpec as Z
    from heatpump_optimizer import defrost
    def g(n, **k): return Z(f"g{n}", f"Z{n}", **k)
    z3 = (g(1, emitter_kind="slab", slab_mass_kwh_per_k=3.3, slab_transfer_kw_per_k=0.55, ua_share=1.3, adjacency=(("g2", 0.21),)),
          g(2, thermal_mass_kwh_per_k=3.7, ua_share=0.8, solar_share=1.9, exposure_factor=1.4, adjacency=(("g1", 0.21), ("g3", 0.09))),
          g(3, thermal_mass_kwh_per_k=1.1, ua_share=0.6, area_share=0.4, adjacency=(("g2", 0.09),)))
    st = dict(room_temperature=20.3, slab_temperature=24.1, outdoor_temperature=-4.0, upper_floor_temperature=21.2,
              lower_floor_temperature=19.4, buffer_tank_temperature=41.7)
    prof = [0.1 + 0.03 * i for i in range(24)]
    out = {
     "1z": (dict(room_thermal_mass=7.7, slab_thermal_mass=3.1, heat_loss_coefficient=0.21, internal_gains_profile=list(prof), defrost_derate=defrost.DefrostDerate()), st),
     "1z-radiators": (dict(upper_floor_emitter="radiators", room_thermal_mass=12.3, buffer_tank_volume=210.0), st),
     "2z": (dict(two_zone_enabled=True, upper_floor_thermal_mass=2.3, lower_floor_heat_loss=0.093, lower_floor_loss_ratio=1.2), {**st, "upper_slab_temperature": 23.3}),
     "3z": (dict(zone_groups=z3), {**st, "zone_temperatures": (20.1, 21.3, 18.8), "zone_slab_temperatures": (24.4, 21.3, 18.8)}),
     "1z-valve": (dict(mixing_valve_mode="manual", buffer_tank_volume=500.0, mixing_valve_target=21.5), st),
     "2z-valve-wood": (dict(two_zone_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=750.0, wood_tank_configured=True, wood_tank_volume=620.0), {**st, "wood_tank_temperature": 63.0}),
     "2z-direct-slab": (dict(two_zone_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=300.0, topology_layout_override="valve_upper_direct_slab"), st),
     "3z-valve": (dict(zone_groups=z3, mixing_valve_mode="manual", buffer_tank_volume=400.0), {**st, "zone_temperatures": (20.1, 21.3, 18.8), "zone_slab_temperatures": (24.4, 21.3, 18.8)}),
     "1z-combi": (dict(one_store=True, dhw_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=300.0, dhw_tank_volume=180.0, dhw_charge_below=0.2, dhw_effectiveness=0.8), st),
     "2z-dhw": (dict(two_zone_enabled=True, dhw_enabled=True, dhw_tank_volume=170.0, buffer_tank_volume=80.0), st),
    }
    for k, (kw, s) in out.items():
        yield k, (lambda kw=kw: P(**copy.deepcopy(kw))), S(**s)
def modes():
    from heatpump_optimizer import const, mixing_valve
    return [v for k, v in vars(const).items() if k.startswith("MIXING_VALVE_MODE") and isinstance(v, str)], mixing_valve
STEPS = [dict(electrical_power=1.7, outdoor_temp=-4.0), dict(electrical_power=4.6, outdoor_temp=2.5, wind_speed=6.0, precipitation=1.2, solar_radiation=310.0, hour_of_day=13.5),
         dict(electrical_power=0.0, outdoor_temp=-11.0, hour_of_day=3.0, external_heat_kw=1.1, humidity=88.0), dict(electrical_power=5.0, outdoor_temp=1.0, dt_hours=1.0, humidity=93.0, hour_of_day=0.0)]
def enc(v):
    import numpy as np
    if isinstance(v, np.ndarray): return (v.shape, str(v.dtype), v.tobytes())
    if isinstance(v, float): return v.hex()
    if isinstance(v, (tuple, list)): return tuple(enc(x) for x in v)
    if isinstance(v, dict): return tuple((k, enc(x)) for k, x in sorted(v.items()))
    return repr(v)
def out(model, state, batch=True, steps=STEPS):
    import numpy as np
    r = []
    s = state
    for k in steps:
        s = model.simulate_step(s, **k)
        r.append(enc(dataclasses.asdict(s)) + (enc(float(model._step_buffer_refused)), enc(float(model._step_wood_refused))))
    if batch:
        from heatpump_optimizer.thermal_model import WeatherSeries
        import inspect
        n = 6; f = {"outdoor_temps": [-4.0, -3, 0, 2, 1, -6], "solar_radiation": [0.0, 0, 90, 200, 40, 0], "wind_speeds": [3.0] * n, "precipitation": [0.0, 1, 0, 0, 2, 0]}
        w = WeatherSeries(**{k: np.array(v, float) for k, v in f.items()})
        r.append(enc(model.simulate_trajectory_batch(state, np.array([[1.0, 2, 0, 4, 3, 0], [0.0] * n, [5.0] * n]), w)))
    return r
