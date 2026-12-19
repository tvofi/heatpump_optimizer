"""Runtime sentinel for the independent census: the only symbols whose liveness rests on a dynamic
lookup (a2_reach_census.py --strict --no-prefix reads exactly these 4 unreachable) are read at run time.
Wraps thermal_model's ``const`` binding in a recording proxy, calls ``_tabled_values({})`` (the
getattr(const, f"CONF_{key}") table), and prints which of the four the call actually fetched."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path.cwd() / "tests" / "hastub"))
import importlib  # noqa: E402

tm = importlib.import_module("custom_components.heatpump_optimizer.thermal_model")
WATCH = {"CONF_BUFFER_TANK_LOSS", "CONF_SOLAR_UPPER_FRACTION", "CONF_HOUSE_HEAT_LOSS_SCALE",
         "CONF_LOWER_FLOOR_LOSS_RATIO"}
seen = set()


class Proxy:
    def __init__(self, mod):
        self._m = mod

    def __getattr__(self, name):
        if name in WATCH:
            seen.add(name)
        return getattr(self._m, name)


real = tm.const
tm.const = Proxy(real)
try:
    owner = next(v for v in vars(tm).values() if isinstance(v, type) and "_tabled_values" in vars(v))
    owner._tabled_values({})
finally:
    tm.const = real
print(f"RESULT sentinel_fetched={len(seen)}/4 {sorted(seen)} missing={sorted(WATCH - seen)}")
