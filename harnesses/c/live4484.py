"""#4484 sibling: a choice option read raw, stored as a list, raises after async_migrate_entry (from v6).
Run from the repository root: python3 <this file> [control]. Exit 1 = raises, 0 = not. control stores text."""
import os, sys
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ[_k] = "1"
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.abspath(_p) for _p in ("tests/hastub", "tests", "custom_components")]
CONTROL = "control" in sys.argv[1:]
sys.argv = sys.argv[:1]
import asyncio, logging, traceback
logging.disable(logging.CRITICAL)
from harness import FakeHass, FakeState, FakeEntry
import heatpump_optimizer as pkg
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
value = "garbage" if CONTROL else ["x", 1]
failed = 0
for key in ("building_era", "building_foundation", "wood_type", "wood_packing"):
    hass = FakeHass({"sensor.in": FakeState("21", unit="°C")})
    entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in", key: value})
    entry.version = 6
    async def go():
        await pkg.async_migrate_entry(hass, entry)
        c = HeatPumpOptimizerCoordinator(hass, entry); await c._update_current_state(); c._build_data_dict()
    try:
        asyncio.run(go()); print("RESULT", key, "ok")
    except Exception as err:
        failed = 1; last = traceback.extract_tb(err.__traceback__)[-1]
        print("RESULT", key, type(err).__name__, "at", os.path.basename(last.filename), last.lineno, last.name)
raise SystemExit(failed)
