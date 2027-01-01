"""D2.M1 switch-back-slab: 5 layouts x 3 combi tanks through the real coordinator cycle.

Metric: K between the unsensed slab after a 30-min interval that ran hot water for its first half and heating for its
second at 4 kW, and the same house's slab after 30 min of heating at 2 kW (the same space heat).
Run (export root): PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D2/s1/switch_back_slab.py [--perturb]
Expected: 0 in every cell (<= 1e-9 K); --perturb books the whole draw as space heat and the number rises.
Key: the slab temperature the coordinator publishes. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, resource, sys, time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
sys.path[:0] = ["tests"]
from harness import FakeEntry, FakeHass, FakeState, learners_of
import plants  # noqa: F401  its import gives the coordinator the settable fields the tests drive
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, draw_range, heat_energy, thermal_model as TM
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

T0 = datetime(2026, 10, 5, 3, 0, tzinfo=timezone.utc)
FLOORS = {"two_zone_mode": "always", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5, "upper_floor_heat_loss": 0.10,
          "lower_floor_heat_loss": 0.09, "inter_zone_heat_transfer": 0.6, "radiator_power_fraction": 0.4}
VALVE = {"mixing_valve_mode": "manual", "buffer_temp_entity": "sensor.buffer", "buffer_tank_volume": 300.0}
WOOD = {const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood", const.CONF_WOOD_TANK_VOLUME: 300.0}
LAYOUTS = {
    "no_valve": {}, "single_tank_valve": VALVE, "slab_shunt": {**VALVE, const.CONF_TOPOLOGY_LAYOUT: "slab_shunt"},
    "two_tank_4way": {**FLOORS, **VALVE, **WOOD}, "valve_upper_direct_slab": {**FLOORS, **VALVE, const.CONF_TOPOLOGY_LAYOUT: "valve_upper_direct_slab"},
}


def slab(layout, combi, kw, before, mode, metered=False):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "optimization_interval": 30.0, "heat_pump_power_entity": "sensor.hp_power", "heat_pump_mode_entity": "select.pump_mode",
           "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw", **LAYOUTS[layout],
           const.CONF_DHW_COMBI_TANK_ENABLED: True, const.CONF_DHW_COMBI_TANK_TYPE: combi}
    cfg = TM.store_as_two_tanks(cfg)
    if cfg.get(const.CONF_COMBI_STORE):
        cfg[const.CONF_COMBI_CHARGE_BELOW] = 0.4
    if metered:
        cfg.update({"heat_pump_thermal_power_entity": "sensor.heat", "heat_meter_sees_dhw": True})
    coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    coord._snapshots_loaded = True
    ctx = getattr(coord, "_ctx", coord)
    ctx.publish(coord, TM.ThermalState(room_temperature=21.0, outdoor_temperature=5.0, slab_temperature=23.0, upper_floor_temperature=21.0,
                                       lower_floor_temperature=21.0, buffer_tank_temperature=42.0, dhw_temperature=50.0,
                                       wood_tank_temperature=35.0 if layout == "two_tank_4way" else None))
    now, start = T0 + timedelta(minutes=30), T0
    learners_of(coord)._last_house_sample_time = start
    learners_of(coord)._last_house_sample = getattr(coord, "_ctx", coord)._current_state  # the published one, not the handle before it
    coord._optimization_result = SimpleNamespace(slab_temp_trajectory=[25.0, 25.5, 26.0], timestamps=[now + timedelta(minutes=30 * i) for i in range(3)])
    coord._current_action = {"power": 4.0, "mode": "auto", "heat_pump_on": True}
    dt_util.freeze(now)
    try:
        for e, v, unit in (("indoor", 21.0, "°C"), ("outdoor", 5.0, "°C"), ("hp_power", kw, "kW"), ("buffer", 42.0, "°C"),
                           ("dhw", 50.0, "°C"), ("wood", 35.0, "°C"), ("heat", 3.0 * kw, "kW")):
            coord.hass.states.set(f"sensor.{e}", FakeState(str(v), last_updated=now, unit=unit))
        meter = heat_energy.meter_of(coord)
        meter.observe_mode(start, before, True, start - timedelta(hours=1)); meter.cycle = (None, start)
        st = FakeState(mode, last_updated=now, attributes={"options": [mode]})
        switched = before != (heat_energy.MODE_DHW if mode.startswith("DHW") else heat_energy.MODE_HEAT)
        st.last_changed = now - timedelta(minutes=15 if switched else 90)
        coord.hass.states.set("select.pump_mode", st)
        asyncio.run(coord._update_current_state())
    finally:
        dt_util.freeze(None)
    ctx = getattr(coord, "_ctx", coord)
    return ctx._current_state.slab_temperature, ctx._thermal_params


if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    if "--perturb" in sys.argv:
        draw_range.space_share = lambda space, dhw: 1.0
    worst, n, dead = 0.0, 0, 0
    H, W = heat_energy.MODE_HEAT, heat_energy.MODE_DHW
    for layout in LAYOUTS:
        for combi in const.COMBI_TANK_PRESETS:
            back, p = slab(layout, combi, 4.0, W, "Heating")
            half, _ = slab(layout, combi, 2.0, H, "Heating")
            full, _ = slab(layout, combi, 4.0, H, "Heating")
            water, _ = slab(layout, combi, 4.0, W, "DHW (Hot Water)")
            idle, _ = slab(layout, combi, 0.0, H, "Heating")
            mback, _ = slab(layout, combi, 4.0, W, "Heating", True)
            gap = max(abs(back - half), abs(water - idle), abs(mback - half))
            worst, n = max(worst, gap), n + 1
            dead += full == half
            print(f"CELL switch-back-slab layout={layout} combi_tank={combi} resolves_to={p.topology_layout} one_store={p.one_store} below={p.dhw_charge_below:.1f} "
                  f"switch_back={back:.6f} half={half:.6f} full={full:.6f} hot_water={water:.6f} idle={idle:.6f} metered_back={mback:.6f} gap={gap:.1e} K", flush=True)
    print(f"RESULT slab_cells={n} count\nRESULT slab_gap_max={worst:.3e} K\nRESULT slab_cells_insensitive_to_draw={dead} count")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - t0, 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")
