"""#4502 sibling: a PV export-price entity reading 1e12 SEK/kWh is used unbounded (price rows are bounded by price_bound).
Run from the repository root: python3 <this file> [control]. Exit 1 = published, 0 = not. control reads 0.3."""
import os, sys
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ[_k] = "1"
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.abspath(_p) for _p in ("tests/hastub", "tests", "custom_components")]
CONTROL = "control" in sys.argv[1:]
sys.argv = sys.argv[:1]
EXTRA = {"pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price_entity": "sensor.x"}
import asyncio, datetime as dt, logging
logging.disable(logging.CRITICAL)
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
day = dt.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
rows = [{"start": (day + dt.timedelta(hours=h)).isoformat(), "value": 1.0 + (h % 5) * 0.2} for h in range(48)]
value = "0.3" if CONTROL else "1e12"
cfg = {"weather_entity": "weather.home", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.price",
       const.CONF_INDOOR_TEMP_ENTITY: "sensor.in", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", **EXTRA}
states = {"sensor.price": FakeState("1.0", unit="SEK/kWh", attributes={"raw_today": rows[:24], "raw_tomorrow": rows[24:], "unit_of_measurement": "SEK/kWh"}),
          "sensor.in": FakeState("21", unit="°C"), "sensor.out": FakeState("-2", unit="°C"), "sensor.x": FakeState(value, unit="SEK/kWh")}
absurd = []
def walk(node, path):
    if isinstance(node, dict):
        for key, child in node.items(): walk(child, f"{path}/{key}")
    elif isinstance(node, (list, tuple)):
        for i, child in enumerate(node): walk(child, f"{path}/{i}")
    elif isinstance(node, float) and abs(node) >= 1e8 and any(w in path for w in ("cost", "price", "saving")):
        absurd.append((path, node))
async def main():
    c = HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data=cfg))
    await c._async_update_data(); await c.async_run_optimization()
    data = c._build_data_dict(); walk(data, "")
    print("RESULT reading", value, "status", data.get("optimization_status"), "absurd_published", len(absurd), absurd[:3])
asyncio.run(main())
raise SystemExit(bool(absurd))
