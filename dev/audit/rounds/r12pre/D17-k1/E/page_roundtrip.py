"""D17-k1 E: every field of the group-E options steps reaches the configuration a restart builds.

Metric: per step (building, building_preset, hot_water, hot_water_tank, learning_features,
thermal_model_zones, hot_water_pumps, learning, thermal_model), each non-entity leaf field is
changed alone to another valid value, the page saved (strings.json `after_save`: "Saving writes
through immediately"), and a coordinator rebuilt from the entry; the field counts as lost when
the rebuilt coordinator's effective_config does not carry the saved value.
RESULT lost=<fields lost>, RESULT refused=<fields whose valid change the page refused>.
Key: coord.effective_config[key] on the rebuilt coordinator.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/page_roundtrip.py [--perturb]
Expected at 20d2f3a9: lost=0. --perturb drops the saved options before the rebuild: lost=examined.
Machine: shared sandbox, linux.
"""
import sys, asyncio, math
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, tail, BASE, _nested
from homeassistant.helpers import selector as sel
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

PERTURB = "--perturb" in sys.argv
STEPS = ["building", "building_preset", "hot_water", "hot_water_tank", "learning_features",
         "thermal_model_zones", "hot_water_pumps", "learning", "thermal_model"]
SKIP_TEXT = {"heat_pump_cop_map"}


def leaves(schema, path=()):
    for marker, value in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = _nested(value)
        if inner is not None:
            yield from leaves(inner, path + (key,))
        else:
            yield path, key, marker, value


def alternative(marker, value, shown):
    if value is bool or isinstance(value, sel.BooleanSelector):
        return (not shown) if isinstance(shown, bool) else True
    if isinstance(value, sel.SelectSelector):
        opts = [o if isinstance(o, str) else o.get("value") for o in (value.config.get("options") or [])]
        others = [o for o in opts if o != shown]
        return others[-1] if others else None
    if isinstance(value, sel.NumberSelector):
        lo, hi = value.config.get("min"), value.config.get("max")
        step = value.config.get("step") or 1
        step = 1 if step == "any" else step
        base = shown if isinstance(shown, (int, float)) and not isinstance(shown, bool) else (lo if lo is not None else 1)
        cand = base + step
        if hi is not None and cand > hi:
            cand = base - step
        if lo is not None and cand < lo:
            return None
        return round(cand, 6)
    return None


def put(body, path, key, val):
    d = body
    for p in path:
        d = d.setdefault(p, {})
    d[key] = val


async def main():
    lost, refused, examined, skipped = [], [], 0, []
    for step in STEPS:
        flow, entry, _ = options_flow()
        shown = await getattr(flow, f"async_step_{step}")(None)
        base_body = untouched_post(shown["data_schema"])
        for path, key, marker, value in list(leaves(shown["data_schema"])):
            if key == "after_save" or key in SKIP_TEXT:
                continue
            cur = base_body
            for p in path:
                cur = cur.get(p, {})
            alt = alternative(marker, value, cur.get(key))
            if alt is None:
                skipped.append(f"{step}.{key}")
                continue
            flow, entry, _ = options_flow()
            await getattr(flow, f"async_step_{step}")(None)
            body = untouched_post(shown["data_schema"])
            put(body, path, key, alt)
            body["after_save"] = "menu"
            res = await getattr(flow, f"async_step_{step}")(body)
            examined += 1
            if res.get("type") == "form":
                refused.append(f"{step}.{key}={alt!r}: {res.get('errors')}")
                continue
            opts = {} if PERTURB else dict(entry.options)
            c = HeatPumpOptimizerCoordinator(hass_with_states(), FakeEntry(data=dict(entry.data), options=opts))
            got = c.effective_config.get(key)
            same = got == alt or (isinstance(got, (int, float)) and isinstance(alt, (int, float))
                                  and math.isclose(float(got), float(alt), rel_tol=1e-9))
            if not same:
                lost.append(f"{step}.{key}: saved {alt!r} -> effective {got!r}")
    # the hot-water page's text field: the time frames reach the model's demand windows
    flow, entry, _ = options_flow()
    shown = await flow.async_step_hot_water(None)
    body = untouched_post(shown["data_schema"])
    def setw(d):
        for k, v in d.items():
            if isinstance(v, dict):
                setw(v)
        if const.CONF_DHW_WINDOWS in d or d is body:
            pass
    found = [p for p, k, m, v in leaves(shown["data_schema"]) if k == const.CONF_DHW_WINDOWS]
    if found:
        put(body, found[0], const.CONF_DHW_WINDOWS, "05:00-06:00")
        body["after_save"] = "menu"
        await flow.async_step_hot_water(body)
        opts = {} if PERTURB else dict(entry.options)
        c = HeatPumpOptimizerCoordinator(hass_with_states(), FakeEntry(data=dict(entry.data), options=opts))
        w = c._ctx._thermal_params.dhw_demand_windows
        examined += 1
        print(f"hot_water.dhw_windows '05:00-06:00' -> demand windows {w}")
        if not (len(w) == 1 and abs(w[0][0] - 5.0) < 1e-9 and abs(w[0][1] - 6.0) < 1e-9):
            lost.append(f"hot_water.dhw_windows -> {w}")
    for x in lost:
        print("LOST", x)
    for x in refused:
        print("REFUSED", x)
    print("SKIPPED (entity/text/no alternative):", len(skipped))
    print(f"RESULT examined={examined}")
    print(f"RESULT lost={len(lost)}")
    print(f"RESULT refused={len(refused)}")
    tail()

asyncio.run(main())
