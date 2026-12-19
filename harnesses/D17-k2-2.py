"""Lens-2 harness for D17-k2-2 (independent of the finder's; no device pre-fill at all).
Promise: docs/setup.md:176 Quick setup is "One page of questions about the house" and returns
  to the menu (docs/configuration.md:30-35), whose "Continue setup" walks the screens; the
  Quick-setup page (strings.json config.step.quick_setup) says "Tell the optimizer what your
  system is and it does the rest". Oracle: after the user answers Quick setup, a later wizard
  page shows the answer's effect, so an untouched walk of Continue setup creates the same
  model as leaving via Finish setup now.
Metric: ThermalParameters fields (coordinator built from the created entry) that Quick setup
  moved away from shipped defaults (Finish-now entry vs a no-Quick-setup Finish-now entry) and
  that Continue setup, every later page submitted untouched, moves back (differs from the
  Finish-now value). Run on both building branches (describe questionnaire, raw thermal).
Also checks the menu after Quick setup still offers Continue setup (reachability).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile, dataclasses, math
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="l2k22_"))
import voluptuous as vol
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow, const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

FIRST = {"name": "HPO", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
         const.CONF_PRICE_ENTITY: "sensor.price", const.CONF_WEATHER_ENTITY: "weather.home"}
ANSWERS = {"buffer_tank": True, "dhw_tank": True, "building_structure": "masonry",
           "building_era": "pre_1960", "heated_area_m2": 210.0, "lower_floor_emitter": "radiators"}

def shown(form):
    out = {}
    for m in (form.get("data_schema") or vol.Schema({})).schema:
        k = str(getattr(m, "schema", m)); d = getattr(m, "default", vol.UNDEFINED)
        if d is not vol.UNDEFINED:
            out[k] = d() if callable(d) else d
        elif "suggested_value" in (getattr(m, "description", None) or {}):
            out[k] = m.description["suggested_value"]
    return out

async def call(flow, name, data=None):
    return await getattr(flow, f"async_step_{name}")(data)

async def walk(quick, route):
    hass = FakeHass(); hass.states.set("sensor.price", FakeState("1.0"))
    flow = config_flow.HeatPumpOptimizerConfigFlow(); flow.hass = hass
    await call(flow, "user", dict(FIRST))
    menu = await call(flow, "user_sensors", {})
    info = {}
    if quick:
        q = await call(flow, "quick_setup", None)
        r = await call(flow, "quick_setup", {**shown(q), **ANSWERS})
        # the device pre-fill page always appears on the quick path; leave it empty (decline)
        guard = 0
        while r.get("type") == "form" and r.get("step_id") == "device_prefill" and guard < 3:
            r = await call(flow, "device_prefill", {}); guard += 1
        info["menu_after_quick"] = r.get("menu_options") if r.get("type") == "menu" else (r.get("type"), r.get("step_id"))
    if route == "finish":
        pass
    else:
        t = await call(flow, "temperature", None)
        r = await call(flow, "temperature", shown(t))
        # the branch menu: building questionnaire or raw values
        page = r.get("step_id")
        nxt = {"describe": "building_describe", "thermal": "thermal"}[route]
        visited = []
        guard = 0
        while guard < 12:
            guard += 1
            if r.get("type") == "menu":
                if nxt is None: break
                name = nxt; nxt = None
            elif r.get("type") == "form":
                name = r["step_id"]
                if name == "setup_overview": break
            else:
                break
            form = await call(flow, name, None)
            visited.append(name)
            if name == "building_describe":
                info["describe_shows"] = {k: shown(form).get(k) for k in ("building_structure", "building_era", "heated_area_m2", "buffer_tank")}
            r = await call(flow, name, shown(form))
        info["visited"] = visited
    ov = await call(flow, "setup_overview", None)
    created = await call(flow, "setup_overview", {})
    assert created.get("type") == "create_entry", created
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=created["data"], options=created.get("options") or {}))
    return dataclasses.asdict(co.thermal_params) if dataclasses.is_dataclass(co.thermal_params) else vars(co.thermal_params), info

def diff(a, b):
    out = {}
    for k in a:
        x, y = a[k], b.get(k)
        if isinstance(x, float) and isinstance(y, float) and (math.isclose(x, y, rel_tol=1e-9) or (math.isnan(x) and math.isnan(y))):
            continue
        if x != y and not isinstance(x, (list, dict)):
            out[k] = (x, y)
    return out

async def main():
    base, _ = await walk(False, "finish")
    qfin, info = await walk(True, "finish")
    print("# menu after quick setup:", info.get("menu_after_quick"))
    moved = diff(base, qfin)
    print("# fields Quick setup moved:", moved)
    for route in ("describe", "thermal"):
        qc, inf = await walk(True, route)
        back = {k: (qfin[k], qc[k]) for k in moved if diff({k: qfin[k]}, {k: qc[k]})}
        print(f"# {route}: pages={inf.get('visited')} describe_shows={inf.get('describe_shows')}")
        print(f"# {route}: (finish-now value, continue-setup value) = {back}")
        print(f"RESULT {route}_quick_fields_reverted={len(back)} of {len(moved)}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")

asyncio.run(main())
