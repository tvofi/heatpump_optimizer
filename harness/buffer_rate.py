"""buffer_rate.py save|load <json>: run from a checkout. `save`: an owner sets the buffer standing loss through the service path, the learner's own payload is
written out. `load`: a new coordinator loads that payload through the store loader. Usage: save on the old tree, load on the new one."""
import asyncio, inspect, json, logging, os, sys
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const as C, coordinator as cm
def S(v, u="°C"): return FakeState(str(v), attributes={"unit_of_measurement": u})
def coord(valve, vol):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", C.CONF_INDOOR_TEMP_ENTITY: "sensor.in", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out",
           C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf", C.CONF_BUFFER_TANK_VOLUME: vol, C.CONF_MIXING_VALVE_MODE: valve}
    return cm.HeatPumpOptimizerCoordinator(FakeHass({"sensor.in": S(21), "sensor.out": S(-5), "sensor.buf": S(41)}), FakeEntry(data=cfg))
what, path = sys.argv[1:3]
async def save():
    out = {}
    for valve in ("none", "manual"):
        c = coord(valve, 500.0); prior = c._learned.buffer_cooling_rate
        async def nop(*a, **k): return None
        c._learned.store.async_wait_for_read = nop
        try: await c.async_update_thermal_params({"buffer_cooling_rate": 0.42})
        except Exception as e: print("service path stopped after the set:", type(e).__name__, e)  # the refresh behind it needs a whole Home Assistant
        out[valve + " set"] = c._learned.payload()
        c._learned.buffer_cooling_samples = 12; out[valve + " learned"] = c._learned.payload()
        c._learned.buffer_cooling_samples = 0
        print(valve, "prior", round(prior, 3), "after the service", c._learned.buffer_cooling_rate, "samples", c._learned.buffer_cooling_samples)
    json.dump(out, open(path, "w"), default=str)
async def load():
    for name, doc in json.load(open(path)).items():
        for vol in (500.0, 1000.0):
            c = coord(name.split()[0], vol); lr = c._learned
            async def get(d=doc): return json.loads(json.dumps(d))
            lr.store.async_load = get
            saved = []
            async def put(d): saved.append(d)
            lr.store.async_save = put
            loader = getattr(lr, "async_load", None) or getattr(lr, "async_load_state")
            await loader()
            print(f"{name:15s} stored {doc['buffer_cooling_rate']:.3f} ({doc['buffer_cooling_samples']} samples, anchor {doc.get('buffer_tank_volume_anchor')}) volume now {vol:.0f}: "
                  f"rate in force {lr.buffer_cooling_rate:.3f}, plan's {c._thermal_params.buffer_cooling_rate:.3f}, saved again {[round(d['buffer_cooling_rate'],3) for d in saved]}")
asyncio.run(save() if what == "save" else load())
