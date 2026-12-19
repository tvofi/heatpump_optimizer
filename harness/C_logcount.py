"""D10 group C: log lines per outage, per external fetch site, through the real refresh.

Metric: for N consecutive failed coordinator refreshes of one source, then one
recovered refresh, the count of log records at INFO or above emitted by the
integration's loggers plus the coordinator base class (key: logging records
captured on the root logger, level >= INFO, from loggers 'custom_components',
'heatpump_optimizer*', 'homeassistant*'). The rule asks: 1 on loss, 1 on recovery.
Also: records at WARNING+ on loss (the rule asks for INFO when self-written).
Run: PYTHONPATH=tests/hastub python3 <this file> [N]   (from WT root)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, asyncio, logging
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from datetime import timedelta
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
VERBOSE = "-v" in sys.argv

class Cap(logging.Handler):
    def __init__(self): super().__init__(logging.DEBUG); self.recs = []
    def emit(self, r): self.recs.append(r)
cap = Cap(); root = logging.getLogger(); root.addHandler(cap); root.setLevel(logging.DEBUG)
for noisy in ("asyncio",): logging.getLogger(noisy).setLevel(logging.WARNING)

def prices(hass, hours=48, start_off=0):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h + start_off)).isoformat(), "value": round(0.5 + 0.1*(h % 4), 3)} for h in range(hours)]}))

def weather_ok(hass):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("weather.home", FakeState("cloudy", attributes={"temperature": -3.0, "temperature_unit": "°C"}))
    async def handler(call):
        return {"weather.home": {"forecast": [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -3.0 + 0.1*h,
                 "wind_speed": 3.0, "precipitation": 0.0} for h in range(48)]}}
    hass.services.async_register("weather", "get_forecasts", handler)

def weather_fail(hass):
    async def handler(call):
        raise RuntimeError("weather service down")
    hass.services.async_register("weather", "get_forecasts", handler)

PROBES = {"dhw_temp_entity": ("sensor.dhw", "50.0"), "floor_return_temp_entity": ("sensor.floor_ret", "27.0"),
          "buffer_tank_temp_entity": ("sensor.buffer", "35.0")}

def build(extra=None):
    hass = FakeHass(); prices(hass); weather_ok(hass)
    hass.states.set("sensor.indoor", FakeState("21.4")); hass.states.set("sensor.outdoor", FakeState("-3.0"))
    for eid, v in PROBES.values(): hass.states.set(eid, FakeState(v))
    cfg = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
           const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           "dhw_tank_volume": 200.0, **{k: eid for k, (eid, _) in PROBES.items()},
           "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0}
    cfg.update(extra or {})
    entry = FakeEntry(data=cfg)
    coord = HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = coord
    return hass, coord

ROUTINE = ("Running heat pump optimization", "Optimization complete")

def ours(r):
    # the two per-cycle solve lines log every healthy cycle too; they say nothing about the outage
    return r.name.startswith(("heatpump_optimizer", "custom_components", "homeassistant")) and not r.getMessage().startswith(ROUTINE)

async def unavailable_entities(hass, coord):
    from heatpump_optimizer import sensor, binary_sensor, button, climate, switch, datetime as dtp
    added = []
    for mod in (sensor, binary_sensor, button, climate, switch, dtp):
        def add(ents, update_before_add=False):
            for e in ents: e.hass = hass; added.append(e)
        await mod.async_setup_entry(hass, coord.entry, add)
    return {type(e).__name__ for e in added if not e.available}

async def phase(coord, n):
    start = len(cap.recs)
    for _ in range(n):
        await coord.async_refresh()
    recs = [r for r in cap.recs[start:] if ours(r) and r.levelno >= logging.INFO]
    return recs

def show(tag, recs):
    if VERBOSE:
        for r in recs: print(f"   [{tag}] {r.levelname} {r.name}: {r.getMessage()[:140]}")

async def scenario(name, fail, recover, extra=None):
    hass, coord = build(extra)
    await coord.async_refresh(); await coord.async_refresh()   # healthy baseline
    base_ok = coord.last_update_success
    un0 = await unavailable_entities(hass, coord)
    fail(hass, coord)
    lost = await phase(coord, N)
    went = sorted((await unavailable_entities(hass, coord)) - un0)
    avail_during = coord.last_update_success
    recover(hass, coord)
    back = await phase(coord, 1)
    warnplus = sum(1 for r in lost if r.levelno >= logging.WARNING)
    show(name + ":loss", lost); show(name + ":recovery", back)
    print(f"SCEN {name}: healthy={base_ok} last_update_success_during={avail_during} after={coord.last_update_success} "
          f"loss_lines_over_{N}={len(lost)} loss_warning_plus={warnplus} recovery_lines={len(back)} entities_went_unavailable={went}")
    tag = name.replace("-", "_")
    print(f"RESULT {tag}_loss_lines_N{N}={len(lost)}")
    print(f"RESULT {tag}_loss_warning_plus_N{N}={warnplus}")
    print(f"RESULT {tag}_recovery_lines={len(back)}")
    print(f"RESULT {tag}_coordinator_failed={int(not avail_during)}")
    print(f"RESULT {tag}_entities_went_unavailable={len(went)}")
    SUMMARY.append((name, len(went), len(lost), len(back), sum(1 for r in lost if r.levelno >= logging.ERROR)))

def price_gone(hass, coord):
    hass.states._states.pop("sensor.prices", None) if hasattr(hass.states, "_states") else None
    hass.states.set("sensor.prices", FakeState("unavailable"))
    coord._prices = []
def price_back(hass, coord): prices(hass)
def price_bridged(hass, coord):
    hass.states.set("sensor.prices", FakeState("unavailable"))   # last fetched list still covers now
def w_fail(hass, coord): weather_fail(hass)
def w_back(hass, coord): weather_ok(hass)
def indoor_gone(hass, coord): hass.states.set("sensor.indoor", FakeState("unavailable"))
def indoor_back(hass, coord): hass.states.set("sensor.indoor", FakeState("21.4"))

def boom_down(hass, coord):
    async def boom(): raise RuntimeError("source read raised")
    coord._orig_ucs = coord._update_current_state; coord._update_current_state = boom
def boom_back(hass, coord):
    coord._update_current_state = coord._orig_ucs

def src(eid, val):
    return (lambda h, c: h.states.set(eid, FakeState("unavailable"))), (lambda h, c: h.states.set(eid, FakeState(val)))

SUMMARY = []
import aiohttp
import heatpump_optimizer.coordinator as _cm
_ORIG_PULL = _cm.pull_prices
async def _pull_http_down(*a, **k):
    raise aiohttp.ClientConnectionError("Cannot connect to host api.tibber.com")
def tibber_down(hass, coord):
    _cm.pull_prices = _pull_http_down; coord._prices = []
def tibber_back(hass, coord):
    _cm.pull_prices = _ORIG_PULL
import heatpump_optimizer.open_meteo as _om
_om.OpenMeteoSolar._should_refresh = lambda self, now, force: True   # every cycle attempts (the 20-min floor is wall time)
async def _json_down(self, session, url, params): return None          # the production failure value of _get_json
def _series():
    now = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
    return _om.IrradianceSeries(times=tuple(now + timedelta(hours=h) for h in range(48)), values=tuple(100.0 for _ in range(48)), resolution=timedelta(hours=1))
async def _fc_ok(self, session): return _series()
_ORIG_JSON, _ORIG_FC = _om.OpenMeteoSolar._get_json, _om.OpenMeteoSolar._fetch_forecast
_om.async_get_clientsession = lambda hass: object()   # the stub has no session; the patched fetches never touch it
def om_down(hass, coord):
    _om.OpenMeteoSolar._get_json = _json_down; _om.OpenMeteoSolar._fetch_forecast = _ORIG_FC
def om_back(hass, coord):
    _om.OpenMeteoSolar._fetch_forecast = _fc_ok

async def main():
    await scenario("price-unbridged", price_gone, price_back)
    await scenario("price-bridged", price_bridged, price_back)
    await scenario("tibber-http", tibber_down, tibber_back)
    await scenario("unexpected-exception", boom_down, boom_back)
    await scenario("weather", w_fail, w_back)
    _om.OpenMeteoSolar._fetch_forecast = _fc_ok
    await scenario("open-meteo", om_down, om_back, {"solar_forecast_source": "open_meteo"})
    await scenario("indoor-source", indoor_gone, indoor_back)
    await scenario("outdoor-source", *src("sensor.outdoor", "-3.0"))
    for k, (eid, val) in PROBES.items():
        await scenario(k.replace("_entity", "") + "-source", *src(eid, val))
asyncio.run(main())

silent = [n for n, w, l, b, e in SUMMARY if n.endswith("-source") and w and (l == 0 or b == 0)]
print("RESULT source_sites_unavailable_without_log=%d  # %s" % (len(silent), ",".join(silent)))
print("RESULT source_sites_examined=%d" % sum(1 for n, *_ in SUMMARY if n.endswith("-source")))
dbl = [n for n, w, l, b, e in SUMMARY if e >= 2]
print("RESULT failing_update_paths_error_logged_twice_on_loss=%d  # %s" % (len(dbl), ",".join(dbl)))
dbr = [n for n, w, l, b, e in SUMMARY if w and b >= 2 and not n.endswith("-source")]
print("RESULT failing_update_paths_logged_twice_on_recovery=%d  # %s" % (len(dbr), ",".join(dbr)))
print("RESULT failing_update_paths_examined=%d" % sum(1 for n, w, *_ in SUMMARY if w and not n.endswith("-source")))
pu = [x for x in SUMMARY if x[0] == "price-unbridged"][0]
print("RESULT price_unbridged_error_lines_on_loss=%d" % pu[4])
print("RESULT price_unbridged_lines_on_recovery=%d" % pu[3])
