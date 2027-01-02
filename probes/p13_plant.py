"""The test suite's own model of a house (`tests/house_plant.py`), built for one and for two floors at one tree.

    python3 p13_plant.py <tree>
Group: r13-one-engine-end."""
import sys

from lib import use

label = use(sys.argv[1])
import house_plant  # noqa: E402
from heatpump_optimizer import const as c  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

plant = next(v for v in vars(house_plant).values() if isinstance(v, type) and v.__module__ == "house_plant" and "balance_mode" in (v.__init__.__code__.co_varnames))
for name, cfg in (("one zone", {}), ("two floors", {"two_zone_mode": "on", "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.12})):
    cfg = {"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, **cfg}
    try:
        made = plant(cfg, ThermalParameters.from_config(cfg), False, False, 1, 35.0)
        print(label, name, plant.__name__, "built, conductances", [round(u, 4) for u in made.ua])
    except Exception as err:  # noqa: BLE001 - what it raises is the result
        print(label, name, plant.__name__, "RAISED", type(err).__name__, err)
