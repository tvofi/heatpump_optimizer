#!/usr/bin/env python3
"""Every entity of the integration, as a real Home Assistant core registers and shows it.

One process sets one house up from one checkout, over Home Assistant's own registries,
config entries, entity platforms and state machine, walks it through a day's situations,
and writes per entity what a person, a dashboard, the history or an automation reads:
entity id, unique id, name key, device class, unit, state class, options, category,
enabled by default, state, every attribute, what the recorder leaves out, and when it is
unavailable. ``compare`` lays two such files side by side and names every difference.

The clock is set, not read: two runs see the same instant, so a difference is the code's.
No network: every HTTP request is refused. Nothing but the service calls leaves the core.

  dump     --root CHECKOUT --house NAME --config DIR --out FILE
           [--walk day|once|off] [--owner] [--to HOUSE] [--pref-off] [--no-prices] [--later HOURS] [--other-day]
  compare  ONE.json TWO.json

``--other-day`` makes each plan for other prices and weather ahead, with the same readings now and
the same of everything once no plan is made any more: what then differs from a run without it is
what the entities still tell of the old plan.

``--config`` holds Home Assistant's own stores. A second run on the same folder starts on the
registry the first one filled: run it once with the release, then with the newer checkout.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
import time
from datetime import UTC, datetime, timedelta
from types import MappingProxyType, ModuleType, SimpleNamespace

for _pool in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_pool, "1")

DOMAIN = "heatpump_optimizer"
T0 = datetime(2027, 1, 15, 11, 0, tzinfo=UTC)
ENTRY_ID = "01HOUSE0000000000000000000"


class Clock:
    """The wall clock every reader shares; the event loop keeps its own."""

    now = T0.timestamp()

    @classmethod
    def advance(cls, **delta) -> None:
        cls.now += timedelta(**delta).total_seconds()


time.time = lambda: Clock.now


class Ahead:
    """Which of two days lies ahead; now and the next hour are the same in both."""

    other = False

    @classmethod
    def price(cls, h: int) -> float:
        return round(0.5 + 0.1 * ((5 * h + 3 if cls.other and h > 1 else h) % 7), 3)

    @classmethod
    def temperature(cls, h: int) -> float:
        return -9.0 - (h % 4) if cls.other and h > 1 else -3.0 - (h % 5)


class _AnyDatetime(type):
    def __instancecheck__(cls, value) -> bool:
        return isinstance(value, datetime)


class SetDatetime(datetime, metaclass=_AnyDatetime):
    """``datetime`` for the modules which ask it for the time."""

    def __new__(cls, *args, **kwargs):
        return datetime.__new__(datetime, *args, **kwargs)

    @classmethod
    def now(cls, tz=None):
        return datetime.fromtimestamp(Clock.now, tz)


def set_clock_of_integration() -> None:
    """Every module of the integration, loaded and given the set clock."""
    import importlib
    import pkgutil

    package = importlib.import_module(f"custom_components.{DOMAIN}")
    for found in pkgutil.iter_modules(package.__path__):
        if found.name.startswith("__"):
            continue
        try:
            module = importlib.import_module(f"{package.__name__}.{found.name}")
        except ImportError:  # a page of a component this core has not loaded
            continue
        if getattr(module, "datetime", None) is datetime:
            module.datetime = SetDatetime

# --- the houses -------------------------------------------------------------
COMMON = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
          "optimization_interval": 30}
SENSED = {**COMMON, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
          "floor_return_temp_entity": "sensor.floor", "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 200.0,
          "heat_pump_switch_entity": "switch.pump", "heat_pump_power_entity": "sensor.pump_power"}
TWO = {**SENSED, "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.lower", "buffer_tank_temp_entity": "sensor.buffer",
       "buffer_tank_volume": 300.0, "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
HOUSES = {
    "bare": COMMON,
    "bare_nodhw": {**COMMON, "dhw_enabled": False},
    "no_indoor": {k: v for k, v in SENSED.items() if k != "indoor_temp_entity"},
    "sensed": SENSED,
    "probe_no_dhw": {**SENSED, "dhw_enabled": False},
    "two_floors": TWO,
    "rooms": {**SENSED, "room_temperature_entities": ["sensor.room_a", "sensor.room_b"]},
    "valve_manual": {**TWO, "mixing_valve_mode": "manual", "mixing_valve_target": 22.0},
    "valve_read": {**TWO, "mixing_valve_mode": "smart_read", "mixing_valve_target_entity": "number.valve"},
    "two_slabs": {**TWO, "zone_emitters": {"upper": [{"kind": "floor"}], "lower": [{"kind": "floor"}]}},
    "valve_write": {**TWO, "mixing_valve_mode": "smart_write", "mixing_valve_target_entity": "number.valve", "mixing_valve_write_entity": "number.valve"},
    "valve_one_zone": {**SENSED, "mixing_valve_mode": "manual", "mixing_valve_target": 22.0},
    "curve_topic": {**SENSED, "ecl110_displace_set_topic": "a/set", "ecl110_state_topic": "a/state"},
    "curve_state_only": {**SENSED, "ecl110_state_topic": "a/state"},
    "curve_number": {**SENSED, "heat_curve_displace_entity": "number.curve"},
    "one_store": {**SENSED, "dhw_combi_tank_enabled": True, "buffer_tank_temp_entity": "sensor.buffer"},
    "options_on": {**SENSED, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0, "main_fuse_amperes": 20.0,
                   "pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.3, "contract_fixed_price": 1.2,
                   "house_power_entity": "sensor.house_power", "compressor_freq_sensor": "sensor.freq",
                   "system_identification_enabled": True, "comfort_learning_enabled": True, "away_enabled": True,
                   "external_heat_detection_enabled": True},
    "wood": {**SENSED, "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood_tank", "wood_price_sek_m3": 250.0,
             "wood_type": "birch", "wood_packing": "packed", "wood_furnace_efficiency": 75.0, "external_heat_detection_enabled": True},
    "hybrid": {**SENSED, "hybrid_source_enabled": True, "hybrid_source_cost": 0.9, "hybrid_source_capacity_kw": 10.0},
    "hybrid_valve": {**SENSED, "mixing_valve_mode": "manual", "mixing_valve_target": 22.0, "hybrid_source_enabled": True,
                     "hybrid_source_cost": 0.1, "hybrid_source_capacity_kw": 10.0},
    "sun": {**SENSED, "pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.1},
    "duty": {**SENSED, "pump_duty_mode": "observe"},
    "debug": {**SENSED, "debug_collect_enabled": True},
}
#: What the same house has after its owner added inputs in Options.
LATER = {"mixing_valve_mode": "manual", "mixing_valve_target": 22.0, "ecl110_displace_set_topic": "a/set",
         "ecl110_state_topic": "a/state", "lower_floor_temp_entity": "sensor.lower", "floor_return_temp_entity": "sensor.floor",
         "dhw_temp_entity": "sensor.tank", "buffer_tank_temp_entity": "sensor.buffer", "indoor_temp_entity": "sensor.indoor"}
HOUSES["bare_later"] = {**COMMON, **LATER}
TEMPS = {"sensor.indoor": 21.4, "sensor.outdoor": -3.0, "sensor.floor": 27.5, "sensor.tank": 51.0, "sensor.lower": 22.1,
         "sensor.buffer": 37.0, "sensor.wood_tank": 24.0, "sensor.room_a": 21.0, "sensor.room_b": 20.2}


def seed(hass, *, prices: bool = True) -> None:
    """Every input entity, reported now."""
    for entity_id, value in TEMPS.items():
        hass.states.async_set(entity_id, str(value), {"unit_of_measurement": "°C", "device_class": "temperature"}, force_update=True)
    hass.states.async_set("sensor.pump_power", "1200", {"unit_of_measurement": "W", "device_class": "power"}, force_update=True)
    hass.states.async_set("sensor.house_power", "2100", {"unit_of_measurement": "W", "device_class": "power"}, force_update=True)
    hass.states.async_set("sensor.freq", "48", {"unit_of_measurement": "Hz"}, force_update=True)
    hass.states.async_set("number.valve", "21.5", {"unit_of_measurement": "°C", "min": 15, "max": 30}, force_update=True)
    hass.states.async_set("number.curve", "0", {"min": -10, "max": 10, "step": 1}, force_update=True)
    hass.states.async_set("switch.pump", "on", {}, force_update=True)
    hass.states.async_set("weather.home", "cloudy", {"temperature": -3.0, "temperature_unit": "°C"}, force_update=True)
    hour = datetime.fromtimestamp(Clock.now, UTC).replace(minute=0, second=0, microsecond=0)
    if prices:
        hass.states.async_set("sensor.prices", "0.5", {"unit_of_measurement": "SEK/kWh", "raw_today": [
            {"start": (hour + timedelta(hours=h)).isoformat(), "value": Ahead.price(h)} for h in range(48)]},
            force_update=True)
    else:
        hass.states.async_remove("sensor.prices")


# --- the core ----------------------------------------------------------------
def prepare(root: str):
    """Home Assistant's modules, with the clock, the broker and the network replaced."""
    import homeassistant.components as components
    from homeassistant.util import dt as dt_util

    dt_util.utcnow = lambda: datetime.fromtimestamp(Clock.now, UTC)
    dt_util.now = lambda tz=None: datetime.fromtimestamp(Clock.now, tz or dt_util.get_default_time_zone())
    mqtt = ModuleType("homeassistant.components.mqtt")
    mqtt.subscribed = {}

    async def async_subscribe(hass, topic, callback, qos=0, encoding="utf-8", **_):
        mqtt.subscribed.setdefault(topic, []).append(callback)
        return lambda: mqtt.subscribed[topic].remove(callback)

    mqtt.async_subscribe = async_subscribe
    mqtt.ReceiveMessage = SimpleNamespace
    sys.modules["homeassistant.components.mqtt"] = mqtt
    components.mqtt = mqtt
    import aiohttp

    async def refused(self, *_a, **_k):
        raise aiohttp.ClientConnectionError("no network in this rig")

    aiohttp.ClientSession._request = refused
    sys.path.insert(0, root)
    return mqtt


async def core(config_dir: str, calls: list):
    from homeassistant import bootstrap, config_entries, loader
    from homeassistant.core import CoreState, EVENT_CALL_SERVICE, HomeAssistant, SupportsResponse
    from homeassistant.util.unit_system import METRIC_SYSTEM

    config_entries.RELOAD_AFTER_UPDATE_DELAY = 0.2
    hass = HomeAssistant(config_dir)
    hass.config.skip_pip = True
    hass.config.latitude, hass.config.longitude, hass.config.elevation = 59.0, 18.0, 20
    hass.config.units, hass.config.currency, hass.config.language = METRIC_SYSTEM, "SEK", "en"
    await hass.config.async_set_time_zone("Europe/Stockholm")
    hass.http = SimpleNamespace(async_register_static_paths=_nothing, register_view=lambda *_: None)
    hass.config.components.add("http")
    hass.config.components.add("mqtt")
    loader.async_setup(hass)
    hass.config_entries = config_entries.ConfigEntries(hass, {})
    if not await bootstrap.async_load_base_functionality(hass):
        raise SystemExit("the registries did not load")

    async def forecasts(call):
        hour = datetime.fromtimestamp(Clock.now, UTC).replace(minute=0, second=0, microsecond=0)
        rows = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": Ahead.temperature(h), "wind_speed": 10.0,
                 "humidity": 85, "cloud_coverage": 60, "condition": "cloudy",
                 "solar_irradiance": (150.0 if Ahead.other else 500.0) if 8 <= (hour + timedelta(hours=h)).hour < 14 else 0.0} for h in range(60)]
        asked = call.data["entity_id"]
        return {asked if isinstance(asked, str) else asked[0]: {"forecast": rows}}

    hass.services.async_register("weather", "get_forecasts", forecasts, supports_response=SupportsResponse.ONLY)
    for domain, service in (("mqtt", "publish"), ("number", "set_value"), ("select", "select_option"),
                            ("persistent_notification", "create"), ("persistent_notification", "dismiss")):
        hass.services.async_register(domain, service, _nothing)

    def called(event) -> None:
        if event.data["domain"] != "weather":
            calls.append([event.data["domain"], event.data["service"], json.dumps(event.data["service_data"], default=str, sort_keys=True)])

    hass.bus.async_listen(EVENT_CALL_SERVICE, called)
    hass.set_state(CoreState.running)
    return hass


async def _nothing(*_a, **_k):
    return None


async def settle(hass, seconds: float = 240.0) -> None:
    """Every task ended, the solve in the background with them."""
    async with asyncio.timeout(seconds):
        await hass.async_block_till_done(wait_background_tasks=True)


# --- what is read --------------------------------------------------------------
def plain(value):
    return json.loads(json.dumps(value, default=str))


def dump(hass, entry) -> dict:
    from homeassistant.helpers import entity_registry as er
    from homeassistant.helpers.entity_platform import async_get_platforms

    objects = {e.entity_id: e for p in async_get_platforms(hass, DOMAIN) for e in p.entities.values()}
    out = {}
    for reg in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id):
        key = f"{reg.domain}.{reg.unique_id.removeprefix(entry.entry_id + '_')}"
        state = hass.states.get(reg.entity_id)
        caps = dict(reg.capabilities or {})
        row = {"entity_id": reg.entity_id, "unique_id": reg.unique_id, "name_key": reg.translation_key, "name": reg.original_name,
               "device_class": reg.original_device_class, "unit": reg.unit_of_measurement, "state_class": caps.pop("state_class", None),
               "capabilities": plain(caps), "category": reg.entity_category and str(reg.entity_category),
               "disabled_by": reg.disabled_by and str(reg.disabled_by), "hidden_by": reg.hidden_by and str(reg.hidden_by),
               "options": plain({k: dict(v) for k, v in reg.options.items()}),
               "features": reg.supported_features, "added": reg.entity_id in objects}
        if state is not None:
            row["state"] = state.state
            row["attributes"] = plain(dict(state.attributes))
            info = state.state_info or {}
            row["unrecorded"] = sorted(info.get("unrecorded_attributes", ()))
            obj = objects.get(reg.entity_id)
            own = getattr(obj, "extra_state_attributes", None) if obj is not None else None
            row["own_attributes"] = None if own is None else plain(dict(own))
        out[key] = row
    return out


def plan_facts(hass, entry) -> dict:
    """What the entities show which only the plan can have told them.

    Each is read three times: as published, with the payload built again from the same plan (the
    control: nothing may differ), and with the payload built from no plan at all. What differs in
    the third came from the plan; read while that plan is past its limit, it is an old answer.
    """
    from homeassistant.helpers.entity_platform import async_get_platforms

    coordinator = entry.runtime_data
    held, kind = coordinator.data, type(coordinator)
    if not held or coordinator._optimization_result is None:
        return {"control": {}, "from_plan": {}}
    entities = [e for p in async_get_platforms(hass, DOMAIN) for e in p.entities.values()]

    def read(payload) -> dict:
        coordinator.data = payload
        out = {}
        for entity in entities:
            name = next((n for n in ("native_value", "is_on", "hvac_action") if hasattr(type(entity), n)), None)
            up = entity.available
            own = plain(dict((entity.extra_state_attributes if up else None) or {}))
            out[entity.entity_id] = {"available": up, "state": plain(getattr(entity, name)) if up and name else None,
                                     **{f"@{k}": v for k, v in own.items()}}
        return out

    def apart(one: dict, two: dict) -> dict:
        none = "<no such attribute>"
        return {k: {n: [row.get(n, none), two[k].get(n, none)] for n in sorted({*row, *two[k]}) if row.get(n, none) != two[k].get(n, none)}
                for k, row in one.items() if row != two[k]}

    try:
        published = read(held)
        again = read({**coordinator._build_data_dict()})
        coordinator.__class__ = type(kind.__name__, (kind,), {"_optimization_result": None})
        without = read({**coordinator._build_data_dict(), "plan_stale": held.get("plan_stale"), "plan_age_minutes": held.get("plan_age_minutes")})
    finally:
        coordinator.__class__, coordinator.data = kind, held
    return {"control": apart(published, again), "from_plan": apart(published, without)}


class Logged(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self.lines: list[str] = []

    def emit(self, record) -> None:
        text = record.getMessage()
        if record.exc_info and record.exc_info[1] is not None:
            err = record.exc_info[1]
            frame, tb = "", err.__traceback__
            while tb is not None:
                frame, tb = f"{os.path.basename(tb.tb_frame.f_code.co_filename)}:{tb.tb_lineno}", tb.tb_next
            text += f" <- {type(err).__name__}: {err} ({frame})"
        self.lines.append(f"{record.levelname} {record.name}: {text}"[:600])


async def walk(args) -> dict:
    prepare(args.root)
    from homeassistant.config_entries import ConfigEntry, ConfigEntryState
    from homeassistant.helpers import entity_registry as er

    set_clock_of_integration()
    log = Logged()
    logging.getLogger().addHandler(log)
    calls: list = []
    hass = await core(args.config, calls)
    out: dict = {"root": os.path.basename(args.root), "house": args.house, "phases": {}, "setups": [], "log": log.lines, "order": []}
    phases = out["phases"]
    registry = er.async_get(hass)
    changed: list = []
    hass.bus.async_listen("entity_registry_updated", lambda event: changed.append(
        [event.data["action"], event.data["entity_id"], plain(event.data.get("changes", {}))]))

    def keep(name: str) -> None:
        phases[name] = {"entities": dump(hass, entry), "calls": list(calls), "entry": str(entry.state),
                        "registry": [row for row in changed if row[0] != "create"], "setups": len(out["setups"]), "at": round(time.time())}
        out["order"].append(name)
        calls.clear()
        changed.clear()

    def coordinator():
        return entry.runtime_data

    async def rest() -> None:
        """The work ended, and the registry's own delayed reload after it."""
        await settle(hass)
        await asyncio.sleep(0.6)
        await settle(hass)

    Ahead.other = args.other_day
    stored = hass.config_entries.async_entries(DOMAIN)
    if stored:
        entry = stored[0]
        Clock.advance(hours=args.later)
        seed(hass, prices=not args.no_prices)
        keep("stored")
        entry_changes(entry, out["setups"])
        await hass.config_entries.async_setup(entry.entry_id)
    else:
        from custom_components.heatpump_optimizer import const, entry_config

        seed(hass, prices=not args.no_prices)
        data, options = entry_config.placed(HOUSES[args.house])
        entry = ConfigEntry(version=const.CONFIG_ENTRY_VERSION, minor_version=const.CONFIG_ENTRY_MINOR_VERSION, domain=DOMAIN,
                            title="Heat Pump Optimizer", data=data, options=options, source="user", unique_id=None, entry_id=ENTRY_ID,
                            discovery_keys=MappingProxyType({}), subentries_data=(), pref_disable_new_entities=args.pref_off)
        entry_changes(entry, out["setups"])
        await hass.config_entries.async_add(entry)
    keep("set_up")
    if args.no_prices:
        await rest()
        keep("no_price_yet")
        seed(hass)
        await hass.config_entries.async_reload(entry.entry_id)
        keep("retried")
    await settle(hass)
    keep("solved")
    await rest()
    keep("settled")
    if args.to:
        from custom_components.heatpump_optimizer import entry_config

        data, options = entry_config.placed(HOUSES[args.to])
        before = len(out["setups"])
        hass.config_entries.async_update_entry(entry, data=data, options=options)
        await settle(hass)
        if len(out["setups"]) == before:
            await hass.config_entries.async_reload(entry.entry_id)
        keep("options_changed")
        await rest()
        keep("options_settled")
    if args.owner and entry.state is ConfigEntryState.LOADED:
        rows = {reg.unique_id.removeprefix(entry.entry_id + "_"): reg for reg in er.async_entries_for_config_entry(registry, entry.entry_id)}
        for name in OWNER_OFF:
            if name in rows:
                registry.async_update_entity(rows[name].entity_id, disabled_by=er.RegistryEntryDisabler.USER)
        for name in OWNER_ON:
            if name in rows:
                registry.async_update_entity(rows[name].entity_id, disabled_by=None)
        for name in OWNER_NAMED:
            if name in rows:
                domain = rows[name].entity_id.partition(".")[0]
                registry.async_update_entity(rows[name].entity_id, new_entity_id=f"{domain}.my_{name}", name=f"My {name}", icon="mdi:home")
        await rest()
        keep("owner")
    if args.walk in ("day", "off") and entry.state is ConfigEntryState.LOADED:
        for reg in er.async_entries_for_config_entry(registry, entry.entry_id):
            if str(reg.disabled_by) == "integration":
                registry.async_update_entity(reg.entity_id, disabled_by=None)
        await rest()
        keep("all_on")
        if args.walk == "off":  # switched off, then looked at each day, every input still reporting
            await coordinator().async_set_mode("off", refresh=False)
            Ahead.other = False
            for day in range(4):
                Clock.advance(hours=24 if day else 0, minutes=1)
                seed(hass)
                await coordinator().async_refresh()
                await settle(hass)
                keep(f"off_day_{day}")
                phases[f"off_day_{day}"]["plan_facts"] = plan_facts(hass, entry)
        for name, mode, hours in () if args.walk == "off" else (("off_now", "off", 0), ("off_3h", None, 3), ("comfort_3h", "comfort", 0), ("boost_3h", "boost", 0),
                                  ("economy", "economy", 0), ("auto", "auto", 0)):
            Clock.advance(hours=hours, minutes=1)
            Ahead.other = args.other_day and name in ("off_now", "economy", "auto")
            seed(hass)
            if mode:
                await coordinator().async_set_mode(mode, refresh=False)
            await coordinator().async_refresh()
            await settle(hass)
            keep(name)
            if name in ("off_3h", "comfort_3h", "boost_3h", "economy"):
                phases[name]["plan_facts"] = plan_facts(hass, entry)
        solved = coordinator().async_run_optimization

        async def failing(*_a, **_k):
            return "solver_failed"

        if args.walk == "off":
            await hass.async_stop(force=True)
            return out
        coordinator().async_run_optimization = failing
        Clock.advance(hours=3)
        Ahead.other = False
        seed(hass)
        await coordinator().async_refresh()
        await settle(hass)
        keep("auto_failing_3h")
        phases["auto_failing_3h"]["plan_facts"] = plan_facts(hass, entry)
        coordinator().async_run_optimization = solved
        seed(hass, prices=False)
        Clock.advance(hours=72)
        await coordinator().async_refresh()
        await settle(hass)
        keep("no_prices")
    await hass.async_stop(force=True)
    out["stop_calls"] = list(calls)
    return out


#: What a person does to the list of entities: five off, three on, two renamed.
OWNER_OFF = ("dhw_cost_total", "dhw_energy", "indoor_temp", "boost_dhw", "slab_temp")
OWNER_ON = ("upper_floor_temp", "measured_power", "valve_target_recommendation")
OWNER_NAMED = ("dhw_heating_cost", "predicted_savings")


def entry_changes(entry, setups: list) -> None:
    """Each time the entry is set up, its state at the end."""
    kind = type(entry)
    original = kind.async_setup

    async def async_setup(self, hass, **kwargs):
        await original(self, hass, **kwargs)
        if kwargs.get("integration") is None or kwargs["integration"].domain == DOMAIN:
            setups.append(str(self.state))

    kind.async_setup = async_setup


# --- the comparison -------------------------------------------------------------
FIELDS = ("entity_id", "unique_id", "name_key", "name", "device_class", "unit", "state_class", "capabilities", "category", "disabled_by",
          "hidden_by", "options", "features", "added", "unrecorded")


def differences(base: dict, head: dict):
    """(phase, entity, what, base, head) for everything that differs."""
    for phase in [*base["order"], *(p for p in head["order"] if p not in base["order"])]:
        if phase not in base["phases"] or phase not in head["phases"]:
            yield phase, "-", "phase", phase in base["phases"], phase in head["phases"]
            continue
        one, two = base["phases"][phase], head["phases"][phase]
        for what in ("entry", "calls", "setups", "registry"):
            if one[what] != two[what]:
                yield phase, "-", what, one[what], two[what]
        a, b = one["entities"], two["entities"]
        for key in sorted({*a, *b}):
            if key not in a or key not in b:
                yield phase, key, "entity", key in a, key in b
                continue
            for field in (*FIELDS, "state"):
                if a[key].get(field) != b[key].get(field):
                    yield phase, key, field, a[key].get(field), b[key].get(field)
            hidden = "unavailable" in (a[key].get("state"), b[key].get("state"))
            kind = "own_attributes" if hidden else "attributes"
            x, y = a[key].get(kind) or {}, b[key].get(kind) or {}
            for name in sorted({*x, *y}):
                label = f"({name})" if hidden else f"@{name}"
                if name not in x or name not in y:
                    yield phase, key, label, x.get(name, "<no such attribute>"), y.get(name, "<no such attribute>")
                elif x[name] != y[name]:
                    yield phase, key, label, x[name], y[name]


def short(value, room: int = 110) -> str:
    text = value if isinstance(value, str) else json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)
    return text if len(text) <= room else f"{text[:room]}...({len(text)})"


def report(base: dict, head: dict, room: int) -> int:
    """One line per entity and thing, with the phases where it differs the same way."""
    grouped: dict = {}
    for phase, key, what, one, two in differences(base, head):
        grouped.setdefault((key, what), {}).setdefault((short(one, room), short(two, room)), []).append(phase)
    for (key, what), pairs in sorted(grouped.items()):
        for (one, two), at in pairs.items():
            print(f"{key}\t{what}\t{one}\t->\t{two}\t[{' '.join(at)}]")
    print(f"{sum(len(p) for p in grouped.values())} differences in {len({key for key, _ in grouped})} entities; "
          f"phases {len(base['order'])} and {len(head['order'])}")
    return 1 if grouped else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="what", required=True)
    one = sub.add_parser("dump")
    one.add_argument("--root", required=True)
    one.add_argument("--house", required=True, choices=sorted(HOUSES))
    one.add_argument("--config", required=True)
    one.add_argument("--out", required=True)
    one.add_argument("--walk", choices=("day", "once", "off"), default="day")
    one.add_argument("--to", choices=sorted(HOUSES), help="then change the options to this house's")
    one.add_argument("--owner", action="store_true", help="a person turns entities on and off and renames some")
    one.add_argument("--later", type=float, default=1.0, help="hours between the stored run and this one")
    one.add_argument("--pref-off", action="store_true", help="'Enable newly added entities' is off for the entry")
    one.add_argument("--no-prices", action="store_true", help="the first refresh finds no price")
    one.add_argument("--other-day", action="store_true", help="each plan is made for other hours ahead")
    two = sub.add_parser("compare")
    two.add_argument("base")
    two.add_argument("head")
    two.add_argument("--room", type=int, default=110)
    args = parser.parse_args()
    if args.what == "compare":
        with open(args.base, encoding="utf-8") as a, open(args.head, encoding="utf-8") as b:
            return report(json.load(a), json.load(b), args.room)
    args.root = os.path.abspath(args.root)
    os.makedirs(args.config, exist_ok=True)
    link = os.path.join(args.config, "custom_components")
    if os.path.islink(link):
        os.unlink(link)
    os.symlink(os.path.join(args.root, "custom_components"), link)
    result = asyncio.run(walk(args))
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=1, sort_keys=True)
    last = result["phases"][result["order"][-1]]
    print(f"{args.house} {os.path.basename(args.root)}: {len(result['order'])} phases, {len(last['entities'])} entities, "
          f"set-ups {[x.rpartition('.')[2] for x in result['setups']]}, log lines {len(result['log'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
