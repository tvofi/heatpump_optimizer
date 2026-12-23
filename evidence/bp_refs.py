"""bp_refs -- every reference the five shipped blueprints make, resolved against production.

Metric: unresolved = number of blueprint references (entity-id input defaults,
state attributes read, event types, event-data keys read as data.X, service
domain.service and each selectable value of its fields) that the integration
does not produce/accept, measured against: the entities async_setup_entry builds
on a real coordinator (main fuse + house meter + priced wood house, one solve),
their extra_state_attributes after an apply_manual_plan; notifier.EVENT_DATA
(and the keys Notifier.handle actually fires); the registered service schema.
Plus behaviour rows (each 1 = the blueprint does what its description says on
the real producer), printed as RESULT lines.
Command:  PYTHONPATH=tests/hastub python3 <path>/bp_refs.py [--perturb]
Expected: baseline RESULT references_checked=37 unresolved=0, ev_on_off_on=1,
          economy_set_mode=1, wood_daily_sends=1, notify_events_render=1,
          quiet_hours=1, wood_replan_attribute_changes=11, wood_followups_sent=1
          (closed-loop replans 06:00-15:00; the one follow-up is the 11:00 replan's
          new 17:45-18:00 window, which overlaps none before -- as documented);
          --perturb (WoodCheaperBinarySensor publishes lighting_begin for
          lighting_start, as a rename would) unresolved=1, wood_daily_sends=0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit box.
Instrumented: <platform>.async_setup_entry, sensor.PowerHeadroomSensor,
  sensor.CurrentPriceSensor, binary_sensor.WoodCheaperBinarySensor,
  services.SERVICE_SCHEMA_SET_MODE / handle_set_mode, notifier.EVENT_DATA / Notifier.handle.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, re, subprocess, sys, tempfile
from datetime import UTC, datetime, timedelta
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
TMP = tempfile.mkdtemp(prefix="bp_refs_")


def _jinja():
    try:
        import jinja2  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target",
                        os.path.join(TMP, "lib"), "jinja2"], check=True)
        sys.path.insert(0, os.path.join(TMP, "lib"))
    import jinja2
    return jinja2


import yaml  # noqa: E402
from harness import FakeEntry, FakeHass, FakeServiceCall, FakeState  # noqa: E402
from homeassistant.config_entries import ConfigEntryState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import binary_sensor, const, notifier, services  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PERTURB = "--perturb" in sys.argv
START = datetime(2026, 1, 15, 6, tzinfo=UTC)   # 06:00 UTC = the wood blueprint's send time
J = _jinja()
_NO = object()


def _round(value, precision=0, method="common", default=_NO):
    try:
        v = round(float(value), int(precision))
        return int(v) if int(precision) == 0 else v
    except (TypeError, ValueError):
        if default is not _NO:
            return default
        raise ValueError(f"round got invalid input {value!r}")


def _ts(v):
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, datetime):
        return v.timestamp()
    return datetime.fromisoformat(str(v)).timestamp()


ENV = J.Environment()
ENV.filters["round"] = _round
ENV.filters["timestamp_custom"] = lambda ts, fmt, local=True: datetime.fromtimestamp(ts, UTC).strftime(fmt)
ENV.filters["slugify"] = lambda s: re.sub(r"[^a-z0-9]+", "_", str(s).lower()).strip("_")


class _In(str):
    pass


class _L(yaml.SafeLoader):
    pass


_L.add_constructor("!input", lambda l, n: _In(l.construct_scalar(n)))
BPS = {p: yaml.load(open(f"blueprints/automation/{p}").read(), Loader=_L) for p in sorted(
    os.listdir("blueprints/automation")) if p.endswith(".yaml")}

if PERTURB:
    _orig_attrs = binary_sensor.WoodCheaperBinarySensor.extra_state_attributes.fget

    def _renamed(self):
        a = dict(_orig_attrs(self))
        a["lighting_begin"] = a.pop("lighting_start")
        return a
    mock.patch.object(binary_sensor.WoodCheaperBinarySensor, "extra_state_attributes",
                      property(_renamed)).start()

# ---------------------------------------------------------------- producer
CFG = {
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    const.CONF_MAIN_FUSE_A: 16, const.CONF_HOUSE_POWER_ENTITY: "sensor.house",
    const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt",
    const.CONF_EXTERNAL_HEAT_ENABLED: True, const.CONF_WOOD_TYPE: "birch",
    const.CONF_WOOD_PACKING: "packed", const.CONF_WOOD_PRICE_SEK_M3: 300.0,
    const.CONF_WOOD_FURNACE_EFFICIENCY: 75.0, const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vo",
}


async def produce():
    hass = FakeHass()
    for eid, v, u in (("sensor.indoor", "19.6", None), ("sensor.outdoor", "-8", None),
                      ("sensor.house", "2000", "W"), ("sensor.wt", "40", None), ("sensor.vo", "30", None)):
        hass.states.set(eid, FakeState(v, unit=u, last_updated=START - timedelta(minutes=1)))
    entry = FakeEntry(data=dict(CFG))
    c = HeatPumpOptimizerCoordinator(hass, entry)
    c._prices = [{"total": (2.5 if 7 <= h % 24 <= 20 else 0.3),
                  "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
                 for h in range(48)]
    c._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -8.0,
                            "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    c._solar_radiation_forecast = [0.0] * 48
    entry.runtime_data = c
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    services.async_register_services(hass)
    dt_util.freeze(START)
    await c._update_current_state()
    await c.async_run_optimization()
    c.data = c._build_data_dict()
    ents = {}
    for platform in integration.PLATFORM_LIST:
        mod = __import__(f"heatpump_optimizer.{platform}", fromlist=["_"])
        added = []
        await mod.async_setup_entry(hass, entry, added.extend)
        for e in added:
            e.hass = hass
            ents[e.entity_id] = e
    # The wood sensor's attribute across replans, 30 min apart, before any pin.
    wood = ents["binary_sensor.heat_pump_optimizer_wood_cheaper"]
    series = [(START, dict(wood.extra_state_attributes), wood.available)]
    for k in range(1, 19):
        t = START + timedelta(minutes=30 * k)
        # Closed loop: the room follows the previous plan's own prediction.
        nxt = [st for st in c.data["space_plan"]["forecast"] if st["t"] == t.isoformat()]
        if nxt:
            hass.states.set("sensor.indoor", FakeState(f"{nxt[0]['room']:.2f}", last_updated=t - timedelta(minutes=1)))
        for eid in ("sensor.outdoor", "sensor.house", "sensor.wt", "sensor.vo"):
            old = hass.states.get(eid)
            hass.states.set(eid, FakeState(old.state, unit=old.attributes.get("unit_of_measurement"),
                                           last_updated=t - timedelta(minutes=1)))
        dt_util.freeze(t)
        await c._update_current_state()
        await c.async_run_optimization()
        c.data = c._build_data_dict()
        series.append((START + timedelta(minutes=30 * k), dict(wood.extra_state_attributes), wood.available))
    WOOD_SERIES.extend(series)
    for eid in ("sensor.indoor", "sensor.outdoor", "sensor.house", "sensor.wt", "sensor.vo"):
        old = hass.states.get(eid)  # re-stamped: the clock goes back to START below
        hass.states.set(eid, FakeState(old.state, unit=old.attributes.get("unit_of_measurement"),
                                       last_updated=START - timedelta(minutes=1)))
    dt_util.freeze(START)
    await c._update_current_state()
    await c.async_run_optimization()
    c.data = c._build_data_dict()
    # A manual plan so manual_override carries its active shape.
    await hass.services.async_call(const.DOMAIN, "apply_manual_plan", {"space_slots": [{
        "start": (START + timedelta(hours=1)).isoformat(), "end": (START + timedelta(hours=2)).isoformat()}]})
    await c.async_run_optimization()
    c.data = c._build_data_dict()
    return hass, entry, c, ents


def attrs(e):
    try:
        return dict(e.extra_state_attributes or {})
    except AttributeError:
        return {}


WOOD_SERIES = []
hass, entry, coord, ENTS = asyncio.run(produce())
unresolved = []
rows = {}


def _leaves(node):
    if isinstance(node, dict):
        return [x for v in node.values() for x in _leaves(v)]
    if isinstance(node, list):
        return [x for v in node for x in _leaves(v)]
    return [str(node)]


CHECKED = []


def need(ok, what):
    CHECKED.append(what)
    if not ok:
        unresolved.append(what)


# ------------------------------------------- generic reference resolution
for name, bp in BPS.items():
    inputs = bp["blueprint"]["input"]
    for key, spec in inputs.items():
        dom = (((spec.get("selector") or {}).get("entity") or {}).get("domain"))
        if dom and spec.get("default"):
            need(spec["default"] in ENTS, f"{name}: entity {spec['default']}")
    text = "\n".join(_leaves({k: v for k, v in bp.items() if k != "blueprint"}))
    # attributes read through state_attr / attribute: triggers / to_state.attributes
    ent_inputs = {k: v.get("default") for k, v in inputs.items() if v.get("default") in ENTS}
    attrs_read = set(re.findall(r"state_attr\(\s*\w+\s*,\s*'(\w+)'", text))
    attrs_read |= set(re.findall(r"attributes\.get\('(\w+)'\)", text))
    attrs_read |= {t.get("attribute") for t in bp.get("trigger", []) if t.get("attribute")}
    for a in attrs_read:
        need(any(a in attrs(ENTS[eid]) for eid in ent_inputs.values()), f"{name}: attribute {a}")
    # event types and data keys
    evs = [t["event_type"] for t in bp.get("trigger", []) if t.get("platform") == "event"]
    for ev in evs:
        need(ev in notifier.EVENT_DATA, f"{name}: event {ev}")
    if evs:
        for opt in next(s for s in bp["action"] if "choose" in s)["choose"]:
            ev = re.search(r"event_type == '(\w+)'", " ".join(map(str, opt["conditions"]))).group(1)
            msg = "\n".join(_leaves(opt["sequence"]))
            for k in set(re.findall(r"data\.(\w+)", msg)):
                need(k in notifier.EVENT_DATA.get(ev, ()), f"{name}: {ev} data.{k}")
    # integration services and their selectable values
    for svc in re.findall(r"(heatpump_optimizer\.\w+)", text):
        d, s = svc.split(".")
        need(hass.services.has_service(d, s), f"{name}: service {svc}")
    for key, spec in inputs.items():
        opts = (((spec.get("selector") or {}).get("select") or {}).get("options"))
        if opts and "heatpump_optimizer.set_mode" in text:
            for o in opts:
                try:
                    services.SERVICE_SCHEMA_SET_MODE({"mode": o})
                except Exception:  # noqa: BLE001
                    need(False, f"{name}: set_mode mode={o!r}")
mo = attrs(ENTS["sensor.heat_pump_optimizer_plan_space_heating"]).get("manual_override")
need(isinstance(mo, dict) and "expires_at" in mo, "notify_on_manual_plan: manual_override.expires_at")
wood_attrs = WOOD_SERIES[0][1]
need(bool(wood_attrs.get("cheaper_windows")) and all(set(w) >= {"start", "end"} for w in wood_attrs.get("cheaper_windows") or [{}]),
     "notify_wood_cheaper_window: cheaper_windows[].start/end")

# ------------------------------------------------------------ behaviour rows
# EV: the headroom sensor is available and in kW, and the start/stop choose acts.
hr = ENTS["sensor.heat_pump_optimizer_cost_power_headroom"]
ev_bp = BPS["charge_ev_from_grid_headroom.yaml"]
start_kw = ev_bp["blueprint"]["input"]["start_above_kw"]["default"]
stop_kw = ev_bp["blueprint"]["input"]["stop_below_kw"]["default"]
series = []
for house_w in (2000, 9500, 2000):
    hass.states.set("sensor.house", FakeState(str(house_w), unit="W", last_updated=START))
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    series.append(hr.native_value if hr.available else None)
calls = []
prev = None
for v in series:  # numeric_state above/below fire on the crossing into the range
    fired = v is not None and ((v > start_kw and not (prev is not None and prev > start_kw))
                               or (v < stop_kw and not (prev is not None and prev < stop_kw)))
    if fired:
        calls.append("switch.turn_on" if v > stop_kw else "switch.turn_off")
    prev = v
print("EV headroom series (kW):", series, "unit", hr.native_unit_of_measurement, "->", calls)
rows["ev_on_off_on"] = int(calls == ["switch.turn_on", "switch.turn_off", "switch.turn_on"]
                           and hr.native_unit_of_measurement == "kW")

# Economy: the price sensor reports a number per kWh; set_mode through the schema
# changes the mode of every loaded entry and the payload shows it after the refresh.
price = ENTS["sensor.heat_pump_optimizer_cost_current_electricity_price"]
print("price sensor:", price.native_value, price.native_unit_of_measurement)
modes = []
_refreshes = []
_orig_rr = coord.async_request_refresh


async def _counting_refresh(*a, **k):
    _refreshes.append(1)
    return await _orig_rr(*a, **k)
coord.async_request_refresh = _counting_refresh
for m in ("economy", "auto", "comfort", "boost", "off"):
    asyncio.run(hass.services.async_call(const.DOMAIN, "set_mode", {"mode": m}))
    modes.append(coord._mode)
asyncio.run(hass.services.async_call(const.DOMAIN, "set_mode", {"mode": "economy"}))
coord.data = coord._build_data_dict()
print("modes after set_mode calls:", modes, "payload mode:", coord.data.get("mode"), "refresh requests:", len(_refreshes))
rows["economy_set_mode"] = int(modes == ["economy", "auto", "comfort", "boost", "off"]
                               and coord.data.get("mode") == "economy" and len(_refreshes) == 6
                               and isinstance(price.native_value, (int, float))
                               and str(price.native_unit_of_measurement).endswith("/kWh"))

# Wood: the daily trigger at send time on the real sensor state sends one message.
wb = BPS["notify_wood_cheaper_window.yaml"]
wood_attrs = WOOD_SERIES[0][1]
print("wood sensor:", ENTS["binary_sensor.heat_pump_optimizer_wood_cheaper"].available,
      {k: wood_attrs.get(k) for k in ("cheaper_windows", "lighting_start", "lighting_end")})
defaults = {k: v.get("default") for k, v in wb["blueprint"]["input"].items()}
defaults["notify_device"] = "dev1"
ctx = {"trigger": {"id": "daily"}}
g = {"state_attr": lambda eid, a: wood_attrs.get(a), "now": lambda: START,
     "as_timestamp": _ts, "device_attr": lambda d, a: "Pixel 8",
     "today_at": lambda hms: START.replace(hour=int(hms[:2]), minute=int(hms[3:5]))}
ENV.globals.update(g)


def r(t):
    return ENV.from_string(t).render(**ctx).strip() if isinstance(t, str) else t


for k, t in wb["variables"].items():
    ctx[k] = defaults[str(t)] if isinstance(t, _In) else r(t)
    if k == "windows":
        ctx[k] = wood_attrs.get("cheaper_windows") or []


def cond(c):
    if isinstance(c, str):
        return r(c) == "True"
    parts = (cond(x) for x in c["conditions"])
    return any(parts) if c["condition"] == "or" else all(parts)


sends = all(cond(c) for c in wb["condition"])
msg = r(defaults[str(wb["action"][0]["data"]["message"])]) if sends else None
print("wood daily send:", sends, "| action:", r(wb["action"][0]["action"]), "|", msg)
rows["wood_daily_sends"] = int(bool(sends and ctx["windows_text"] and ctx["lighting_start_text"]))


class _St:
    def __init__(self, a, avail):
        self.attributes = a
        self.state = "on" if avail else "unavailable"


followups = 0
changes = 0
for (t0, a0, v0), (t1, a1, v1) in zip(WOOD_SERIES, WOOD_SERIES[1:]):
    if a0.get("cheaper_windows") == a1.get("cheaper_windows"):
        continue
    changes += 1
    wood_attrs = a1
    ENV.globals.update(now=lambda _t=t1: _t)
    ctx = {"trigger": {"id": "replan", "from_state": _St(a0, v0), "to_state": _St(a1, v1)}}
    for k, t in wb["variables"].items():
        ctx[k] = defaults[str(t)] if isinstance(t, _In) else r(t)
        if k == "windows":
            ctx[k] = a1.get("cheaper_windows") or []
    if all(cond(c) for c in wb["condition"]):
        followups += 1
print("wood windows over replans:", [(t.strftime("%H:%M"), [w["start"][11:16] + "-" + w["end"][11:16]
      for w in a.get("cheaper_windows") or []]) for t, a, _ in WOOD_SERIES])
print("attribute changes:", changes, "follow-ups sent:", followups)
rows["wood_replan_attribute_changes"] = changes
rows["wood_followups_sent"] = followups

# Notifications: real events from Notifier.handle render, and quiet hours gate.
nb = BPS["notifications.yaml"]
fired = []
hass.bus.async_fire = lambda e, d: fired.append((e, d))
n = notifier.Notifier(hass, entry.entry_id, lambda co: co.close())
n._baseline = False
n.handle(coord.data)
_low = min((st["room_temp"] for st in coord.data["schedule"] if isinstance(st.get("room_temp"), (int, float))), default=None)
print("raw coldest planned room:", _low, "floor:", coord.data.get("min_temperature"))
print("events fired on the real payload:", fired)
ok = 0
for e, d in fired:
    opt = next(o for o in next(s for s in nb["action"] if "choose" in s)["choose"]
               if e in " ".join(map(str, o["conditions"])))
    try:
        out = " ".join(ENV.from_string(opt["sequence"][0]["data"]["message"]).render(data=d).split())
        print("  ", e, "->", out)
        ok += 1
    except Exception as err:  # noqa: BLE001
        print("  ", e, "-> render error", err)
rows["notify_events_render"] = int(ok == len(fired) and len(fired) >= 1)
qt = nb["variables"]["quiet"]
quiet = {}
for qs, qe, now_t in (("22:00:00", "07:00:00", "23:30:00"), ("22:00:00", "07:00:00", "06:59:59"),
                      ("22:00:00", "07:00:00", "07:00:00"), ("22:00:00", "07:00:00", "12:00:00"),
                      ("09:00:00", "17:00:00", "10:00:00"), ("09:00:00", "17:00:00", "18:00:00"),
                      ("22:00:00", "22:00:00", "23:00:00")):
    quiet[(qs, qe, now_t)] = ENV.from_string(qt).render(quiet_start=qs, quiet_end=qe, now_time=now_t).strip()
print("quiet:", quiet)
rows["quiet_hours"] = int(list(quiet.values()) == ["True", "True", "False", "False", "True", "False", "False"])
dt_util.freeze(None)

print("unresolved:", unresolved)
print(f"RESULT references_checked={len(CHECKED)}")
print(f"RESULT unresolved={len(unresolved)}")
for k, v in rows.items():
    print(f"RESULT {k}={v}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
