"""P5: a house with a wood furnace and no fire: the pump at full power with an electric element beside it charges a tank.
Is its own charge called outside heat? The real detector on the real ceiling (``_max_pump_rise``), no pump signal configured.
The heat is the model's own at the tank's temperature, as the group's harness takes it; the element adds its kilowatts.
args: S, the COP scale the PLAN believes while the pump delivers scale 1 (default: they agree); 'small': one tank size, three elements;
'unmetered': no power meter in the home (default: the meter reads the pump and its element, and the coordinator has it)"""
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import itertools
import homeassistant.util.dt  # noqa: F401
import profiles
from harness import FakeEntry, FakeHass
from heatpump_optimizer import external_heat as eh
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState, delivered_heat_kw
import heatpump_optimizer as pkg

T0 = datetime(2027, 1, 5, tzinfo=timezone.utc)
SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
SMALL, METERED = "small" in sys.argv, "unmetered" not in sys.argv
GRID = (("dhw",), (200.0,), (2.0, 3.0), (0.0, 3.0, 6.0), (-7.0, 7.0), (10, 15, 30)) if SMALL else (
    ("dhw", "buffer"), (200.0, 300.0, 500.0), (2.0, 3.0), (0.0, 2.0, 3.0, 6.0), (-15.0, -7.0, 0.0, 7.0), (5, 10, 15, 30))


def charge(tank, volume, power, element, outdoor, minutes, start, end):
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=profiles.house(
        mixing_valve_mode="smart_read", buffer_tank_volume=volume, dhw_tank_volume=volume, heat_pump_max_power=power,
        wood_furnace_enabled=True, external_heat_detection_enabled=True)))
    truth = ThermalModel(replace(coord._thermal_params))
    coord._thermal_model.params.cop_scale = SCALE
    p = coord._thermal_params
    cap = p.dhw_store.capacity_kwh_per_c if tank == "dhw" else p.buffer_tank_thermal_mass
    detector = coord._external_heat
    detector.config = coord._external_heat_config()
    assert detector.config.enabled
    water, hit, top = start, None, 0.0
    before = None
    for i in range(int(6 * 60 / minutes)):
        coord._current_state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=outdoor,
                                            buffer_tank_temperature=water, dhw_temperature=water)
        coord._measured_power = power + element if METERED else None
        shows = (eh.element_metered(coord._ctx._config, coord._measured_power),) if hasattr(eh, "element_metered") else ()
        ceiling = coord._max_pump_rise(tank, *shows)
        seen = detector.update(eh.ExternalHeatObservation(
            now=T0 + timedelta(minutes=minutes * i), measured_power_kw=coord._measured_power, commanded_power_kw=power,
            **{f"{tank}_temp": water, f"{tank}_max_rise_c_per_h": ceiling}))
        if before is not None:
            top = max(top, (water - before) * 60 / minutes / (ceiling * detector.config.capacity_margin))
        if seen.active and hit is None:
            hit = round(water, 1)
        if water >= end or hit is not None:
            break
        before = water
        for _ in range(minutes):
            kw = float(delivered_heat_kw(truth.params, truth.marginal_cop(outdoor, tank, water), power)) + element
            water += kw / 60 / cap
    return hit, top


rows = []
for tank, volume, power, element, outdoor, minutes in itertools.product(*GRID):
    rows.append(((tank, volume, power, element, outdoor, minutes), charge(tank, volume, power, element, outdoor, minutes, 45.0, 60.0)))
name = pkg.__file__.split("/")[-4]
for element in GRID[3]:
    for outdoor in GRID[4]:
        cells = [r for c, r in rows if c[3] == element and c[4] == outdoor]
        print(f"{name} {'metered' if METERED else 'no meter'}, believed scale {SCALE}: element {element} kW, {outdoor:>5} C: called outside heat in {sum(h is not None for h, _ in cells)} of {len(cells)} charges, closest {max(t for _, t in cells):.2f} of the threshold")
show = [(c, r) for c, r in rows if c[3] == 3.0 and r[0] is not None][:6]
print(name, "examples (tank, litres, pump kW, element kW, outdoor, minutes) -> flagged at C:", show)
