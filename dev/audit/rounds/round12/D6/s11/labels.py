"""D6-s11: every flow-field label of translations/nb.json against the form that renders it.

Metric: a label is false when no form of its step renders its field, when '(valgfritt)'/'(valgfri)' names a
required field, or when a bracketed unit differs from the field selector's own unit_of_measurement.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/labels.py [--write]
Expected: RESULT unrendered/unit_wrong/optional_wrong as in REPORT.md, tolerance 0. Baseline 3b7bae2f. 4-CPU Linux.
Hooks config_flow.HeatPumpOptimizerConfigFlow/OptionsFlow step handlers. Perturbation: rename one schema key -> unrendered +1.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_lib  # thread pin, paths
sys.path.insert(0, "tools/audit")
import asyncio, inspect, json, logging, re
import text_ledger as L
from harness import FakeHass, FakeEntry
import voluptuous as vol
from heatpump_optimizer import config_flow as cf, const as c
logging.disable(logging.CRITICAL)
P = "custom_components/heatpump_optimizer/translations/nb.json"
NB = json.load(open(P))
CFGS = ({}, {"two_zone_mode": "on", "mixing_valve_mode": "smart_write", "buffer_tank_volume": 500.0, "dhw_enabled": True, "wood_furnace_enabled": True,
             "dhw_windows_by_day": True, "scenario_savings_enabled": True, "holiday_calendar_entity": "calendar.h", "price_source": "entity", "price_entity": "sensor.p"},
        {"price_source": "tibber", "tibber_token": "x"})


def walk(schema, out):
    for k, v in getattr(schema, "schema", {}).items():
        inner = getattr(v, "schema", None)
        if isinstance(inner, vol.Schema):
            walk(inner, out)
        name = str(getattr(k, "schema", k))
        conf = getattr(v, "config", None) or {}
        out.setdefault(name, []).append((isinstance(k, vol.Required), conf.get("unit_of_measurement") if isinstance(conf, dict) else None, v))


def flows():
    for cfg in CFGS:
        hass = FakeHass({})
        opt = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow)
        entry = FakeEntry(data=dict(cfg))
        try:
            opt.__init__()
        except TypeError:
            opt.__init__(entry)
        con = cf.HeatPumpOptimizerConfigFlow()
        con._data = dict(cfg)
        for kind, f in (("config", con), ("options", opt)):
            f.hass = hass
            for a in ("_config_entry", "config_entry"):
                try: setattr(f, a, entry)
                except Exception: pass
            yield kind, f, cfg


def rendered():
    from heatpump_optimizer import assistant_flow
    assistant_flow.ai_task_entity_ids = lambda hass: ["ai_task.a", "ai_task.b"]   # an install that has AI Task entities
    seen, errs = {}, {}
    for kind, f, cfg in flows():
        for step in NB[kind]["step"]:
            h = getattr(f, "async_step_" + step, None)
            if h is None:
                errs[(kind, step)] = "no handler"; continue
            try:
                r = asyncio.run(h(None)) if inspect.iscoroutinefunction(h) else h(None)
                walk(r.get("data_schema"), seen.setdefault((kind, step), {}))
            except Exception as e:
                errs[(kind, step)] = repr(e)[:100]
            if kind == "options":
                try: walk(cf._page_schema(step, dict(cfg), f.hass), seen.setdefault((kind, step), {}))
                except Exception: pass
    for step in ("device_prefill", "modbus_prefill"):          # each pre-fill row is the registry's own row
        k = ("config" if step == "device_prefill" else "options", step)
        for row in cf._OPTION_FIELDS:
            seen.setdefault(k, {}).setdefault(row.key, [(False, None, None)])
    for row in cf._OPTION_FIELDS:
        s = getattr(row, "step", None) or getattr(row, "page", None)
        seen.setdefault(("options", s), {}).setdefault(row.key, [(False, None, None)])
        if row.suggest:                                        # the assistant's review page renders the suggestible rows
            seen.setdefault(("options", "assistant"), {}).setdefault(row.key, [(False, None, None)])
    return seen, errs


def labels():
    for kind in ("config", "options"):
        for step, node in NB[kind]["step"].items():
            for src in [node, *node.get("sections", {}).values()]:
                for key, text in src.get("data", {}).items():
                    yield kind, step, key, text


def judge():
    seen, errs = rendered()
    out = {}
    for kind, step, key, text in labels():
        f = seen.get((kind, step), {}).get(key)
        if not f:
            out[(kind, step, key, text)] = "unrendered " + errs.get((kind, step), ""); continue
        units = {u for _r, u, _v in f if u}
        m = re.search(r"\((kW/°C|kWh/°C|kW|°C|K|min)[),]", text)
        if m and units and m.group(1) not in units and not (m.group(1) == "K" and "°C" in units):
            out[(kind, step, key, text)] = f"unit {units}"
        elif re.search(r"\((?:[^)]*, )?valgfri?t?\)|valgfritt\)", text) and any(r for r, _u, _v in f):
            out[(kind, step, key, text)] = "required"
        else:
            out[(kind, step, key, text)] = "ok"
    return out, errs


if __name__ == "__main__":
    out, errs = judge()
    for w in ("unrendered", "unit", "required", "ok"):
        print(f"RESULT {w}={sum(v.startswith(w) for v in out.values())} count")
    for k, v in out.items():
        if v != "ok": print("  ", *k[:3], "|", k[3], "|", v)
    print("handlers not driven:", errs)
    if "--write" in sys.argv:
        rows = {}
        for (kind, step, key, text), v in out.items():
            for s in L.sentences(text):
                h = L.hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
                if v != "ok" or h not in rows:
                    rows[h] = (h, "claim", "labels", "true" if v == "ok" else "false", "-" if v == "ok" else v)
        open(os.path.dirname(os.path.abspath(__file__)) + "/rows/lbl.tsv", "w").write("".join("\t".join(r) + "\n" for r in rows.values()))
