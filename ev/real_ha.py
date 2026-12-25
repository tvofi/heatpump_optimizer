"""Real Home Assistant, the integration set up as a config entry, a slow solver that is asked again during its solves.
Counts, never time. argv: <repo> <scenario>.
Scenarios: null (no request), once, chain (a request in every solve), newest (the target moves in solves 1-3),
mode (a fixed mode set in solve 2 of a chain), unload (the entry unloaded in solve 2 of a chain)."""
import asyncio, copy, dataclasses, logging, os, sys, tempfile
from datetime import timedelta
repo, scen = sys.argv[1], sys.argv[2]
cfgdir = tempfile.mkdtemp(prefix="hpo-ha-")
os.mkdir(os.path.join(cfgdir, "custom_components"))
open(os.path.join(cfgdir, "custom_components", "__init__.py"), "w").close()
os.symlink(os.path.join(repo, "custom_components", "heatpump_optimizer"), os.path.join(cfgdir, "custom_components", "heatpump_optimizer"))
sys.path.insert(0, cfgdir)
import importlib.abc, importlib.machinery, types
FAKE = ("paho",)  # third-party libraries absent here; nothing in these scenarios calls them


class Fake(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path=None, target=None):
        return importlib.machinery.ModuleSpec(name, self, is_package=True) if name.split(".")[0] in FAKE else None

    def create_module(self, spec):
        m = types.ModuleType(spec.name)
        m.__getattr__ = lambda n: (_ for _ in ()).throw(AttributeError(n)) if n.startswith("__") else type(n, (), {})
        return m

    def exec_module(self, module):
        pass


sys.meta_path.append(Fake())
from homeassistant import config_entries, loader
from homeassistant.core import CoreState, HomeAssistant
from homeassistant.helpers import (area_registry as ar, category_registry as cr, device_registry as dr, entity,
                                   entity_registry as er, floor_registry as fr, frame, issue_registry as ir,
                                   label_registry as lr, restore_state as rs, translation)
from homeassistant.util import dt as dt_util
logging.basicConfig(level=logging.WARNING, format="LOG %(levelname)s %(name)s %(message).300s")
for quietened in ('homeassistant.helpers.device_registry', 'homeassistant.helpers.frame', 'homeassistant.loader'):
    logging.getLogger(quietened).setLevel(logging.ERROR)
CAP = 12  # solves after which the rig stops asking, so an unbounded chain still ends


async def boot():
    hass = HomeAssistant(cfgdir)
    hass.config.skip_pip = True
    hass.config.latitude, hass.config.longitude, hass.config.currency = 59.0, 18.0, "SEK"
    await hass.config.async_set_time_zone("Europe/Stockholm")
    loader.async_setup(hass)
    frame.async_setup(hass)
    hass.config_entries = config_entries.ConfigEntries(hass, {})
    init = getattr(hass.config_entries, 'async_initialize', None)
    box = asyncio.ensure_future(init()) if init else None
    entity.async_setup(hass)
    for reg in (ar, cr, dr, er, fr, ir, lr, rs):
        if hasattr(reg, "async_setup"):
            reg.async_setup(hass)
        got = reg.async_load(hass)
        if asyncio.iscoroutine(got):
            await got
    if box:
        await box
    translation.async_setup(hass)
    hass.config.components.add("http")
    hass.set_state(CoreState.running)
    return hass


async def main():
    hass = await boot()
    from custom_components.heatpump_optimizer import const as K, coordinator as C, frontend, solve_gate

    async def noop(*a, **k):
        return None
    frontend.async_register_frontend = noop
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)

    async def prices(*a, **k):
        return "ok", [{"level": "NORMAL", "starts_at": (now + timedelta(hours=h)).isoformat(), "total": 1.0 + 0.5 * ((h // 4) % 2)}
                      for h in range(-3, 40)]
    C.pull_prices, C.async_get_clientsession = prices, lambda *a, **k: None
    calls, solves, trace, box, kept, flying = [], [], [], {}, {}, [0]

    async def onoff(call):
        eid = call.data["entity_id"]
        eid = eid[0] if isinstance(eid, list) else eid
        calls.append((call.service, eid))
        trace.append("write " + call.service)
        hass.states.async_set(eid, "on" if call.service.endswith("on") else "off")
    for d in ("switch", "homeassistant"):
        for s in ("turn_on", "turn_off"):
            hass.services.async_register(d, s, onoff)
    temp = {"unit_of_measurement": "°C", "device_class": "temperature"}
    hass.states.async_set("switch.pump", "off")
    hass.states.async_set("sensor.indoor", "20.5", temp)
    hass.states.async_set("sensor.outdoor", "-3", temp)
    import inspect
    want = dict(version=K.CONFIG_ENTRY_VERSION, minor_version=K.CONFIG_ENTRY_MINOR_VERSION, domain=K.DOMAIN, title="t",
                data={"tibber_token": "x", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
                      "heat_pump_switch_entity": "switch.pump"},
                options={}, source="user", unique_id="u", discovery_keys={}, subentries_data=None)
    names = inspect.signature(config_entries.ConfigEntry.__init__).parameters
    entry = config_entries.ConfigEntry(**{k: v for k, v in want.items() if k in names})

    def published():
        c = box.get("c")
        p = ((c.data or {}) if c else {}).get("predicted_cost")
        return int(p - 1000) if p else 0

    async def during(c, n):
        if n >= CAP:
            return
        if scen in ("chain", "unload", "mode"):
            await c.async_request_refresh()
        if scen == "newest" and n <= 3:
            c._ctx = dataclasses.replace(c._ctx, _opt_config=dataclasses.replace(c._ctx._opt_config, target_temp=21.0 + n))
            await c.async_request_refresh()
        if scen == "once" and n == 1:
            await c.async_request_refresh()
        if scen == "mode" and n == 2:
            await c.async_set_mode("comfort")
        if scen == "unload" and n == 2:
            trace.append("unload asked")
            box["un"] = hass.async_create_task(hass.config_entries.async_unload(entry.entry_id))

    async def slow(h, optimizer, inputs):
        flying[0] += 1
        solves.append(optimizer.config.target_temp)
        n = len(solves)
        trace.append(f"solve{n} starts target={solves[-1]:g}, published plan {published()}")
        assert flying[0] < 2, "two solves at once"
        try:
            if "r" not in kept:
                kept["r"] = await h.async_add_executor_job(lambda: optimizer.optimize(inputs=inputs))
            await during(box["c"], n)
            await asyncio.sleep(0.05)
        finally:
            flying[0] -= 1
        trace.append(f"solve{n} ends")
        res = copy.deepcopy(kept["r"])
        res.predicted_cost = float(1000 + n)
        shift = inputs.start_time - res.timestamps[0]
        res.timestamps = [t + shift for t in res.timestamps]
        return res
    C._await_optimize = slow

    cls = C.HeatPumpOptimizerCoordinator
    init, act = cls.__init__, cls._actuate_plan

    def patched(self, *a, **k):
        init(self, *a, **k)
        box["c"] = self
        last = [0]

        def seen():
            if (p := published()) != last[0]:
                last[0] = p
                trace.append(f"published plan {p}")
        self.async_add_listener(seen)

    async def actuate(self):
        r = self._optimization_result
        trace.append(f"actuates plan {int(r.predicted_cost - 1000) if r else 0} mode {self._mode}")
        await act(self)
    cls.__init__, cls._actuate_plan = patched, actuate
    await hass.config_entries.async_add(entry)
    quiet = 0
    for _ in range(400):
        await asyncio.sleep(0.05)
        c = box["c"]
        g = solve_gate.gate_for(c)
        idle = solves and not g.solving and c._refresh_task is None and not g.trailing and not getattr(g, "rerun", False)
        quiet = quiet + 1 if idle else 0
        if quiet > 60:
            break
    for i, x in enumerate(trace):
        if x.startswith("published plan"):
            first = sum(1 for y in trace[:i] if y.startswith("solve") and y.endswith("ends"))
            break
    else:
        first = None
    none = [s.entity_id for s in hass.states.async_all("sensor") if s.state == "no plan"]
    if entry.reason:
        print("reason", entry.reason)
    print("RESULT", scen, "solves", len(solves), "| solves finished before the first published plan", first,
          "| published now", published(), "| targets", [float(x) for x in solves], "| actuations", [x[9:] for x in trace if x.startswith("actuates")],
          "| switch writes", [x for x, _ in calls], "| mode", c._mode, "| entry", entry.state.name, "| no-plan sensors", len(none))
    for x in trace:
        print("  ", x)
    try:
        await asyncio.wait_for(hass.async_stop(force=True), 15)
    except Exception as e:  # noqa: BLE001
        print("stop", type(e).__name__)
asyncio.run(main())
