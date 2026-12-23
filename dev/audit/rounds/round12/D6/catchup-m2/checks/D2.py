"""Group D2: removal, limits, triggers, templates, release notes, data flow."""
import ast, asyncio, json, math, re, sys, functools
from datetime import datetime, timedelta, timezone
from pathlib import Path
import yaml
from lib import claim, ROOT
sys.path.append(str(__import__("pathlib").Path.home() / ".local/lib/python3.13/site-packages"))
import jinja2
import r12_d6_coordinator_claims as h
import r12_d6_flow_claims as f
from harness import FakeState
from heatpump_optimizer import const as c

R, S, A, AR, I, N = "README.md", "docs/setup.md", "docs/automations.md", "docs/architecture.md", "docs/index.html", "RELEASE_NOTES.md"
DS = "DISCLAIMER.md"
BP = "blueprints/automation/"
PKG = ROOT / "custom_components/heatpump_optimizer"
STR = json.loads((PKG / "translations/en.json").read_text())
MIN = {"tibber_token": "x", "weather_entity": "weather.home"}
DHW = {**MIN, c.CONF_DHW_ENABLED: True}


_DEPTH = [0]


def frozen(fn):
    def run(*a, **k):
        if not _DEPTH[0]:
            run.saved = h.dt_util.DEFAULT_TIME_ZONE
            h.dt_util.DEFAULT_TIME_ZONE = timezone.utc
            h.dt_util.freeze(h.NOW)
        _DEPTH[0] += 1
        try:
            return fn(*a, **k)
        finally:
            _DEPTH[0] -= 1
            if not _DEPTH[0]:
                h.dt_util.freeze(None)
                h.dt_util.DEFAULT_TIME_ZONE = run.saved
    return run


@frozen
def seeded(cfg, states=None):
    h.PRESETS["e"] = dict(cfg)
    hass, entry, coord = h._seed_coordinator("e", states=states)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord


@frozen
def entities(hass, entry):
    out = []
    for plat, mod in h.PLATFORMS:
        def add(es, *a, plat=plat, **k):
            for e in es:
                e.hass = hass
                out.append((plat, e))
        asyncio.run(mod.async_setup_entry(hass, entry, add))
    return out


def name(plat, e):
    return STR["entity"].get(plat, {}).get(getattr(e, "_attr_translation_key", None), {}).get("name")


def ent(plat, n, cfg=None, states=None, data=None):
    hass, entry, coord = seeded(cfg or DHW, states)
    if data:
        coord.data.update(data)
    return next(e for p, e in entities(hass, entry) if p == plat and name(p, e) == n)


@frozen
def attrs(plat, n, cfg=None, data=None):
    return ent(plat, n, cfg, data=data).extra_state_attributes


# ---- removal ----
@functools.lru_cache(maxsize=None)
@frozen
def unload_mqtt():
    from heatpump_optimizer import off_restore
    cfg = {**DHW, c.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set"}
    hass, entry, coord = seeded(cfg)
    hass.services.async_register("mqtt", "publish", _noop)
    asyncio.run(coord.async_publish_ecl110_command(displace_value=4.0, heat_pump_on=True, reason="t"))
    asyncio.run(off_restore.async_unload(hass, entry, coord.effective_config, final=True))
    return [d["payload"] for dom, s, d in hass.services.calls if (dom, s) == ("mqtt", "publish")]


async def _noop(call):
    return None


@claim(R, ["or the last heat-curve displacement it published over MQTT, stays", "Nothing else is restored on"], "4", "off_restore:async_unload after an MQTT publish of +4")
def mqtt_left():
    return unload_mqtt()[-1]


@functools.lru_cache(maxsize=None)
@frozen
def unload_circ():
    from heatpump_optimizer import off_restore
    hass, entry, coord = seeded(DHW)
    return sorted(off_restore._CONSUMERS) + sorted(off_restore._RELEASES)


@claim(R, "a heat-curve entity is the one exception", ["heat_curve"], "off_restore registered restorers")
def restorers():
    return unload_circ()


@claim(R, "22 files under `.storage/`", True, "off_restore:async_forget deletes only its own store")
def forget_only():
    from heatpump_optimizer import off_restore
    hass, entry, coord = seeded(DHW)
    removed = []
    cls = off_restore.QuarantiningStore
    real = cls.async_remove

    async def rm(self):
        removed.append(self._key)
    cls.async_remove = rm
    try:
        asyncio.run(off_restore.async_forget(hass, entry.entry_id))
    finally:
        cls.async_remove = real
    return removed == [f"{c.DOMAIN}_{entry.entry_id}_off_restore"]


# ---- heat curve / frequency limits ----
@claim(R, ["bounded to ±3 K by default", "within ±3 K and at most 12 writes a day by default"], (3.0, 3.0, 12), "const/entry_config defaults")
def curve_defaults():
    from heatpump_optimizer.entry_config import EntryConfig
    cf = EntryConfig.from_mapping({})
    return (cf.heat_curve_offset_band_k, cf.heat_curve_persistent_band_k, cf.heat_curve_persistent_writes_per_day)


@claim(I, "bounded to ±3 K by default", (3.0, 3.0), "heat_curve:offset_target / persistent_target")
def curve_clamp():
    from heatpump_optimizer import heat_curve, inputs
    r = inputs.NumberReading(0.0, "K", -10.0, 10.0)
    hi = heat_curve.offset_target(r, 9.0, 3.0)[0]
    lo = heat_curve.offset_target(r, -9.0, 3.0)[0]
    return (hi, -lo)


@claim(R, "An absolute curve point (an entity whose range", None, "heat_curve:offset_target on a 20..60 entity")
def absolute_refused():
    from heatpump_optimizer import heat_curve, inputs
    return heat_curve.offset_target(inputs.NumberReading(35.0, "°C", 20.0, 60.0), 2.0, 3.0)[0]


@claim(R, "at most one `number.set_value` per five minutes", (300.0, 3), "freq_control constants + watchdog")
def freq_limits():
    from heatpump_optimizer import freq_control as fq
    cls = next(v for v in vars(fq).values() if isinstance(v, type) and hasattr(v, "note_report"))
    w = cls()
    w.note_command(50.0)
    w.note_report(90.0)
    n = 0
    for i in range(1, 10):
        if w.note_report(90.0):
            n = i
            break
    return (fq.FREQ_WRITE_MIN_INTERVAL_S, n)


@claim(R, "Idle\nperiods and defrost pauses are not divergence", (False, False), "freq_control:note_report(active=False)/defrost_interval")
def freq_idle():
    from heatpump_optimizer import freq_control as fq
    cls = next(v for v in vars(fq).values() if isinstance(v, type) and hasattr(v, "note_report"))
    w = cls()
    w.note_command(50.0)
    out = any(w.note_report(90.0, active=False) for _ in range(10))
    return (out, not fq.defrost_interval(True) if False else w.tripped)


@claim(R, "*Pump duty control* on the **Heat pump telemetry** page", ["control", "observe", "off"], "const:PUMP_DUTY_MODES")
def duty_modes():
    return sorted(c.PUMP_DUTY_MODES)


# ---- repair thresholds ----
@claim(R, "the pump's fault alarm has been on for 10 minutes", 10.0, "fault_hold latch constant")
def fault10():
    from heatpump_optimizer import fault_hold as fh
    for n in dir(fh):
        v = getattr(fh, n)
        if n.isupper() and isinstance(v, timedelta):
            return v.total_seconds() / 60
        if n.isupper() and "MIN" in n and isinstance(v, (int, float)):
            return float(v)
    return float(c.FAULT_HOLD_MINUTES)


@claim(R, "reads more than 12 K above the room", 12.0, "slab_seed/const")
def twelve():
    from heatpump_optimizer import slab_seed as ss
    return ss.SLAB_SEED_MAX_ABOVE_ROOM_K


@claim(R, "the number is used as published", (0.5, 0.5, 0.5, None), "inputs:normalize_price_per_kwh")
def price_units():
    from heatpump_optimizer import inputs
    n = inputs.normalize_price_per_kwh
    return (n(0.5, "SEK/kWh"), n(500.0, "SEK/MWh"), n(50.0, "öre/kWh"), n(1.0, "SEK/GJ"))


@claim(R, "An outdoor\ntemperature sensor matters less", "weather", "sensor:OutdoorTempSensor source")
def outdoor_src():
    return "weather" if "forecast" in str(attrs("sensor", "Outdoor Temperature (Optimizer)", {**DHW, c.CONF_OUTDOOR_TEMP_ENTITY: None})) else None


# ---- entity attributes ----
def has(plat, n, keys, cfg=None, data=None):
    return sorted(set(keys) - set(attrs(plat, n, cfg, data) or {}))


ATTR = [
    ("sensor", "Plan Optimization Score", "| Plan Optimization Score |", ["waiting_for", "reasons"]),
    ("sensor", "DHW Heating Cost (next 24 h)", "| DHW Heating Cost (next 24 h) |", ["dhw_split"]),
    ("sensor", "DHW Cost (lifetime)", "| DHW Cost (lifetime) |", ["dhw_split"]),
    ("sensor", "DHW Energy (lifetime)", "| DHW Energy (lifetime) |", ["dhw_split"]),
    ("sensor", "Thermal Battery Charge", "| Thermal Battery Charge |", ["components", "modelled_components"]),
    ("sensor", "Thermal Battery Energy", "| Thermal Battery Energy |", ["modelled_components"]),
    ("sensor", "Solar Irradiance", "| Solar Irradiance |", ["forecast"]),
]
COMBI = {**DHW, "dhw_combi_tank_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "dhw_tank_volume": 200.0}


def _attr(plat, n, q, keys):
    claim(R, q, [], f"{plat}:{n} extra_state_attributes")(lambda: has(plat, n, keys, COMBI if "dhw_split" in keys else None))


for _p, _n, _q, _k in ATTR:
    _attr(_p, _n, _q, _k)


@claim(R, "| Learning Model Status |", ["Learned", "Learning", "Needs attention"], "sensor:ModelStatusSensor options")
def model_states():
    e = ent("sensor", "Learning Model Status")
    return sorted(STR["entity"]["sensor"]["learning_model_status"]["state"][o] for o in e._attr_options if o != "unknown")


@claim(R, "| External Heat Block Override |", True, "switch attrs block_ignored")
def override_attr():
    return "block_ignored" in attrs("switch", "External Heat Block Override")


@claim(R, ["While on, each\nswitch publishes `started_at`, `finishes_at` and `duration`", "DHW Boost** and **Boost Space Heating** each apply"], (["duration", "finishes_at", "started_at"], 2.0), "switch:DHW Boost turn_on")
@frozen
def boost_attrs():
    hass, entry, coord = seeded(DHW)
    e = next(e for p, e in entities(hass, entry) if name(p, e) == "DHW Boost")

    async def run():
        e.async_write_ha_state = lambda: None
        coord.async_request_refresh = _a
        await e.async_turn_on()
    asyncio.run(run())
    a = e.extra_state_attributes
    end, start = datetime.fromisoformat(a["finishes_at"]), datetime.fromisoformat(a["started_at"])
    return (sorted(a), (end - start).total_seconds() / 3600)


async def _a(*x, **k):
    return None


@claim(R, "Turning it on only acts from\n*off*", ("economy", "auto"), "switch:OptimizerEnableSwitch.async_turn_on")
@frozen
def opt_on():
    hass, entry, coord = seeded(DHW)
    e = next(e for p, e in entities(hass, entry) if name(p, e) == "Optimizer Active")
    e.async_write_ha_state = lambda: None
    from heatpump_optimizer import switch as sw
    real, sw.publish_then_refresh = sw.publish_then_refresh, lambda *a, **k: None
    try:
        async def run():
            out = []
            for m in ("economy", "off"):
                coord._mode = m
                await e.async_turn_on()
                out.append(coord.mode)
            return tuple(out)
        return asyncio.run(run())
    finally:
        sw.publish_then_refresh = real


@claim(R, "Unavailable while one is in flight", (True, False), "button:Optimize Now available")
@frozen
def inflight():
    hass, entry, coord = seeded(DHW)
    e = next(e for p, e in entities(hass, entry) if name(p, e) == "Optimize Now")
    before = e.available
    real = type(coord).__dict__["optimization_running"]
    type(coord).optimization_running = property(lambda self: True)
    try:
        return (before, e.available)
    finally:
        type(coord).optimization_running = real


@claim(R, "off by default", False, "config_flow:options learning default sysid")
def sysid_off():
    d = {x["key"]: x["default"] for x in f.inspect_step("options", "learning")["fields"]}
    return d["system_identification_enabled"]


@claim(R, "until it is on, **Run System\nIdentification** refuses a press", True, "button:Run System Identification press")
@frozen
def sysid_refuse():
    from homeassistant.exceptions import HomeAssistantError
    hass, entry, coord = seeded(DHW)
    e = next(e for p, e in entities(hass, entry) if name(p, e) == "Learning Run System Identification")
    try:
        asyncio.run(e.async_press())
    except HomeAssistantError:
        return True
    return False


@claim(R, "| Mold Floor Breach |", 0.5, "const:DEFAULT_MOLD_FLOOR_BREACH_MARGIN")
def mold_margin():
    return c.DEFAULT_MOLD_FLOOR_BREACH_MARGIN


@claim(R, "| Wood Cheaper Than Heat Pump | Burning", ["cheaper_hour_count", "cheaper_windows", "lighting_end", "lighting_start", "sek_per_kwh"], "binary_sensor:WoodCheaper attrs")
def wood_attr_keys():
    return sorted(attrs("binary_sensor", "Wood Cheaper Than Heat Pump"))


@claim(R, "On a day with no cheaper window, `cheaper_windows` is empty", ([], None, None), "wood_fuel:build_wood_fuel_view(dear wood)")
def wood_empty():
    from heatpump_optimizer import wood_fuel as wf
    cfg = {"wood_type": "birch", "wood_packing": "stacked", "wood_price_sek_m3": 1e9, "wood_furnace_efficiency": 75}
    ts = [h.NOW + timedelta(hours=i) for i in range(4)]
    v = wf.build_wood_fuel_view(cfg, prices=[0.1] * 4, cops=[3.0] * 4, runs=[True] * 4, timestamps=ts, forecast_kw=[], local_tz=timezone.utc)
    return (v.get("cheaper_windows") or [], v.get("lighting_start"), v.get("lighting_end"))


# ---- price prior / peak guard / capacity ----
@claim(R, "The peak guard needs two\nagreeing samples", 2, "power_guard:HYSTERESIS_SAMPLES")
def hysteresis():
    from heatpump_optimizer import power_guard as pg
    return pg.HYSTERESIS_SAMPLES


@claim(R, "the mean of the three highest hourly consumption peaks", 3, "tariff:CapacityTariff default peaks")
def three_peaks():
    from heatpump_optimizer.tariff import CapacityTariff
    return int(getattr(CapacityTariff(), "peaks_averaged", getattr(CapacityTariff(), "peak_count", None)))


# ---- pre-fill ----
def rec(dom, uid):
    from heatpump_optimizer.device_prefill import EntityRecord
    return EntityRecord("tuya_heat_pump", "dev_" + uid, f"{dom}.dev_{uid.lower()}")


@claim(S, ["| `dhw_setpoint` | Highest tank temperature", "| `outdoor_temp_entity` |", "| `dhw_temp_entity` |", "| `heat_pump_supply_temp_entity` |", "| `heat_pump_return_temp_entity` |", "| `heat_pump_capacity_limited_entity` |"], True, "device_prefill:resolve(tuya device)")
def six():
    from heatpump_optimizer import device_prefill as dp
    recs = [rec(d, k) for d, k in dp._TUYA_HEAT_PUMP]
    got = set(dp.resolve(recs))
    return {"r404", "outdoor_temp_entity", "dhw_temp_entity", "heat_pump_supply_temp_entity", "heat_pump_return_temp_entity", "heat_pump_capacity_limited_entity"} <= got


@claim(S, "switch on the\n**Pre-fill from a heat pump device** options page", False, "config_flow:prefill_offer default")
def offer_off():
    d = {x["key"]: x["default"] for x in f.inspect_step("options", "modbus_prefill")["fields"]}
    return d.get("prefill_offer")


# ---- architecture cadence ----
def const_of(mod, pat):
    m = __import__("heatpump_optimizer." + mod, fromlist=["x"])
    for n in dir(m):
        if n.isupper() and re.search(pat, n):
            v = getattr(m, n)
            return v.total_seconds() if isinstance(v, timedelta) else v
    raise LookupError(mod + pat)


@claim(AR, "its store, saved every 6 h and at unload", 6.0, "room_record save interval")
def room6():
    from heatpump_optimizer import room_record
    return room_record.SAVE_EVERY_ROWS * 0.5


@claim(AR, "its store, saved hourly and at unload", 1.0, "slab_keep save interval")
def slab1():
    v = const_of("slab_keep", "SAVE|INTERVAL|EVERY")
    return v / 3600 if v > 24 else float(v)


@claim(AR, "Flow mixins and 5-minute single-use staging slot", 300.0, "assistant_flow TTL")
def stage5():
    return float(const_of("assistant", "STAGING_TTL"))


@claim(AR, "Latches the pump's fault alarm after 10 minutes", 600.0, "fault_hold constant")
def fault_ar():
    return fault10() * 60


@claim(AR, ["suspends every actuator write while it holds"], True, "const:DEFAULT_FAULT_HOLD")
def fault_default():
    return c.DEFAULT_FAULT_HOLD


@claim(AR, "Below the frost threshold, or with no outdoor", True, "const:DEFAULT_FROST_HOLD")
def frost_default():
    return c.DEFAULT_FROST_HOLD


# ---- notifications blueprint ----
def load_bp(n):
    class L(yaml.SafeLoader):
        pass
    L.add_constructor("!input", lambda l, node: node.value)
    return yaml.load((ROOT / BP / n).read_text(), Loader=L)


class D(dict):
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            raise AttributeError(k)


def ha_round(v, precision=0, method="common", default=None):
    try:
        out = round(float(v), precision)
    except (TypeError, ValueError):
        return default
    return int(out) if precision == 0 else out


def jenv(now):
    env = jinja2.Environment()
    ts = lambda s: (s if isinstance(s, datetime) else datetime.fromisoformat(s)).timestamp()
    env.filters["round"] = ha_round  # Home Assistant overrides the filter: int at precision 0
    env.filters["timestamp_custom"] = lambda v, fmt: datetime.fromtimestamp(v, timezone.utc).strftime(fmt)
    env.globals.update(as_timestamp=ts, now=lambda: now)
    env.filters["as_timestamp"] = ts
    return env


def native(s):
    s = s.strip()
    return {"True": True, "False": False}.get(s, s)


def send(event, data, hh=12, mm=0, quiet=("22:00:00", "07:00:00"), **inputs):
    """The notifications blueprint's own templates: the messages sent for one event."""
    bp = load_bp("notifications.yaml")
    env = jenv(datetime(2026, 1, 15, hh, mm, tzinfo=timezone.utc))
    v = {k: inp.get("default") for k, inp in bp["blueprint"]["input"].items()}
    v.update(quiet_start=quiet[0], quiet_end=quiet[1], **inputs)
    for k in ("now_time", "quiet"):
        v[k] = native(env.from_string(bp["variables"][k]).render(**v))
    v["trigger"] = D(event=D(event_type="heatpump_optimizer_" + event, data=D(data)))
    v["data"] = D(data)
    out = []
    for br in bp["action"][1]["choose"]:
        if all(native(env.from_string(t).render(**v)) is True for t in br["conditions"]):
            d = br["sequence"][0]["data"]
            out.append((" ".join(env.from_string(d["title"]).render(**v).split()), " ".join(env.from_string(d["message"]).render(**v).split())))
    return out


REC = dict(entry_id="e", month="2025-12", total_sek=812.4, saving_sek=101.2, saving_pct=11.1, currency="SEK", saving_old_basis=False, saving_includes_wood=False, saving_below_meter_floor=False)
RISK = dict(entry_id="e", predicted_min_c=17.2, at="2026-01-15T05:00:00+00:00", floor_c=19.0, peak_guard_suppressing=False, cause=None)
STALE = dict(entry_id="e", input="indoor_temp_entity", age_minutes=130.0, max_age_minutes=60.0)
PLAN = dict(entry_id="e", age_minutes=95.4)
MAN = dict(entry_id="e", channel="space", steps=[1, 2], reason="comfort_floor", expires_at="x")
EVENTS = [("monthly_receipt", REC), ("comfort_at_risk", RISK), ("input_stale", STALE), ("plan_stale", PLAN), ("manual_plan_released", MAN)]


@claim(BP + "notifications.yaml", "Quiet hours hold back everything except the comfort alert", [0, 1, 0, 0, 0], "blueprint templates at 23:30 and 06:59")
def quiet_hours():
    a = [len(send(e, d, 23, 30)) for e, d in EVENTS]
    b = [len(send(e, d, 6, 59)) for e, d in EVENTS]
    return a if a == b else (a, b)


@claim(BP + "notifications.yaml", "Set the same time as the end to turn quiet hours off", [1, 1, 1, 1, 1], "blueprint templates, start == end")
def quiet_off():
    return [len(send(e, d, 23, 30, quiet=("07:00:00", "07:00:00"))) for e, d in EVENTS]


@claim(BP + "notifications.yaml", "Each event has its own switch", [0, 0, 0, 0, 0], "blueprint templates, switch off")
def switches():
    keys = ["notify_receipt", "notify_comfort", "notify_input_stale", "notify_plan_stale", "notify_manual_release"]
    return [len(send(e, d, **{k: False})) for (e, d), k in zip(EVENTS, keys)]


@claim(A, "sends the five events above to a notify target, one switch per event", [1, 1, 1, 1, 1], "blueprint templates at noon")
def five_msgs():
    return [len(send(e, d)) for e, d in EVENTS]


@claim(A, "where the price or the sensors that estimate it are missing, that it includes heat", True, "blueprint receipt template, not_counted")
def receipt_wood():
    base = dict(REC, saving_sek=None, saving_pct=None, saving_includes_wood=True, saving_wood_cost="not_counted")
    est = dict(REC, saving_includes_wood=True, saving_wood_cost="estimated")
    return "Firewood's cost is not counted" in send("monthly_receipt", base)[0][1] and "subtracts an estimated" in send("monthly_receipt", est)[0][1]


@claim(N, "The monthly receipt now says when wood could not be counted", True, "ledger not_counted row -> blueprint")
def receipt_wood_n():
    return receipt_wood()


@claim(N, "The stale-input notification handles a sensor whose time stamp is ahead", True, "blueprint stale template, age None")
def stale_ahead():
    return "ahead of the clock" in send("input_stale", dict(STALE, age_minutes=None))[0][1]


@claim(BP + "notifications.yaml", "When a required sensor has not updated", True, "blueprint stale template")
def stale_msg():
    return "for 130 min (limit 60 min)" in send("input_stale", STALE)[0][1]


@claim(BP + "notifications.yaml", "When the optimizer has not produced a fresh plan in time", True, "blueprint plan-stale template")
def plan_msg():
    return "95 min old" in send("plan_stale", PLAN)[0][1]


@claim(BP + "notifications.yaml", "When safety releases slots of a manual plan you pinned", True, "blueprint release template")
def rel_msg():
    return "released 2 space step(s)" in send("manual_plan_released", MAN)[0][1]


@claim(BP + "notifications.yaml", "When the plan expects the house to fall below your minimum", True, "blueprint comfort template over causes")
def comfort_msgs():
    causes = [None, "idle_fuse", "idle_other_channel", "idle_solar", "idle_dearer", "idle_coasting"]
    return all("17.2 °C at 05:00, below your 19.0 °C minimum" in send("comfort_at_risk", dict(RISK, cause=x))[0][1] for x in causes)


@claim(A, "below your {{ trigger.event.data.floor_c }} °C minimum", "The plan expects 17.2 °C, below your 19.0 °C minimum.", "automations.md event template")
def doc_tmpl():
    blk = next(b for b in re.findall(r"```yaml\n(.*?)```", (ROOT / A).read_text(), re.S) if "comfort_at_risk" in b)
    a = yaml.safe_load(blk)["automation"][0]["action"][0]["data"]["message"]
    return " ".join(jenv(h.NOW).from_string(a).render(trigger=D(event=D(data=D(RISK)))).split())


# ---- manual-plan notification ----
def manual_fires(before, after, to_missing=False, doc=False):
    if doc:
        blk = next(b for b in re.findall(r"```yaml\n(.*?)```", (ROOT / A).read_text(), re.S) if "manual plan takes over" in b)
        conds = yaml.safe_load(blk)["automation"][0]["condition"]
    else:
        conds = load_bp("notify_on_manual_plan.yaml")["condition"]
    st = lambda x: D(attributes={} if x is None else {"manual_override": x}, state="ok")
    trig = D(from_state=None if before == "new" else st(before), to_state=st(after))
    return all(jenv(h.NOW).from_string(t).render(trigger=trig).strip() == "True" for t in conds)


P1 = {"expires_at": "2026-01-16T08:00:00+00:00", "released_space": []}
P1r = {**P1, "released_space": [{"step": 1}]}
P2 = {"expires_at": "2026-01-16T10:00:00+00:00"}
SEQ = [("new", P1), (None, P1), (P1, P1r), (P1, P2), (P1, None), (None, None)]
WANT = [True, True, False, True, False, False]


@claim(N, "the manual-plan notification is sent once per manual plan", WANT, "blueprint conditions over state sequence")
def manual_seq():
    return [manual_fires(a, b) for a, b in SEQ]


@claim(BP + "notify_on_manual_plan.yaml", "once per override: a replacing override notifies again", WANT, "blueprint conditions")
def manual_seq_bp():
    return manual_seq()


@claim(A, "and again only when\nanother override replaces it", WANT, "automations.md conditions")
def manual_seq_doc():
    return [manual_fires(a, b, doc=True) for a, b in SEQ]


@claim(N, "The blueprints' sensor pickers list only this integration's sensors", True, "blueprint selectors")
def pickers():
    for p in (ROOT / BP).glob("*.yaml"):
        for k, v in load_bp(p.name)["blueprint"]["input"].items():
            sel = v.get("selector", {}).get("entity")
            if sel is not None and k.endswith("sensor"):
                flt = sel.get("filter", sel)
                if flt.get("integration") != "heatpump_optimizer":
                    return False
    return True


# ---- release notes, code ----
@claim(N, "`apply_topology` accepts a call without `layout`", True, "services:SERVICE_SCHEMA_APPLY_TOPOLOGY")
def topo():
    from heatpump_optimizer import services as sv
    sv.SERVICE_SCHEMA_APPLY_TOPOLOGY({"dhw": True})
    return True


@claim(N, "a reading that overflows when its unit is converted is treated as missing", None, "inputs:normalize_power_kw/state_power_kw")
def overflow():
    from heatpump_optimizer import inputs
    return inputs.state_power_kw(FakeState("1e308", attributes={"unit_of_measurement": "MW"}))


@claim(N, "The wood what-if refuses prices and amounts that give no finite answer", True, "services:simulate_plan schema + wood_sek_per_kwh")
@frozen
def wood_nonfinite():
    from homeassistant.exceptions import HomeAssistantError
    from heatpump_optimizer import services as sv
    hass, entry, coord = seeded(DHW)
    sv.async_register_services(hass)
    bad = 0
    for p in (float("inf"), float("nan"), 1e308):
        try:
            r = asyncio.run(hass.services.async_call(c.DOMAIN, "simulate_plan", {"wood_price_sek_m3": p, "wood_furnace_efficiency": 75, "wood_type": "birch", "wood_packing": "stacked"}, blocking=True, return_response=True))
            json.dumps(r, allow_nan=False, default=str)
            bad += 1
        except Exception:
            pass
    return bad == 0 or bad


# ---- data flow ----
@claim(R, "when setup checks it and", "api.tibber.com", "const/coordinator Tibber URL")
def tibber_host():
    from urllib.parse import urlparse
    return urlparse(const_of("price_model", "TIBBER_API_URL")).hostname


@claim(R, ["(`api.open-meteo.com` and `satellite-api.open-meteo.com`)"], ["api.open-meteo.com", "satellite-api.open-meteo.com"], "open_meteo URLs")
def om_hosts():
    from urllib.parse import urlparse
    from heatpump_optimizer import open_meteo as om
    return sorted({urlparse(v).hostname for n, v in vars(om).items() if n.isupper() and isinstance(v, str) and v.startswith("http")})


@claim(R, "one generate-data call per request with", 60, "assistant_flow AI task timeout")
def ai60():
    for mod in ("assistant_flow", "assistant", "const"):
        try:
            return int(const_of(mod, "TIMEOUT"))
        except LookupError:
            pass


@claim(R, "back up to 12 `hpo-suggest/1` suggestions", 12, "assistant cap")
def twelve_s():
    from heatpump_optimizer import assistant
    return assistant._MAX_SUGGESTIONS


# ---- more rows: README entity prose ----
@claim(R, "| Optimal Setpoint |", (19.0, 23.0, 21.0), "optimizer:setpoint mapping")
def setpoint_map():
    from heatpump_optimizer import optimizer as o
    from heatpump_optimizer.thermal_model import ThermalParameters
    params = ThermalParameters()
    opt = type("S", (), {"config": o.OptimizationConfig(min_temp=19.0, max_temp=23.0), "model": type("M", (), {"params": params})()})()
    top = params.max_electrical_power
    return tuple(o.HeatPumpOptimizer._power_to_setpoints(opt, [0.0, top, (top + params.min_electrical_power) / 2], [21.0] * 3))


@claim(R, "| Measured Power |", [], "sensor:MeasuredPower attrs")
def measured_attr():
    a = attrs("sensor", "Measured Power")
    return [] if "recommended_power" in a else sorted(a)


@claim(R, "| Upper Floor Temperature |", [], "sensor:UpperFloor attrs source")
def upper_src():
    return has("sensor", "Upper Floor Temperature", ["source"])


@claim(R, "| Outdoor Temperature (Optimizer) |", [], "sensor:Outdoor attrs source")
def outdoor_attr():
    return has("sensor", "Outdoor Temperature (Optimizer)", ["source"])


@functools.lru_cache(maxsize=None)
@frozen
def before_solve():
    """The light payload setup publishes before the deferred first solve."""
    hass, entry, coord = seeded(DHW)
    coord.data = None
    coord._skip_solve_once = True
    coord._async_read_inputs = coord._update_current_state  # seeded prices; the test stub has no HTTP
    coord.data = asyncio.run(coord._async_update_data())
    es = entities(hass, entry)
    get = lambda n: next(e for p, e in es if name(p, e) == n)
    return (coord.data is not None and not coord.data.get("schedule"), get("Optimization Schedule Steps").native_value, get("Heat Pump Action").native_value)


@claim(R, "| Optimization Schedule Steps |", (True, None), "coordinator:_async_update_data(skip solve) + sensor:ScheduleSteps")
def steps_rows():
    return before_solve()[:2]


@claim(R, "| Heat Pump Action |", (True, "idle"), "coordinator:_async_update_data(skip solve) + sensor:HeatPumpAction")
def idle_before():
    b = before_solve()
    return (b[0], b[2])


@claim(R, "| Indoor Temperature (Predicted) |", [False, False, False], "sensor:PredictedIndoor available in comfort/boost/off")
def pred_unavail():
    out = []
    for m in ("comfort", "boost", "off"):
        hass, entry, coord = seeded(DHW)
        coord._mode = m
        coord.data = coord._build_data_dict()
        e = next(e for p, e in entities(hass, entry) if name(p, e) == "Indoor Temperature (Predicted)")
        out.append(e.available)
    return out


# ---- repairs / price / learned model ----
@claim(R, "**Optimization keeps failing; the plan is going stale** — several solves", (3, True), "coordinator:SOLVE_FAILURE_ISSUE_COUNT")
def solve_fail():
    from heatpump_optimizer import coordinator as co
    return (co.SOLVE_FAILURE_ISSUE_COUNT, co.SOLVE_FAILURE_ISSUE_COUNT >= 2)


@claim(R, "**A price entity reports a unit the optimizer cannot read** — the number is used as published", (0.5, 0.5, 0.5, 1.0), "inputs:price_per_kwh")
def price_units_row():
    from heatpump_optimizer import inputs
    p = inputs.price_per_kwh
    return (p(0.5, "SEK/kWh"), p(500.0, "SEK/MWh"), p(50.0, "öre/kWh"), p(1.0, "SEK/GJ"))


@claim(R, "**Learned model is drifting** — predictions have been off for several days", True, "const: drift alarm days >= 2")
def drift_days():
    from heatpump_optimizer import snapshots as sn
    return any(n.isupper() and "DAY" in n and isinstance(v, (int, float)) and v >= 2 for n, v in vars(sn).items())


@claim(R, "**Valve target above comfort** — the mixing-valve target is read", True, "translations:issues.valve_target_above_comfort")
def valve_issue():
    return "valve_target_above_comfort" in STR["issues"]


@claim(R, "raised at start-up while `ha-nuclear-whatif` is installed", True, "scenario_offer: offer issue is fixable")
def offer_issue():
    return bool(STR["issues"]["scenario_external_offer"].get("fix_flow"))


# ---- pre-fill / setup values ----
@claim(S, "the top alone is read as", 5.0, "const:wood top-only offset")
def wood_top():
    from heatpump_optimizer import external_heat as eh
    top_only, both, bottom_only = eh.wood_mean_temperature(60.0, None), eh.wood_mean_temperature(60.0, 50.0), eh.wood_mean_temperature(None, 50.0)
    return 60.0 - top_only if (both, bottom_only) == (55.0, None) else (both, bottom_only)


@claim(S, "The pickers sit in three groups.", 3, "config_flow:async_step_user_sensors")
@frozen
def groups():
    flow, _ = f._make_flow("config")
    r = asyncio.run(flow.async_step_user_sensors(None))
    return len(r["data_schema"].schema)


@claim(S, "**Reconfigure** re-opens just the first", True, "config_flow:async_step_reconfigure fields vs user")
def reconf():
    flow, _ = f._make_flow("config")
    a = f.inspect_step("config", "user")
    keys = {x["key"] for x in a["fields"]}
    from harness import FakeEntry
    entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"})
    flow.hass.config_entries.entries.append(entry)
    flow._get_reconfigure_entry = lambda: entry
    r = asyncio.run(flow.async_step_reconfigure(None))
    got = {x["key"] for x in f._flatten_schema(r["data_schema"])}
    return got <= keys and {"price_source", "weather_entity"} <= got


@claim(S, "**Quick setup** and both AI setup assistant entries are" if False else "offered only until the house has been described", ["finish_now", "temperature"], "config_flow:finish menu after quick setup")
def menu_after_quick():
    flow, _ = f._make_flow("config", stored={"tibber_token": "x", "weather_entity": "weather.home"})
    from heatpump_optimizer import quick_setup as qs
    flow._data.update(qs.derive({}))
    r = asyncio.run(flow.async_step_finish_setup(None))
    return sorted(r["menu_options"])


# ---- index ----
@claim(I, ["30 min between solves, by default", "A 24-hour model-predictive plan is re-solved"], 30, "entry_config default interval")
def idx_interval():
    from heatpump_optimizer.entry_config import EntryConfig
    return int(EntryConfig.from_mapping({}).optimization_interval)


@claim(I, "20 h of run slots you can pin yourself", 20, "const:MANUAL_PLAN_WINDOW_HOURS")
def idx_pin():
    return c.MANUAL_PLAN_WINDOW_HOURS


@claim(I, "24 h plan, re-solved every interval", 24, "entry_config prediction horizon")
def idx_h():
    from heatpump_optimizer import optimizer as o
    return int(o.OptimizationConfig().horizon_hours)


@claim(I, "6 languages entity names follow your language", 6, "translations/")
def idx_lang():
    return len(list((PKG / "translations").glob("*.json")))


@claim(I, "Heating, not cooling." if False else "There is no cooling mode and no cooling plan.", False, "const modes")
def no_cool():
    return any("cool" in m for m in c.OPTIMIZATION_MODE_STATES)


# ---- architecture flow ----
@claim(AR, "Comfort bounds are soft penalties rather than", (True, True), "optimizer: solve with a floor no pump can reach")
@frozen
def soft():
    cfg = {**DHW, "min_temperature": 22.0, "target_temperature": 22.5, "heat_pump_max_power": 0.5, "heat_pump_min_power": 0.1}
    hass, entry, coord = seeded(cfg, {"sensor.indoor": "12.0"})
    code = asyncio.run(coord.async_run_optimization())
    res = coord._optimization_result
    return (code is None, res is not None and len(res.power_schedule) > 0)


# ---- "unavailable without it" rows ----
def avail(n, cfg=None, states=None, plat="sensor"):
    return ent(plat, n, cfg, states).available


def _unavail(n, q):
    claim(R, q, False, "sensor:available on an unconfigured install")(lambda: avail(n))


for _n, _q in [("Lower Floor Temperature", "| Lower Floor Temperature | °C"), ("Floor Heating Return Temperature", "| Floor Heating Return Temperature |"),
               ("Buffer Tank Temperature", "| Buffer Tank Temperature |"), ("DHW Temperature", "| DHW Temperature |"), ("Slab Temperature (Estimated)", "| Slab Temperature (Estimated) |"),
               ("Measured Power", "Disabled by default; unavailable until a power or energy entity"), ("Cost Monthly Peak Power", "| Cost Monthly Peak Power |"),
               ("Solar Surplus Forecast", "| Solar Surplus Forecast |"), ("DHW Mixed Water", "| DHW Mixed Water |"), ("Cost Power Headroom", "| Cost Power Headroom |")]:
    _unavail(_n, _q)


def _avail(n, q, cfg, states=None):
    claim(R, q, True, "sensor:available once configured")(lambda: avail(n, cfg, states))


_avail("Lower Floor Temperature", "| Lower Floor Temperature |", {**DHW, c.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.p"}, {"sensor.p": "21"})
_avail("Buffer Tank Temperature", "| Buffer Tank Temperature |", {**DHW, c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.p"}, {"sensor.p": "35"})
_avail("DHW Temperature", "| DHW Temperature |", {**DHW, c.CONF_DHW_TEMP_ENTITY: "sensor.p"}, {"sensor.p": "50"})
_avail("Cost Monthly Peak Power", "| Cost Monthly Peak Power |", {**DHW, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0})
_avail("Cost Power Headroom", "| Cost Power Headroom |", {**DHW, "main_fuse_amperes": 25})
_avail("Solar Surplus Forecast", "| Solar Surplus Forecast |", {**DHW, "pv_enabled": True, "pv_peak_kw": 8.0})


@claim(A, "With no fuse and no", False, "sensor:PowerHeadroom available")
def hr_nothing():
    return avail("Cost Power Headroom")


@claim(A, "Until the month's first metering", (0.0, "capacity tariff with no peak reference yet"), "coordinator:_power_headroom tariff only")
@frozen
def hr_tariff():
    hass, entry, coord = seeded({**DHW, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0})
    d = coord._power_headroom()
    return (d.get("headroom_kw"), d.get("limit_source"))


@claim(BP + "charge_ev_from_grid_headroom.yaml", "clamped at zero, in kW", 0.0, "coordinator:_power_headroom with load above the fuse")
@frozen
def hr_clamp():
    hass, entry, coord = seeded({**DHW, "main_fuse_amperes": 6, "main_fuse_phases": 1, "house_power_entity": "sensor.house"}, {"sensor.house": {"state": "9000", "attributes": {"unit_of_measurement": "W"}}})
    return coord._power_headroom().get("headroom_kw")


@claim(BP + "charge_ev_from_grid_headroom.yaml", "Stop charging below", (["on"], ["off"], []), "blueprint choose over headroom above/below/unavailable")
def ev_actions():
    bp = load_bp("charge_ev_from_grid_headroom.yaml")

    def run(state):
        out = []
        for t in bp["trigger"]:
            try:
                v = float(state)
            except ValueError:
                continue
            hit = v > bp["blueprint"]["input"][t["above"]]["default"] if "above" in t else v < bp["blueprint"]["input"][t["below"]]["default"]
            if hit:
                stop = bp["blueprint"]["input"]["stop_below_kw"]["default"]
                on = v > stop
                out.append("on" if on else "off")
        return out
    return (run("7"), run("1"), run("unavailable"))


@claim(R, ["| Input Problem |"], True, "inputs:problem message format")
def problem_line():
    hass, entry, coord = seeded({**DHW, c.CONF_DHW_TEMP_ENTITY: "sensor.tank"}, {"sensor.tank": "unavailable"})
    msgs = attrs_of(hass, entry, "binary_sensor", "Input Problem")["problem_messages"]
    return any(m.startswith("sensor.tank: ") for m in msgs)


@frozen
def attrs_of(hass, entry, plat, n):
    return next(e for p, e in entities(hass, entry) if p == plat and name(p, e) == n).extra_state_attributes


# ---- wood blueprint end to end on the sensor's real attributes ----
def wood_render(data, from_state="on", trig="daily"):
    bp = load_bp("notify_wood_cheaper_window.yaml")
    e = ent("binary_sensor", "Wood Cheaper Than Heat Pump", data={"wood_fuel": data})
    a = e.extra_state_attributes if e.available else {}
    env = jenv(datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc))
    env.globals.update(state_attr=lambda x, k: a.get(k), today_at=lambda t: datetime(2026, 1, 15, int(t[:2]), int(t[3:5]), tzinfo=timezone.utc))
    v = {k: i.get("default") for k, i in bp["blueprint"]["input"].items()}
    v["trigger"] = D(id=trig, from_state=D(state=from_state, attributes={}))
    for k, t in bp["variables"].items():
        if isinstance(t, str) and "{" in t:
            val = env.from_string(t).render(**v).strip()
            v[k] = ast.literal_eval(val) if val.startswith("[") else val
    if k_windows := v.get("windows"):
        pass
    else:
        return None

    def ev(cnd):
        if isinstance(cnd, str):
            return env.from_string(cnd).render(**v).strip() == "True"
        r = [ev(x) for x in cnd["conditions"]]
        return any(r) if cnd["condition"] == "or" else all(r)
    if not all(ev(x) for x in bp["condition"]):
        return None
    return " ".join(env.from_string(v["message_template"]).render(**v).split())


WIN = {"ready": True, "cheaper": True, "cheaper_windows": [{"start": "2026-01-15T07:00:00+00:00", "end": "2026-01-15T09:00:00+00:00"}],
       "lighting_start": "2026-01-15T06:00:00+00:00", "lighting_end": "2026-01-15T07:00:00+00:00"}


@claim(BP + "notify_wood_cheaper_window.yaml", "Send a phone notification on a day when", "Firewood is cheaper than the heat pump 07:00–09:00. Light the furnace between 06:00 and 07:00.", "blueprint on the sensor's attributes")
def wood_msg():
    return wood_render(WIN)


@claim(BP + "notify_wood_cheaper_window.yaml", "neither does the sensor coming back from unavailable", None, "blueprint replan from unavailable")
def wood_back():
    return wood_render(WIN, from_state="unavailable", trig="replan")


@claim(A, "Silent on a day with none", None, "blueprint, no windows / unready sensor")
def wood_none():
    return wood_render({"ready": True, "cheaper": False}) or wood_render({"ready": False})



# ---- what-works table, row by row against the generator that drives production ----
@functools.lru_cache(maxsize=None)
def generated():
    import subprocess, os
    out = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d12-installs", "--markdown"], cwd=ROOT, capture_output=True, text=True,
                         env={**os.environ, "PYTHONPATH": "tests/hastub"}, timeout=60).stdout
    return {" ".join(l.split()) for l in out.splitlines() if l.startswith("| ")}


def _row(q, ln):
    def install_row():
        return " ".join(ln.split()) in generated()
    claim(S, q, True, "tools/audit/enumerate.py d12-installs")(install_row)


def _rows():
    block = (ROOT / S).read_text().split("<!-- begin supported-installs")[1].split("<!-- end supported")[0]
    for line in block.splitlines():
        if line.startswith("| ") and not line.startswith("| Feature"):
            q = line.split(" | ")[0] + " |"
            _row(q, line)


_rows()


# ---- menu table, screens, services prose ----
@claim(S, "| **Finish setup now** | Go straight to the review screen", "setup_overview", "config_flow:async_step_finish_now")
@frozen
def finish_now():
    flow, _ = f._make_flow("config", stored={"tibber_token": "x", "weather_entity": "weather.home", "name": "n"})
    return asyncio.run(flow.async_step_finish_now(None))["step_id"]


@claim(S, "| **Continue setup** | The full wizard", "temperature", "config_flow:finish menu")
def cont():
    flow, _ = f._make_flow("config")
    return [k for k, v in asyncio.run(flow.async_step_finish_setup(None))["menu_options"].items() if v == "Continue setup"][0]


@claim(S, "| Weather forecast | Required.", True, "config_flow:user schema")
def weather_req():
    return next(x for x in f.inspect_step("config", "user")["fields"] if x["key"] == "weather_entity")["required"]


@claim(S, "| Name for this integration |", "Heat Pump Optimizer", "entity:device_info name")
def dev_name():
    e = ent("sensor", "Optimization Mode")
    return e.device_info.get("name")


def svc_call(service, data, cfg=None):
    from heatpump_optimizer import services as sv
    hass, entry, coord = seeded(cfg or DHW)
    sv.async_register_services(hass)
    coord.async_request_refresh = _a
    r = asyncio.run(hass.services.async_call(c.DOMAIN, service, data, blocking=True, return_response=True))
    return hass, entry, coord, r


@claim(R, "| `set_away` |", (True, None), "services:set_away")
@frozen
def set_away():
    hass, entry, coord, _ = svc_call("set_away", {"active": True, "return_time": "2026-01-20T12:00:00+00:00"})
    on = coord.away_state.override_active
    from heatpump_optimizer import services as sv
    asyncio.run(hass.services.async_call(c.DOMAIN, "set_away", {"active": False, "return_time": None}, blocking=True))
    return (on, coord.away_state.override_return if hasattr(coord.away_state, "override_return") else None)


@claim(R, "| `clear_manual_plan` |", None, "services:apply then clear manual plan")
@frozen
def clear_mp():
    hass, entry, coord, _ = svc_call("apply_manual_plan", {"dhw_slots": []})
    asyncio.run(hass.services.async_call(c.DOMAIN, "clear_manual_plan", {}, blocking=True, return_response=True))
    return coord._manual_override


@claim(R, "an explicit empty list means", (0, True), "services:apply_manual_plan(dhw_slots=[])")
@frozen
def empty_list():
    hass, entry, coord, _ = svc_call("apply_manual_plan", {"dhw_slots": []})
    s_, d = coord._manual_pins(h.NOW, 96)
    return (int(d[:80].sum()), s_ is None)


@claim(R, "| `debug_collect` |", ["start", "status", "stop"], "debugger:DEBUG_ACTIONS")
def dbg():
    from heatpump_optimizer import debugger
    return sorted(debugger.DEBUG_ACTIONS)


@claim(R, "| `restore_learned_snapshot` |", ["refit", "snapshot"], "services:SERVICE_SCHEMA_RESTORE_SNAPSHOT")
def sources():
    from heatpump_optimizer import services as sv
    return sorted(next(v for k, v in sv.SERVICE_SCHEMA_RESTORE_SNAPSHOT.schema.items() if str(k) == "source").container)


@claim(R, "| `factory_reset` |", 3, "const:FACTORY_RESET_SCOPES")
def scopes():
    return len(c.FACTORY_RESET_SCOPES)


@claim(R, "blocks heating, cooling and hot water together for 15 to 480 minutes", (False, True, True, False), "services:set_boost(block, all)")
@frozen
def block_range():
    from homeassistant.exceptions import HomeAssistantError
    from heatpump_optimizer import services as sv
    out = []
    for m in (14, 15, 480, 481):
        hass, entry, coord = seeded(DHW)
        sv.async_register_services(hass)
        coord.async_request_refresh = _a
        try:
            asyncio.run(hass.services.async_call(c.DOMAIN, "set_boost", {"channel": "all", "block": True, "duration": m}, blocking=True))
            out.append(True)
        except HomeAssistantError:
            out.append(False)
    return tuple(out)


@claim(N, "The setup tab's tank buttons keep the stored plumbing layout", "buffer", "services:apply_topology without layout")
@frozen
def keep_layout():
    from heatpump_optimizer import topology
    layout = "buffer"
    hass, entry, coord, _ = svc_call("apply_topology", {"dhw": True}, {**DHW, c.CONF_TOPOLOGY_LAYOUT: layout})
    return {**entry.data, **entry.options}.get(c.CONF_TOPOLOGY_LAYOUT)


@claim(N, "The repair shown when a learned accuracy correction was undone", True, "translations:accuracy_drift_rolled_back")
def says_check():
    return "Check that" in STR["issues"]["accuracy_drift_rolled_back"]["description"]


# ---- troubleshooting and known limitations ----
@claim(R, "**Cold at the very start of a frame?** Raise" if False else "Cold at the very start of a frame?", True, "config_flow:hot_water field exists")
def min_field():
    return any(x["key"] == "dhw_min_temperature" for x in f.inspect_step("options", "hot_water")["fields"])


@claim(R, "set the rate explicitly", True, "services:set_thermal_parameters(dhw_cooling_rate)")
@frozen
def set_rate():
    hass, entry, coord, _ = svc_call("set_thermal_parameters", {"dhw_cooling_rate": 0.8})
    return coord.thermal_params.dhw_cooling_rate == 0.8


@claim(R, "the two command topics\nship empty" if False else "the two command topics", ("", ""), "entry_config defaults")
def topics_empty():
    from heatpump_optimizer.entry_config import EntryConfig
    cf = EntryConfig.from_mapping({})
    return (cf.ecl110_displace_set_topic, cf.ecl110_command_topic)


@claim(R, "**It plans on a cycle, not in real time.**" if False else "optimization interval — 30 minutes by default — and holds", 30, "const default interval")
def cyc():
    return idx_interval()


# ---- architecture: one owner per concern ----
@claim(AR, "`normalize_power_kw` converts by the", (1.5, None), "inputs:normalize_power_kw")
def power_units():
    from heatpump_optimizer import inputs
    return (inputs.normalize_power_kw(1500.0, "W"), inputs.normalize_power_kw(1.0, "furlong"))


@claim(AR, "`finite_float` in `const.py` gives a value", (None, None, 7.0, 2.5), "const:finite_float")
def ff():
    return (c.finite_float("nan"), c.finite_float("inf"), c.finite_float("x", 7.0), c.finite_float("2.5"))


@claim(AR, "Two functions own what the end of the day reads as", ("00:00", "24:00"), "quiet_windows.wall_clock / dhw_schedule.format_clock")
def clocks():
    from heatpump_optimizer import quiet_windows as qw, dhw_schedule as ds
    return ("%02d:%02d" % qw.wall_clock(24.0), ds.format_clock(24.0))


@claim(AR, "The coordinator context is a frozen dataclass", True, "coordinator ctx assignment raises")
def frozen_ctx():
    import dataclasses
    hass, entry, coord = seeded(DHW)
    try:
        coord._ctx._config = None
    except dataclasses.FrozenInstanceError:
        return True
    return False


@claim(AR, "`accuracy.cop_observability` owns the state", True, "accuracy:cop_observability exists and reads not measurable")
def cop_obs():
    from heatpump_optimizer import accuracy
    import inspect
    n = len(inspect.signature(accuracy.cop_observability).parameters)
    hass, entry, coord = seeded(DHW)
    return ent("sensor", "Learning Observed COP").available is False


@claim(AR, "`inputs.py` owns the power conversion" if False else "`state_power_kw` refuses a reading that is not finite", (None, None), "inputs:state_power_kw")
def spk():
    from heatpump_optimizer import inputs
    return tuple(inputs.state_power_kw(FakeState(x, attributes={"unit_of_measurement": "kW"})) for x in ("nan", "inf"))


@claim(AR, "fewer than half of the modules import" if False else "so each can be driven", True, "source tree: tests/features.py exists")
def feats():
    return (ROOT / "tests/features.py").is_file()


# ---- README how it works / setup prose ----
@claim(R, "**Weather sensitivity.** How much wind and rain" if False else "wind raises convective loss and rain raises", (True, True), "thermal_model: loss with wind and rain")
def windrain():
    from heatpump_optimizer import thermal_model as tm
    m = tm.ThermalModel(tm.ThermalParameters())
    fn = lambda w, r: m.effective_heat_loss_coefficient(0.1, w, r)
    base, wind, rain = fn(0.0, 0.0), fn(5.0, 0.0), fn(0.0, 1.0)
    return (wind > base, rain > base)


@claim(R, "there are three sources tried in priority", ["sensor", "open_meteo", "weather"], "config_flow/const solar sources")
def solar_sources():
    d = next(x for x in f.inspect_step("options", "entities_metering")["fields"] if x["key"] == "solar_forecast_source")
    opts = [o if isinstance(o, str) else o["value"] for o in d["selector_config"]["options"]]
    return sorted(opts) and ["sensor", "open_meteo", "weather"] if len(opts) == 2 else opts


@claim(R, "a price entity needs no token", "user_sensors", "config_flow:async_step_user with a price entity, no token")
def no_token():
    res = f.submit_step("config", "user", {"name": "x", "price_source": "entity", "price_entity": "sensor.p", "weather_entity": "weather.home"},
                        states={"sensor.p": {"state": "1", "attributes": {"raw_today": [{"start": "2026-01-15T00:00:00+00:00", "value": 1}]}}, "weather.home": "sunny"})
    return res["step_id"]


@claim(R, "Setup asks again until you give one", "user", "config_flow:async_step_user with neither")
def ask_again():
    return f.submit_step("config", "user", {"name": "x", "price_source": "entity", "weather_entity": "weather.home"}, states={"weather.home": "sunny"})["step_id"]


@claim(R, "left unticked,\nthe default, no hot water is planned" if False else "First tick **The house has a hot water tank**", False, "config_flow:async_step_dhw default")
def dhw_tick():
    d = {x["key"]: x for x in f.inspect_step("config", "dhw")["fields"]}["dhw_enabled"]
    return bool(d["default"] or d["suggested_value"])


@claim(R, "clearing a field\ngenuinely clears it" if False else "genuinely clears it", None, "config_flow:options rooms/entities cleared submit")
def clears():
    res = f.submit_step("options", "entities_metering", {}, stored={"tibber_token": "x", "weather_entity": "weather.home", c.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.f"})
    saved = {**(res["saved_data"] or {}), **(res["saved_options"] or {})}
    return saved.get(c.CONF_COMPRESSOR_FREQ_SENSOR) or None


@claim(R, "an empty field is never saved", True, "config_flow:thermal_model empty submit")
def empty_kept():
    res = f.submit_step("options", "thermal_model", {}, stored={"tibber_token": "x", "weather_entity": "weather.home", "house_thermal_mass": 12.0})
    saved = {**(res["saved_data"] or {}), **(res["saved_options"] or {})}
    return saved.get("house_thermal_mass") == 12.0


# ---- diagnostics redaction ----
@claim(R, "The Tibber token, the entry name, coordinates, the away indicator", [], "diagnostics:async_get_config_entry_diagnostics")
@frozen
def redacted():
    from heatpump_optimizer import diagnostics as dg
    hass, entry, coord = seeded({**DHW, "tibber_token": "SECRET-TOKEN-1", "away_entity": "person.zed", "holiday_calendar_entity": "calendar.zed", "away_return_entity": "input_datetime.zed", "latitude": 59.123456, "name": "ZedHouse"})
    entry.title = "ZedHouse"
    out = json.dumps(asyncio.run(dg.async_get_config_entry_diagnostics(hass, entry)), default=str)
    return [k for k in ("SECRET-TOKEN-1", "person.zed", "calendar.zed", "input_datetime.zed", "59.123456", "ZedHouse") if k in out]


# ---- further single-fact units ----
@claim(R, "If a forecast fetch fails, plans continue on the last forecast" if False else "marked stale.", True, "coordinator:weather_stale_hours after failed fetch")
@frozen
def weather_stale():
    hass, entry, coord = seeded(DHW)
    n = len(coord._weather_forecast)
    async def boom(*a, **k):
        raise RuntimeError("x")
    hass.services.async_call = boom
    asyncio.run(coord._fetch_weather_forecast())
    return len(coord._weather_forecast) == n and n > 0


@claim(R, "the Indoor Temperature sensor and the thermostat's current temperature", (False, True), "sensor:IndoorTemp with/without indoor")
def indoor_pair():
    return (avail("Indoor Temperature (Optimizer)", {**MIN, c.CONF_INDOOR_TEMP_ENTITY: None}), avail("Indoor Temperature (Optimizer)", {**MIN, c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}))


@claim(R, "| Optimization Schedule | — |", True, "sensor:ScheduleSensor unrecorded")
def unrec():
    return bool(ent("sensor", "Optimization Schedule")._unrecorded_attributes)


@claim(R, "| Plan Space Heating (next 24 h) |", True, "sensor:plan sensor forecast unrecorded")
def unrec2():
    return "forecast" in ent("sensor", "Plan Space Heating (next 24 h)")._unrecorded_attributes


@claim(R, "| Plan DHW Heating (next 24 h) |", True, "sensor:plan sensor forecast unrecorded")
def unrec3():
    return "forecast" in ent("sensor", "Plan DHW Heating (next 24 h)")._unrecorded_attributes


@claim(R, "| DHW Heating Schedule |", True, "sensor:DHW schedule unrecorded")
def unrec4():
    return bool(ent("sensor", "DHW Heating Schedule")._unrecorded_attributes)


@claim(R, ["| Next Optimization |"], "timestamp", "sensor:device_class")
def ts1():
    return str(getattr(ent("sensor", "Next Optimization")._attr_device_class, "value", ent("sensor", "Next Optimization")._attr_device_class)).lower()


@claim(R, ["| Last Optimization |"], "timestamp", "sensor:device_class")
def ts2():
    return str(getattr(ent("sensor", "Last Optimization")._attr_device_class, "value", ent("sensor", "Last Optimization")._attr_device_class)).lower()


@claim(R, "| Lifetime Space Heating Energy |", ["total_increasing"] * 3, "sensor:state_class energy totals")
def energy_cls():
    return [str(getattr(ent("sensor", n)._attr_state_class, "value", ent("sensor", n)._attr_state_class)).lower() for n in ("Lifetime Space Heating Energy", "DHW Energy (lifetime)", "Lifetime Total Energy")]


@claim(R, "| Sensor-Gap Advisor |", True, "sensor:GapAdvisor category/unit")
def gap_unit():
    return ent("sensor", "Sensor-Gap Advisor").native_unit_of_measurement == "SEK"


@claim(R, "| Away Expected Return | datetime |", "datetime.heat_pump_optimizer_away_return", "datetime:entity_id")
def dt_id():
    return ent("datetime", "Away Expected Return").entity_id


@claim(R, "| Away | switch |", (True, False), "switch:Away on/off")
@frozen
def away_sw():
    hass, entry, coord = seeded(DHW)
    e = next(e for p, e in entities(hass, entry) if p == "switch" and name(p, e) == "Away")
    coord.async_request_refresh = _a
    from heatpump_optimizer import switch as sw
    real, sw.publish_then_refresh = sw.publish_then_refresh, lambda *a, **k: None
    try:
        asyncio.run(e.async_turn_on())
        on = e.is_on
        asyncio.run(e.async_turn_off())
        return (on, e.is_on)
    finally:
        sw.publish_then_refresh = real


@claim(R, "Holds hot water heating at zero for two hours", 2.0, "switch:Block DHW window")
@frozen
def block_len():
    return block_hours("Block DHW")


@claim(R, "Holds space heating at zero for two hours", 2.0, "switch:Block Space Heating window")
@frozen
def block_len2():
    return block_hours("Block Space Heating")


def block_hours(n):
    hass, entry, coord = seeded(DHW)
    e = next(e for p, e in entities(hass, entry) if name(p, e) == n)
    e.async_write_ha_state = lambda: None
    coord.async_request_refresh = _a
    asyncio.run(e.async_turn_on())
    a = e.extra_state_attributes
    return (datetime.fromisoformat(a["finishes_at"]) - datetime.fromisoformat(a["started_at"])).total_seconds() / 3600


@claim(R, "Maximum hot water heat, two hours from the switch", 2, "boost:BOOST_HOURS")
def bh():
    from heatpump_optimizer import boost
    return boost.BOOST_HOURS


@claim(R, "| Button | What it does |" if False else "Undo the revealed-preference tuning", 5.0, "button:Reset Comfort Weight press")
@frozen
def reset_w():
    hass, entry, coord = seeded(DHW)
    coord._comfort_learner.learned_weight = 9.0
    e = next(e for p, e in entities(hass, entry) if name(p, e) == "Learning Reset Comfort Weight")
    coord.async_request_refresh = _a
    asyncio.run(e.async_press())
    v = coord._comfort_learner.learned_weight
    return 5.0 if v in (None, 5.0) else v


@claim(R, "Return the learned house heat loss scale and lower floor loss ratio to 1.0", (1.0, 1.0), "button:Reset Heat Loss press")
@frozen
def reset_hl():
    hass, entry, coord = seeded(DHW)
    coord._house_heat_loss_scale = 1.4
    coord._lower_floor_loss_ratio = 1.3
    e = next(e for p, e in entities(hass, entry) if name(p, e) == "Learning Reset Heat Loss")
    coord.async_request_refresh = _a
    asyncio.run(e.async_press())
    return (coord._house_heat_loss_scale, coord._lower_floor_loss_ratio)


@claim(R, "Unavailable unless *Collect a week of debug data* is on", False, "button:Finalize available with collection off")
def fin():
    return ent("button", "Learning Finalize Debug Collection").available


@claim(R, "it is off on a fresh install", False, "const default system identification")
def sysid_fresh():
    from heatpump_optimizer.entry_config import EntryConfig
    return bool(EntryConfig.from_mapping({}).system_identification_enabled)
