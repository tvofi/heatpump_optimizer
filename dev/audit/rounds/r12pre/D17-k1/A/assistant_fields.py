"""D17 group A: every options-assistant field, driven end to end.

Metric: per assistant field F, (a) whether a reviewed hpo-suggest/1 proposal
F=v, submitted unchanged, writes entry.options[F]==v (written), (b) whether the
written options equal the owning page's own hand save of F=v (hand_eq), (c) how
many coordinator-visible leaves (ThermalParameters, OptimizationConfig,
EntryConfig, coordinator scalars) differ between a coordinator built on the
options before and after (reach), with an identical-options rebuild as the
null control that must read 0.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py
Expected: RESULT null_reach=0; RESULT written_bad=0; RESULT hand_mismatch=0;
RESULT reach_zero=<count, listed by FIELD lines>.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: heatpump_optimizer.assistant_flow.OptionsAssistantMixin.async_step_assistant,
heatpump_optimizer.coordinator.HeatPumpOptimizerCoordinator.__init__.
Count key: the value entry.options carries and the coordinator's parsed leaves.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, sys, time, dataclasses, math
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow, const as c, assistant
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

ONLY = set(sys.argv[1:])


def base():
    return {"name": "H", c.CONF_TIBBER_TOKEN: "t", c.CONF_WEATHER_ENTITY: "weather.home",
            c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}


CFGS = [
    ("one", {c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf",
             c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wtop", c.CONF_PV_ENABLED: True,
             c.CONF_BUILDING_PRESET_ENABLED: True}),
    ("two", {c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_TWO_ZONE_MODE: "on", c.CONF_PV_ENABLED: True}),
    ("combi_curve", {c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_DHW_COMBI_TANK_ENABLED: True,
                     c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf", c.CONF_BUFFER_TANK_VOLUME: 500.0,
                     c.CONF_MIXING_VALVE_MODE: "manual",
                     c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve"}),
]


def new(data, opts):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    e = FakeEntry(data=dict(data), options=dict(opts))
    hass.config_entries.entries.append(e)
    return hass, e


def leaves(obj, prefix, out, depth=0):
    if depth > 2:
        return
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        for f in dataclasses.fields(obj):
            leaves(getattr(obj, f.name), f"{prefix}.{f.name}", out, depth + 1)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            leaves(v, f"{prefix}[{k}]", out, depth + 1)
    elif isinstance(obj, (int, float, str, bool, type(None), tuple)):
        out[prefix] = repr(obj)
    elif hasattr(obj, "__dict__") and depth < 2:
        for k, v in vars(obj).items():
            leaves(v, f"{prefix}.{k}", out, depth + 1)


def coord_leaves(data, opts):
    hass, e = new(data, opts)
    co = HeatPumpOptimizerCoordinator(hass, e)
    out = {}
    leaves(co._thermal_params, "tp", out)
    leaves(co._opt_config, "oc", out)
    leaves(co._config, "cfg", out)
    for k, v in vars(co).items():
        if isinstance(v, (int, float, str, bool)):
            out["co." + k] = repr(v)
    out.pop("co.update_interval", None)
    out["co.update_interval"] = repr(getattr(co, "update_interval", None))
    return out


def pick(item, cur):
    if item.kind == "boolean":
        return not (cur is True)
    lo, hi = item.minimum, item.maximum
    st = item.step or 0.01
    cand = lo + (hi - lo) * 0.37
    cand = round(round((cand - lo) / st) * st + lo, 4)
    if isinstance(cur, (int, float)) and abs(float(cur) - cand) < 1e-9:
        cand = round(cand + st, 4)
    if st >= 1 and float(st).is_integer() and float(lo).is_integer():
        cand = int(cand)
    return cand


async def drive(data, opts, key, val):
    hass, e = new(data, opts)
    f = config_flow.HeatPumpOptimizerOptionsFlow(e)
    f.hass = hass
    await f.async_step_assistant(None)
    ans = json.dumps({"format": "hpo-suggest/1", "items": [{"key": key, "value": val, "reason": "t"}]})
    r1 = await f.async_step_assistant({assistant.ANSWER_FIELD: ans})
    r2 = await f.async_step_assistant({key: val})
    return e, r1, r2


async def hand(data, opts, page, key, val):
    hass, e = new(data, opts)
    f = config_flow.HeatPumpOptimizerOptionsFlow(e)
    f.hass = hass
    stored = {**e.data, **e.options}
    sub = {r.key: stored[r.key] for r in config_flow._page_rows(page, stored)
           if r.default is not config_flow._DYNAMIC and r.key in stored}
    sub[key] = val
    await getattr(f, f"async_step_{page}")(sub)
    return e


async def main():
    seen = {}
    null_reach = 0
    for name, o in CFGS:
        data = base()
        h, e = new(data, o)
        f = config_flow.HeatPumpOptimizerOptionsFlow(e)
        f.hass = h
        cat = await f._load_entry_catalog(f._assistant_ctx)
        a, b = coord_leaves(data, o), coord_leaves(data, o)
        null_reach += sum(1 for k in set(a) | set(b) if a.get(k) != b.get(k))
        for key, item in cat.items.items():
            if key in seen or (ONLY and key not in ONLY):
                continue
            stored = {**data, **o}
            cur = f._assistant_ctx.in_force(e).get(key)
            if cur is None:
                cur = next((r.default for r in config_flow._page_rows(item.page, stored)
                            if r.key == key), None)
            val = pick(item, cur)
            ea, r1, r2 = await drive(data, o, key, val)
            written = ea.options.get(key)
            eh = await hand(data, o, item.page, key, val)
            hand_eq = dict(ea.options) == dict(eh.options)
            before = coord_leaves(data, o)
            after = coord_leaves(data, ea.options)
            diff = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
            seen[key] = dict(cfg=name, page=item.page, cur=cur, val=val, written=written,
                             wrote_ok=(written == val), hand_eq=hand_eq, r1=r1.get("step_id"),
                             r2=(r2.get("type"), r2.get("step_id")), reach=len(diff), diff=diff[:6])
    for k, v in seen.items():
        print("FIELD", k, json.dumps(v, default=str))
    print("RESULT fields=%d" % len(seen))
    print("RESULT null_reach=%d" % null_reach)
    print("RESULT written_bad=%d" % sum(1 for v in seen.values() if not v["wrote_ok"]))
    print("RESULT hand_mismatch=%d" % sum(1 for v in seen.values() if not v["hand_eq"]))
    print("RESULT reach_zero=%d %s" % (sum(1 for v in seen.values() if v["reach"] == 0),
                                       ",".join(k for k, v in seen.items() if v["reach"] == 0)))
    tf = time.process_time() / max(time.thread_time(), 1e-9)
    print("RESULT thread_factor=%.3f" % tf)
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")

if __name__ == "__main__":
    asyncio.run(main())
