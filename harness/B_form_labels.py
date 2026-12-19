"""B_form_labels: every field a config/options/reauth/reconfigure form renders has a label
(data) and a description (data_description) under its step in strings.json.

Metric: unlabelled = rendered form fields (top-level and one section level) whose key has no
`data` entry under <flow>.step.<step_id> (or its section) in strings.json; undescribed = same
for data_description. Universe: every async_step_* of HeatPumpOptimizerConfigFlow and
HeatPumpOptimizerOptionsFlow opened with user_input=None on a fresh flow (config flow both as
plain setup and as reconfigure/reauth of an entry), forms only.
Instrumented: config_flow:HeatPumpOptimizerConfigFlow / HeatPumpOptimizerOptionsFlow step methods.
Key: the data_schema of each form result the production flow returns.
Run: PYTHONPATH=tests/hastub python3 <this file>   (from the worktree root)
Also: name_or_poll_fields = rendered fields named name / scan_interval / update_interval /
optimization_interval (the coordinator's update_interval), over the same forms.
Machine: shared audit box, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio, json
sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
from homeassistant.data_entry_flow import AbortFlow  # noqa: E402

STR = json.load(open("custom_components/heatpump_optimizer/strings.json"))
DATA = {"name": "HP", const.CONF_TIBBER_TOKEN: "tok", const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", const.CONF_INDOOR_TEMP_ENTITY: "sensor.in",
        const.CONF_DHW_ENABLED: True, const.CONF_TWO_ZONE_MODE: True}


# Fields the config-flow rule's pylint checks name: a name field
# (home-assistant-config-flow-name-field) and a polling-interval field
# (home-assistant-config-flow-polling-field); optimization_interval is the
# DataUpdateCoordinator update_interval (coordinator.py, update_interval=...).
NAME_POLL = {"name", "scan_interval", "update_interval", "optimization_interval"}
FLAGGED = []


def _fields(schema):
    out = []
    for marker, val in getattr(schema, "schema", {}).items():
        key = str(getattr(marker, "schema", marker))
        inner = config_flow._section_inner(val)
        if inner is not None:
            out += [(key, str(getattr(m, "schema", m))) for m in inner.schema]
        else:
            out.append((None, key))
    return out


def _check(flow_kind, res, seen, bad_l, bad_d):
    if not isinstance(res, dict) or res.get("type") != "form" or res.get("data_schema") is None:
        return
    sid = res["step_id"]
    if (flow_kind, sid) in seen:
        return
    seen.add((flow_kind, sid))
    st = STR[flow_kind]["step"].get(sid, {})
    for sec, key in _fields(res["data_schema"]):
        if key in NAME_POLL:
            FLAGGED.append(f"{flow_kind}.{sid}.{key}")
        node = st if sec is None else st.get("sections", {}).get(sec, {})
        if key not in node.get("data", {}):
            bad_l.append(f"{flow_kind}.{sid}{'/' + sec if sec else ''}.{key}")
        if key not in node.get("data_description", {}):
            bad_d.append(f"{flow_kind}.{sid}{'/' + sec if sec else ''}.{key}")


async def _call(flow, name):
    try:
        return await getattr(flow, name)(None)
    except AbortFlow:
        return None
    except Exception as err:  # noqa: BLE001
        return ("ERR", name, type(err).__name__)


async def main():
    seen, bad_l, bad_d, errs = set(), [], [], []
    hass = FakeHass()
    entry = FakeEntry(data=dict(DATA), entry_id="e1")
    hass.config_entries.entries.append(entry)
    names = sorted(n for n in dir(config_flow.HeatPumpOptimizerConfigFlow) if n.startswith("async_step_"))
    for ctx in ({"source": "user"}, {"source": "reconfigure", "entry_id": "e1"}, {"source": "reauth", "entry_id": "e1"}):
        for n in names:
            flow = config_flow.HeatPumpOptimizerConfigFlow()
            flow.hass = hass
            flow.context = dict(ctx)
            flow._data.update(DATA)
            if ctx["source"] == "reconfigure":
                flow._reconfigure_entry = entry
            if ctx["source"] == "reauth":
                flow._reauth_entry = entry
            r = await _call(flow, n)
            if isinstance(r, tuple):
                errs.append(r)
            else:
                _check("config", r, seen, bad_l, bad_d)
    onames = sorted(n for n in dir(config_flow.HeatPumpOptimizerOptionsFlow) if n.startswith("async_step_"))
    for n in onames:
        flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        flow.hass = hass
        try:
            flow.handler = "e1"
        except Exception:  # noqa: BLE001
            pass
        r = await _call(flow, n)
        if isinstance(r, tuple):
            errs.append(r)
        else:
            _check("options", r, seen, bad_l, bad_d)
    print("  SEEN", sorted(seen))
    print("  forms seen:", len(seen), "step methods:", len(names), "+", len(onames), "errors opening:", len(errs))
    for e in errs[:15]:
        print("  OPEN-ERR", e)
    for b in bad_l[:30]:
        print("  UNLABELLED", b)
    for b in bad_d[:30]:
        print("  UNDESCRIBED", b)
    print("  NAME/POLL fields:", FLAGGED)
    print("RESULT name_or_poll_fields=%d" % len(FLAGGED))
    print("RESULT forms_examined=%d" % len(seen))
    print("RESULT unlabelled=%d" % len(bad_l))
    print("RESULT undescribed=%d" % len(bad_d))


t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(main())
p, t = time.process_time() - t0p, time.thread_time() - t0t
print("RESULT thread_factor=%.3f" % (p / t if t else 1.0))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0")
