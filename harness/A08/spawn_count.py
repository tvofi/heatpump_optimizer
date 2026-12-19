"""Count the coroutines HeatPumpOptimizerCoordinator.__init__ hands hass.async_create_task
on the _solve_coord configuration (tests/features.py ~31870), and the Store loads among them."""
import argparse, os, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default=".")
a = ap.parse_args()
root = os.path.abspath(a.root)
sys.path[:0] = [os.path.join(root, "tests", "hastub"), os.path.join(root, "tests"), os.path.join(root, "custom_components")]
os.chdir(root)
from harness import FakeHass, FakeEntry, FakeState
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
names = []
class H(FakeHass):
    def async_create_task(self, coro, name=None, eager_start=None):
        names.append(getattr(coro, "__qualname__", repr(coro)))
        coro.close()
        return None
hass = H({"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C")})
Coord(hass, FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
    "heat_pump_switch_entity": "switch.heat_pump", "indoor_temp_entity": "sensor.indoor",
    "outdoor_temp_entity": "sensor.outdoor", "ecl110_displace_set_topic": "ecl_solve/set",
    "ecl110_command_topic": "ecl_solve/command", "frost_hold": False}))
loads = [n for n in names if "load" in n.lower()]
for n in names: print("#", n)
print(f"RESULT spawned_in_init={len(names)}")
print(f"RESULT store_loads_in_init={len(loads)}")
