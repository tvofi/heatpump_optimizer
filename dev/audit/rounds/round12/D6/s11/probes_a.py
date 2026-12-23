"""D6-s11 list A: config/options flow sentences (quick setup, pre-fill, assistant, building) against code.

Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_a.py
Expected: one HOLDS/FAILS line per probe, 0 errored. FAILS marks the sentence(s) rows/a.tsv calls false.
Baseline 3b7bae2f; machine "4-CPU Linux container".
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_lib import probe, main

import asyncio, inspect, json
from datetime import datetime, timedelta, timezone

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import entity_registry as er, device_registry as dr
from heatpump_optimizer import (assistant, assistant_flow, config_flow as cf, const, device_prefill,
    external_heat, fault_log, mixing_valve, modbus_prefill, prefill_offer, presets, quick_setup,
    quiet_windows, silent_mode, wood_fuel)
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, dhw_enabled_from_config

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 6))
NB = json.load(open(os.path.join(ROOT, "custom_components/heatpump_optimizer/translations/nb.json")))
run = asyncio.run
CREDS = {"name": "H", const.CONF_TIBBER_TOKEN: "t", const.CONF_WEATHER_ENTITY: "weather.home"}
QA = dict(cf._QUESTIONNAIRE_DEFAULTS)


def flow_new(data=None, hass=None):
    f = cf.HeatPumpOptimizerConfigFlow()
    f.hass = hass or FakeHass()
    f._data.update(data or {})
    return f


def opt_flow(data=None, options=None, states=None):
    entry = FakeEntry(data={**CREDS, **(data or {})}, options=dict(options or {}))
    hass = FakeHass(states=states or {})
    hass.config_entries.entries.append(entry)
    f = cf.HeatPumpOptimizerOptionsFlow(entry)
    f.hass = hass
    return f, entry, hass


def keys(res):
    out = {}
    def walk(schema):
        for m, v in schema.schema.items():
            inner = getattr(v, "schema", None)
            if hasattr(inner, "schema") and isinstance(getattr(inner, "schema"), dict):
                walk(inner)
            else:
                out[str(getattr(m, "schema", m))] = (getattr(m, "description", None) or {}).get("suggested_value")
    walk(res["data_schema"])
    return out


def seed_device(hass, rows, platform):
    dr.async_get(hass).add("dev", name="Pump")
    reg = er.async_get(hass)
    for eid, uid, name, cls, unit, state in rows:
        reg.add(eid, unique_id=uid, device_id="dev", platform=platform, original_name=name,
                original_device_class=cls, unit_of_measurement=unit)
        attrs = {"friendly_name": "Pump " + name}
        if unit:
            attrs["unit_of_measurement"] = unit
        if cls:
            attrs["device_class"] = cls
        hass.states.set(eid, FakeState(state, attributes=attrs))


TUYA = [
    ("sensor.pump_t4", "pump_T4", "Outdoor ambient temperature T4", "temperature", "°C", "-3"),
    ("sensor.pump_tin", "pump_Tin", "Heat exchanger inlet water temperature Tin", "temperature", "°C", "30"),
    ("sensor.pump_tank", "pump_temp_current_f", "DHW tank temperature", "temperature", "°C", "48"),
    ("sensor.pump_t1", "pump_temp_current", "Outlet water temperature T1", "temperature", "°C", "35"),
    ("switch.pump_night", "pump_night_mode", "Night Mode (Silent)", None, None, "off"),
    ("number.pump_dhwset", "pump_DHWSET", "DHW setpoint", None, "°C", "50"),
    ("binary_sensor.pump_fault", "pump_fault", "Fault Alarm", "problem", None, "off"),
    ("sensor.pump_fault_desc", "pump_fault_description", "Fault Description", None, None, "OK"),
]
GENERIC = [
    ("number.pump_dhw_normal", "a1", "DHW normal setpoint", None, "°C", "50"),
    ("number.pump_dhw_eco", "a2", "DHW economic setpoint", None, "°C", "44"),
    ("number.pump_dhw_legionella", "a3", "DHW anti-legionella setpoint", None, "°C", "62"),
    ("sensor.pump_unit_capacity", "a4", "Unit capacity", "power", "kW", "12"),
    ("sensor.pump_compressor_frequency", "a5", "Actual compressor frequency", "frequency", "Hz", "40"),
]


def wizard_prefill(rows, platform, data=None):
    """Second screen of the setup wizard's device pre-fill: (flow, preview form)."""
    async def go():
        f = flow_new({**CREDS, **(data or {})})
        seed_device(f.hass, rows, platform)
        await f.async_step_device_prefill(None)
        return f, await f.async_step_device_prefill({"prefill_device": "dev"})
    return run(go())


def pkg_states(dhw_tank="48"):
    raw = {404: ("0194h", "520"), 405: ("0195h", "600"), 406: ("0196h", "420"), 518: ("0206h", str(22 * 256)),
           519: ("0207h", str(6 * 256)), 601: ("0259h", "7"), 711: ("02c7h", str(0b11111110)),
           712: ("02c8h", str(5 * 256 + 30)), 713: ("02c9h", str(7 * 256)), 714: ("02cah", str((1 << 7) | (1 << 1))),
           4109: ("100dh", "0")}
    s = {f"sensor.hp_gchv_r{a}_{h}": FakeState(v) for a, (h, v) in raw.items()}
    for eid, v in [("sensor.hp_unit_capacity", "14"), ("sensor.hp_outdoor_air_temperature", "-3"),
                   ("sensor.hp_dhw_tank_temperature", dhw_tank), ("sensor.hp_leaving_water_temperature_t1", "35"),
                   ("sensor.hp_entering_water_temperature_tw_in", "30"), ("sensor.hp_actual_compressor_frequency", "40"),
                   ("binary_sensor.hp_night_mode_frequency_reduction_active", "off"), ("binary_sensor.hp_alarm", "off")]:
        s[eid] = FakeState(v)
    return s


def pkg(current=None):
    st = pkg_states()
    snap = modbus_prefill.snapshot(st.get, modbus_prefill.candidates("hp"))
    return modbus_prefill.infer(snap, current or {}), snap


# ---- building questionnaire -------------------------------------------------
def D(**kw):
    return presets.derive(presets.BuildingPreset(**kw))


@probe
def questionnaire_units():
    sch = cf._questionnaire_fields({})
    units = [getattr(v, "config", {}).get("unit_of_measurement") for v in sch.values()]
    return "kWh/°C" not in units, f"fields={[str(k.schema) for k in sch]} units={units}"


@probe
def presets_start_values_and_learner():
    f = flow_new()
    run(f.async_step_building_describe(dict(QA)))
    d = f._data
    base = ThermalParameters.from_config(d)
    scaled = ThermalModel(base)
    has = "house_heat_loss_scale" in {x for x in assistant._BRIEF_PATH_TABLE for x in [x.key]}
    from heatpump_optimizer import coordinator
    src = inspect.getsource(coordinator)
    ok = d["house_thermal_mass"] > 0 and "house_heat_loss_scale" in src and has
    return ok, f"source: derived {d['house_heat_loss_coefficient']} stored; coordinator learns house_heat_loss_scale on top={ok}"


@probe
def heavy_structure_more_mass():
    m = {s: D(structure=s) for s in presets.STRUCTURES}
    tot = {s: round(v["house_thermal_mass"] + v["slab_thermal_mass"], 2) for s, v in m.items()}
    return tot["masonry"] > tot["concrete_slab"] > tot["timber_crawlspace"], str(tot)


@probe
def era_sets_loss():
    l = [D(era=e)["house_heat_loss_coefficient"] for e in presets.ERAS]
    return l == sorted(l, reverse=True) and len(set(l)) == 5, str(l)


@probe
def foundation_loss_and_mass():
    v = {f: D(foundation=f, structure="masonry", two_zone=False) for f in presets.FOUNDATIONS}
    loss = {k: x["house_heat_loss_coefficient"] for k, x in v.items()}
    mass = {k: x["house_thermal_mass"] + x["slab_thermal_mass"] for k, x in v.items()}
    return (loss["crawlspace"] > loss["none"] and loss["heated_basement"] > loss["none"]
            and mass["heated_basement"] > mass["none"]), f"loss={loss} mass={mass}"


@probe
def area_scales_everything():
    a, b = D(heated_area_m2=100, two_zone=True), D(heated_area_m2=200, two_zone=True)
    r = {k: round(b[k] / a[k], 2) for k in a if a[k] and k not in ("upper_floor_area_ratio", "radiator_power_fraction", "heating_response_hours")}
    return all(1.8 <= x <= 2.2 for x in r.values()), str(r)


@probe
def emitter_response_times():
    h = presets._EMITTER_RESPONSE_HOURS
    rad = presets.response_hours(presets.BuildingPreset(lower_emitter="radiators"))
    fl = presets.response_hours(presets.BuildingPreset(lower_emitter="floor"))
    return rad < 1 and fl >= 1, f"radiators={rad*60:.0f} min floor={fl} h {h}"


@probe
def upper_emitter_two_zone_only():
    a, b = D(two_zone=True, upper_emitter="floor"), D(two_zone=True, upper_emitter="radiators")
    c, d = D(two_zone=False, upper_emitter="floor"), D(two_zone=False, upper_emitter="radiators")
    diff = [k for k in a if a[k] != b[k]]
    return ("upper_floor_thermal_mass" in diff and "radiator_power_fraction" in diff and c == d), f"two-zone differs {diff}; one-zone equal={c == d}"


@probe
def single_zone_lower_emitter():
    c = D(two_zone=False, lower_emitter="floor"); d = D(two_zone=False, lower_emitter="radiators")
    e = D(two_zone=False, lower_emitter="floor", upper_emitter="floor")
    return c != d and c == e, f"floor={c['slab_thermal_mass']} rad={d['slab_thermal_mass']} upper-ignored={c == e}"


@probe
def heated_slab_bigger_store():
    a, b = D(lower_emitter="floor"), D(lower_emitter="radiators")
    return a["slab_thermal_mass"] > 3 * b["slab_thermal_mass"], f"{a['slab_thermal_mass']} vs {b['slab_thermal_mass']}"


@probe
def extras_three_nameplate_fields():
    r = run(flow_new(CREDS).async_step_building_extras(None))
    k = sorted(keys(r))
    return k == sorted([const.CONF_HEAT_PUMP_COP_NOMINAL, const.CONF_HEAT_PUMP_MAX_POWER, const.CONF_HEAT_PUMP_MIN_POWER]), str(k)


@probe
def derived_reviewable_in_options():
    f = flow_new()
    run(f.async_step_building_describe(dict(QA)))
    derived = set(presets.derive(presets.preset_from_config(QA, {}))) - {"heating_response_hours"}
    rows = {r.key for r in cf._OPTION_FIELDS if r.step.startswith("thermal_model")}
    return derived <= rows, f"derived={sorted(derived)} missing={sorted(derived - rows)}"


@probe
def cop_is_heat_per_electricity():
    p = ThermalParameters.from_config({const.CONF_HEAT_PUMP_COP_NOMINAL: 4.0})
    q = ThermalParameters.from_config({const.CONF_HEAT_PUMP_COP_NOMINAL: 2.0})
    a, b = ThermalModel(p).compute_cop(7.0), ThermalModel(q).compute_cop(7.0)
    return abs(a / b - 2.0) < 1e-6, f"cop(7C) nominal4={a:.2f} nominal2={b:.2f}"


@probe
def max_power_is_electric_cap():
    from heatpump_optimizer import optimizer
    p = ThermalParameters.from_config({const.CONF_HEAT_PUMP_MAX_POWER: 7.0, const.CONF_HEAT_PUMP_MIN_POWER: 2.0})
    src = inspect.getsource(optimizer)
    ok = p.max_electrical_power == 7.0 and "max_electrical_power" in src and p.min_electrical_power == 2.0 and "min_electrical_power" in src
    return ok, f"source: optimizer bounds plan power by params.max_electrical_power={p.max_electrical_power}, floor min_electrical_power={p.min_electrical_power}"


# ---- quick setup -------------------------------------------------------------
@probe
def quick_setup_derives_and_prefill_next():
    async def go():
        f = flow_new(CREDS)
        r = await f.async_step_quick_setup({**QA})
        empty = await f.async_step_device_prefill({})
        return r, empty, f._data
    r, empty, d = run(go())
    return (r["step_id"] == "device_prefill" and "prefill_device" in keys(r) and empty["step_id"] == "finish_setup"
            and d[const.CONF_BUILDING_PRESET_ENABLED]), f"next={r['step_id']} fields={list(keys(r))} empty->{empty['step_id']}"


@probe
def quick_setup_unset_keep_defaults():
    d = quick_setup.derive({})
    p = ThermalParameters.from_config(d)
    return (const.CONF_BUFFER_TANK_VOLUME not in d and const.CONF_WOOD_TANK_VOLUME not in d
            and p.buffer_tank_volume == const.DEFAULT_BUFFER_TANK_VOLUME), f"written={sorted(d)}"


@probe
def two_zone_toggle():
    on = quick_setup.derive({"two_zone": True}); off = quick_setup.derive({"two_zone": False})
    a = ThermalParameters.from_config(on).two_zone_enabled; b = ThermalParameters.from_config(off).two_zone_enabled
    return a and not b and "slab_thermal_mass" in on and "lower_floor_thermal_mass" in on, f"on={a} off={b}"


@probe
def buffer_store_volumes():
    on = quick_setup.derive({"buffer_tank": True}).get(const.CONF_BUFFER_TANK_VOLUME)
    return on == 500.0 and const.DEFAULT_BUFFER_TANK_VOLUME == 35.0 and 35.0 < const.BUFFER_STORE_MIN_VOLUME <= on, f"yes={on} default={const.DEFAULT_BUFFER_TANK_VOLUME} store_min={const.BUFFER_STORE_MIN_VOLUME}"


@probe
def buffer_store_needs_valve():
    mode = sorted(mixing_valve.THROTTLING_MODES)[0]
    a = ThermalParameters(buffer_tank_volume=500.0).buffer_is_store
    b = ThermalParameters(buffer_tank_volume=500.0, mixing_valve_mode=mode).buffer_is_store
    return not a and b, f"500L no valve store={a}; throttling {mode} store={b}"


@probe
def dhw_default_on():
    d = quick_setup.derive({})
    return d[const.CONF_DHW_ENABLED] is True and quick_setup.derive({"dhw_tank": False})[const.CONF_DHW_ENABLED] is False, f"default dhw_enabled={d[const.CONF_DHW_ENABLED]}"


@probe
def wood_yes_enables():
    d = quick_setup.derive({"wood_furnace": True})
    return wood_fuel.wood_furnace_on(d), f"wood_furnace_on={wood_fuel.wood_furnace_on(d)}"


@probe
def wood_yes_records_settings():
    async def go():
        f = flow_new(CREDS)
        await f.async_step_quick_setup({**QA, "wood_furnace": True})
        await f.async_step_device_prefill({})
        r = await f.async_step_setup_overview({})
        return r
    r = run(go())
    stored = {**r["data"], **r["options"]}
    wood = sorted(k for k in stored if "wood" in k or "external_heat" in k)
    return any(k != const.CONF_WOOD_FURNACE_ENABLED for k in wood), f"created entry's wood keys after 'yes' = {wood} (no wood type/packing/efficiency)"


@probe
def fire_planning_needs_valve():
    """Holds only if, with no throttling valve, the plan cannot see the fire's heat."""
    p = ThermalParameters.from_config({const.CONF_EXTERNAL_HEAT_ENABLED: True, const.CONF_WOOD_FURNACE_ENABLED: True})
    det = external_heat.ExternalHeatDetector(external_heat.ExternalHeatConfig(enabled=True))
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(4):
        det.update(external_heat.ExternalHeatObservation(now=t + timedelta(minutes=15 * i), dhw_temp=40.0 + 3 * i,
                   buffer_temp=30.0 + 3 * i, outlet_temp=45.0, wood_top=70.0, wood_bottom=60.0,
                   hp_tank_temp=30.0 + 3 * i, space_demand_kw=3.0, plant=p))
    fc = det.forecast_free_heat(4, 0.25)
    src = inspect.getsource(sys.modules["heatpump_optimizer.coordinator"].HeatPumpOptimizerCoordinator._external_heat_forecast)
    seen = det.suppressing and max(fc) > 0 and "valve" not in src.replace("value", "")
    return not seen, (f"mixing_valve_mode={p.mixing_valve_mode!r} (not throttling): suppressing={det.suppressing} "
                      f"free-heat forecast={[round(x, 2) for x in fc]} handed to the solve with no valve gate")


@probe
def pump_standdown_needs_detection():
    det = external_heat.ExternalHeatDetector(external_heat.ExternalHeatConfig(enabled=False))
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(4):
        det.update(external_heat.ExternalHeatObservation(now=t + timedelta(minutes=15 * i), dhw_temp=40.0 + 3 * i, buffer_temp=30.0 + 3 * i))
    off = det.suppressing
    det2 = external_heat.ExternalHeatDetector(external_heat.ExternalHeatConfig(enabled=True))
    for i in range(4):
        det2.update(external_heat.ExternalHeatObservation(now=t + timedelta(minutes=15 * i), dhw_temp=40.0 + 3 * i, buffer_temp=30.0 + 3 * i))
    lbl = "Registrer vedkjel eller annen varmekilde"
    return (not off) and det2.suppressing and lbl in json.dumps(NB["options"]["step"]["building"], ensure_ascii=False), f"off={off} on={det2.suppressing} label present"


@probe
def wood_probes_below_toggle():
    r = run(flow_new(CREDS).async_step_quick_setup(None))
    k = list(keys(r))
    return k.index(const.CONF_WOOD_TANK_TOP_ENTITY) > k.index("wood_buffer_tank"), str(k)


@probe
def two_tank_needs_only_probe_and_valve():
    mode = sorted(mixing_valve.THROTTLING_MODES)[0]
    base = quick_setup.derive({"wood_furnace": True, "wood_buffer_tank": True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.top"})
    base["mixing_valve_mode"] = mode
    p = ThermalParameters.from_config(base)
    return p.two_tank_modelled, (f"probe + valve {mode} on a quick-setup house with two_zone off: layout={p.topology_layout} "
                                 f"two_tank_modelled={p.two_tank_modelled} (needs two zones too)")


@probe
def wood_energy_formula():
    def e(top, bottom):
        det = external_heat.ExternalHeatDetector(external_heat.ExternalHeatConfig(enabled=False, wood_tank_volume_l=1000))
        det.update(external_heat.ExternalHeatObservation(now=datetime(2026, 1, 1, tzinfo=timezone.utc), wood_top=top, wood_bottom=bottom, hp_tank_temp=30.0))
        return det.state.wood_energy_kwh
    k = external_heat.WATER_SPECIFIC_HEAT * 1000
    a = e(70, 50)
    return abs(a - (60 - 32) * k) < 1e-6, f"kWh={a:.2f} = (avg 60 - (buffer 30 + 2)) * 1000 L"


@probe
def wood_top_only():
    f = external_heat.wood_mean_temperature
    return f(70.0, None) == 65.0 and f(None, 50.0) is None, f"top-only={f(70.0, None)} bottom-only={f(None, 50.0)}"


# ---- device / modbus pre-fill ------------------------------------------------
@probe
def quick_path_prefill_without_device():
    async def go():
        f = flow_new(CREDS)
        return await f.async_step_quick_setup({**QA}), f
    r, f = run(go())
    n = len(prefill_offer.offered(cf._records_by_device(f.hass)))
    shown = r["step_id"] == "device_prefill"
    return not (shown and n == 0), f"page '{r['step_id']}' shown with {n} qualifying heat pump devices in the install"


@probe
def prefill_preview_then_write():
    async def go():
        f, r = wizard_prefill(TUYA, "tuya_heat_pump")
        return f, r
    async def go2():
        f = flow_new(CREDS); seed_device(f.hass, TUYA, "tuya_heat_pump")
        await f.async_step_device_prefill(None)
        r = await f.async_step_device_prefill({"prefill_device": "dev"})
        before = dict(f._data)
        sub = {k: v for k, v in keys(r).items() if v is not None}
        sub.pop(const.CONF_DHW_SETPOINT)
        nxt = await f.async_step_device_prefill(sub)
        return r, before, f._data, nxt
    r, before, after, nxt = run(go2())
    ok = before == CREDS and const.CONF_OUTDOOR_TEMP_ENTITY in after and const.CONF_DHW_SETPOINT not in after and nxt["step_id"] == "finish_setup"
    return ok, f"before submit data unchanged={before == CREDS}; cleared field written={const.CONF_DHW_SETPOINT in after}; next={nxt['step_id']}"


@probe
def prefill_empty_skips():
    async def go():
        f = flow_new(CREDS)
        await f.async_step_device_prefill(None)
        return await f.async_step_device_prefill({}), f._data
    r, d = run(go())
    return r["step_id"] == "finish_setup" and d == CREDS, r["step_id"]


@probe
def found_counts_entities():
    f, r = wizard_prefill(TUYA, "tuya_heat_pump")
    n = r["description_placeholders"]["found"]
    return n == str(len(TUYA)), f"found={n} of {len(TUYA)} device entities read"


@probe
def heater_register_seven():
    note = modbus_prefill.notes(modbus_prefill.snapshot(pkg_states().get, modbus_prefill.candidates("hp")))
    src = inspect.getsource(modbus_prefill)
    lbl = NB["options"]["step"]["entities_pump"]["title"]
    return lbl == "Varmepumpetelemetri" and note["backup_heater_type"] == "7", f"notes={note}; page title={lbl}; meaning of value 7 not decided by any code"


@probe
def name_and_source_placeholders():
    f, r = wizard_prefill(TUYA, "tuya_heat_pump")
    g, s = wizard_prefill(GENERIC, "localtuya")
    a, b = r["description_placeholders"], s["description_placeholders"]
    return (a["matched_sources"] == "tuya_heat_pump" and "->" in b["name_matched"] and b["matched_sources"] == "–"), f"tabled={a['matched_sources']} named={b['name_matched'][:90]}"


@probe
def mapping_by_table_or_name():
    recs = [device_prefill.EntityRecord("tuya_heat_pump", u, e, n, None, c, un) for e, u, n, c, un, _ in TUYA]
    t = device_prefill.resolve_with_fallback(recs)
    recs = [device_prefill.EntityRecord("localtuya", u, e, n, None, c, un) for e, u, n, c, un, _ in GENERIC]
    g = device_prefill.resolve_with_fallback(recs)
    a, b = set(t.source.values()), set(g.source.values())
    return "tuya_heat_pump" in a and a <= {"tuya_heat_pump", device_prefill.name_match.SOURCE} and b == {device_prefill.name_match.SOURCE}, f"tabled sources={a} roles={sorted(t.roles)}; untabled sources={b}"


@probe
def wizard_dhw_setpoint_register():
    f, r = wizard_prefill(TUYA, "tuya_heat_pump")
    v = keys(r).get(const.CONF_DHW_SETPOINT)
    return v == 5.0, f"setup-wizard field suggests {v} from number.pump_dhwset state 50 (scale 1.0; no register 0194H, not times 0.1)"


def _named_check(key, state_value):
    f, r = wizard_prefill(GENERIC, "localtuya")
    return keys(r).get(key)


@probe
def wizard_dhw_min_register():
    v = _named_check(const.CONF_DHW_MIN_TEMP, "44")
    return v == 4.4, f"setup-wizard suggests {v} from name-matched number 'DHW economic setpoint' state 44 (not register 0196H times 0.1)"


@probe
def wizard_legionella_register():
    v = _named_check(const.CONF_DHW_LEGIONELLA_TEMP, "62")
    return v == 6.2, f"setup-wizard suggests {v} from name-matched number state 62 (not register 0195H times 0.1)"


@probe
def wizard_capacity_register():
    f, r = wizard_prefill(GENERIC, "localtuya")
    v = keys(r).get(const.CONF_HEAT_PUMP_MAX_POWER)
    ph = r["description_placeholders"]["name_matched"]
    return "unit_capacity" not in ph, f"setup-wizard suggests {v} = 12/3.5 from a NAME-matched power sensor, not the pump's register: {ph[-70:]}"


@probe
def package_compressor_sensor():
    f, r = wizard_prefill(GENERIC, "localtuya")
    v = keys(r).get(const.CONF_COMPRESSOR_FREQ_SENSOR)
    return v is None or v.startswith("sensor.hp_"), f"setup wizard (device pick only, no package) suggests {v}, a name-matched device sensor"


@probe
def wizard_night_mode_active_sensor():
    f, r = wizard_prefill(TUYA, "tuya_heat_pump")
    v = keys(r).get(const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY)
    return bool(v) and v.startswith("binary_sensor."), f"setup wizard suggests {v}, the Tuya Night Mode control switch, not an 'active' sensor"


@probe
def package_registers_scaled():
    s, snap = pkg()
    ok = (s[const.CONF_DHW_SETPOINT], s[const.CONF_DHW_MIN_TEMP], s[const.CONF_DHW_LEGIONELLA_TEMP]) == (52.0, 42.0, 60.0)
    hexs = [f"{a:04X}" for a in (404, 406, 405)]
    return ok and hexs == ["0194", "0196", "0195"], f"404/406/405 -> 52/42/60 {hexs}"


@probe
def package_dhw_schedule():
    s, _ = pkg()
    st = pkg_states(); st["sensor.hp_gchv_r711_02c7h"] = FakeState("0")
    none = modbus_prefill.infer(modbus_prefill.snapshot(st.get, modbus_prefill.candidates("hp")), {})
    return s[const.CONF_DHW_WINDOWS] == "05:30-07:00" and const.CONF_DHW_WINDOWS not in none and f"{712:04X}/{713:04X}" == "02C8/02C9", f"window={s[const.CONF_DHW_WINDOWS]} none-when-no-day={const.CONF_DHW_WINDOWS not in none}"


@probe
def storing_window_turns_on_dhw():
    async def go():
        f, entry, hass = opt_flow(data={const.CONF_DHW_ENABLED: False}, states=pkg_states())
        await f.async_step_modbus_prefill(None)
        r = await f.async_step_modbus_prefill({"modbus_prefill_prefix": "hp"})
        await f.async_step_modbus_prefill({const.CONF_DHW_WINDOWS: keys(r)[const.CONF_DHW_WINDOWS]})
        return {**entry.data, **entry.options}
    cfg = run(go())
    on = dhw_enabled_from_config(cfg)
    return on, (f"entry with dhw_enabled=False (quick setup 'DHW tank' off) after keeping the window: "
                f"windows={cfg.get(const.CONF_DHW_WINDOWS)} dhw planning={on}")


@probe
def legionella_interval():
    s, _ = pkg()
    return s[const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS] == 3.0 and f"{714:04X}" == "02CA", f"2 days -> {s[const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS]}"


@probe
def night_window_registers():
    s, _ = pkg()
    return s[const.CONF_SILENT_MODE_WINDOWS] == "22:00-06:00" and f"{518:04X}{519:04X}" == "02060207", s[const.CONF_SILENT_MODE_WINDOWS]


@probe
def silent_share_and_one():
    c = silent_mode.ceiling_kw(0.8, 5.0)
    none = silent_mode.caps(datetime(2026, 1, 1, tzinfo=timezone.utc), 4, 1.0, silent_mode.parse_windows("00:00-04:00"), 1.0, 5.0)
    return c == 4.0 and none is None, f"0.8*5={c}; fraction 1.0 caps={none}"


@probe
def silent_slider_floor():
    w = cf._prefill_row(const.CONF_SILENT_MODE_FRACTION).widget.config
    return w["min"] == const.CAPACITY_FLOOR_FRACTION > 0 and silent_mode.ceiling_kw(0.0, 5.0) == 3.0, f"slider min={w['min']} floor={const.CAPACITY_FLOOR_FRACTION}"


@probe
def capacity_over_cop():
    a, _ = pkg({const.CONF_HEAT_PUMP_COP_NOMINAL: 2.0})
    return a[const.CONF_HEAT_PUMP_MAX_POWER] == 7.0, f"14 kW / COP 2 = {a[const.CONF_HEAT_PUMP_MAX_POWER]}"


@probe
def flow_suggestions():
    s, _ = pkg()
    two, _ = pkg({const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON})
    return (s[const.CONF_SPACE_SETPOINT_UNIT] == "flow" and f"{4109:04X}" == "100D" and const.CONF_MIXING_VALVE_WRITE_TARGET_KIND not in s
            and two[const.CONF_MIXING_VALVE_WRITE_TARGET_KIND] == "flow"), f"unit={s[const.CONF_SPACE_SETPOINT_UNIT]}; target one-zone none, two-zone flow"


@probe
def sensor_slots_only_while_empty():
    s, _ = pkg()
    slots = [const.CONF_OUTDOOR_TEMP_ENTITY, const.CONF_DHW_TEMP_ENTITY, const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
             const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
             const.CONF_HEAT_PUMP_FAULT_ENTITY, const.CONF_COMPRESSOR_FREQ_SENSOR]
    full, _ = pkg({k: "x.y" for k in slots})
    ft = modbus_prefill.infer({const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ("sensor.a", "OK", 1.0)}, {const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.b"]})
    want = {const.CONF_OUTDOOR_TEMP_ENTITY: "outdoor_air", const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "leaving_water_temperature_t1",
            const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "tw_in", const.CONF_DHW_TEMP_ENTITY: "dhw_tank"}
    return (all(k in s for k in slots) and not any(k in full for k in slots) and not ft and all(v in s[k] for k, v in want.items())
            and s[const.CONF_HEAT_PUMP_FAULT_ENTITY] == "binary_sensor.hp_alarm"), f"suggested {len([k for k in slots if k in s])}/7 empty; set slots re-suggested: {[k for k in slots if k in full]}"


@probe
def fault_freezes_learning():
    from heatpump_optimizer import pump_signals, duty_switch
    a = inspect.getsource(pump_signals)
    b = inspect.getsource(duty_switch)
    ok = "FREEZE_FAULT" in a and '("fault", self.fault)' in b and const.DEFAULT_FAULT_HOLD is True
    return ok, f"source: pump_signals freeze reason FREEZE_FAULT; duty_switch discard reason 'fault'={ok}"


@probe
def fault_record_codes():
    src = inspect.getsource(fault_log)
    doc = inspect.getsource(sys.modules["heatpump_optimizer.fault_log"].code_text)
    from heatpump_optimizer import diagnostics
    ok = "fault_log" in inspect.getsource(diagnostics) and all(w in src for w in ("start", "end", "code"))
    return ok, "source: diagnostics includes fault_log view (code, start, end rows)"


@probe
def options_prefill_keep_or_clear():
    async def go():
        f, entry, hass = opt_flow(states=pkg_states())
        r0 = await f.async_step_modbus_prefill(None)
        r = await f.async_step_modbus_prefill({"modbus_prefill_prefix": "hp"})
        before = dict(entry.options)
        sug = {k: v for k, v in keys(r).items() if v is not None and k != const.CONF_AFTER_SAVE}
        dropped = const.CONF_DHW_SETPOINT
        sug.pop(dropped)
        sug[const.CONF_SILENT_MODE_FRACTION] = 0.8
        await f.async_step_modbus_prefill(sug)
        return r0, r, before, entry.options, dropped
    r0, r, before, after, dropped = run(go())
    return ({"prefill_device", "modbus_prefill_prefix"} <= set(keys(r0)) and before == {} and dropped not in after
            and const.CONF_DHW_WINDOWS in after), f"written={sorted(after)}"


@probe
def nothing_about_house():
    s, _ = pkg({const.CONF_TWO_ZONE_MODE: "on"})
    house = {r.key for r in cf._OPTION_FIELDS if r.step in ("building_preset", "building")} | set(cf._QUESTIONNAIRE_DEFAULTS)
    hit = sorted(set(s) & (house - {const.CONF_MIXING_VALVE_WRITE_TARGET_KIND}))
    return not hit, f"suggested={sorted(s)} house keys={hit}"


@probe
def device_wins_prefix_default():
    async def go():
        f, entry, hass = opt_flow(states=pkg_states())
        await f.async_step_modbus_prefill(None)
        r = await f.async_step_modbus_prefill({"modbus_prefill_prefix": ""})
        g, e2, h2 = opt_flow(states=pkg_states())
        seed_device(h2, TUYA, "tuya_heat_pump")
        await g.async_step_modbus_prefill(None)
        s = await g.async_step_modbus_prefill({"prefill_device": "dev", "modbus_prefill_prefix": "hp"})
        return keys(r), keys(s)
    a, b = run(go())
    return (a.get(const.CONF_OUTDOOR_TEMP_ENTITY) == "sensor.hp_outdoor_air_temperature"
            and b.get(const.CONF_OUTDOOR_TEMP_ENTITY) == "sensor.pump_t4"), f"blank device -> prefix; device -> {b.get(const.CONF_OUTDOOR_TEMP_ENTITY)}"


@probe
def prefix_saved_only_if_found():
    async def go(prefix):
        f, entry, hass = opt_flow(states={k.replace(".hp_", ".zz_"): v for k, v in pkg_states().items()})
        await f.async_step_modbus_prefill(None)
        r = await f.async_step_modbus_prefill({"modbus_prefill_prefix": prefix})
        await f.async_step_modbus_prefill({})
        return entry.options.get(const.CONF_MODBUS_PREFILL_PREFIX)
    a, b = run(go("zz")), run(go("qq"))
    ids = modbus_prefill.candidates("hp")[const.CONF_OUTDOOR_TEMP_ENTITY].entity_ids
    return a == "zz" and b is None and ids == ("sensor.hp_outdoor_air_temperature",), f"found zz saved={a}; missing qq saved={b}; {ids}"


@probe
def offer_switch():
    async def go(on):
        f = flow_new(CREDS)
        seed_device(f.hass, TUYA, "tuya_heat_pump")
        f.hass.config_entries.entries.append(FakeEntry(data={}, options={const.CONF_PREFILL_OFFER: on} if on else {}))
        return (await f.async_step_user_sensors({}))["step_id"]
    async def stored():
        f, entry, hass = opt_flow(states=pkg_states())
        await f.async_step_modbus_prefill(None)
        await f.async_step_modbus_prefill({"modbus_prefill_prefix": "hp", const.CONF_PREFILL_OFFER: True})
        await f.async_step_modbus_prefill({})
        return entry.options.get(const.CONF_PREFILL_OFFER)
    a, b, c = run(go(True)), run(go(False)), run(stored())
    return a == "device_prefill" and b == "finish_setup" and c is True and const.DEFAULT_PREFILL_OFFER is False, f"on->{a} off->{b} stored={c} default={const.DEFAULT_PREFILL_OFFER}"


# ---- assistant ---------------------------------------------------------------
def answer(items):
    return json.dumps({"format": "hpo-suggest/1", "items": items})


@probe
def assistant_setup_paste():
    async def go():
        f = flow_new(CREDS)
        shown = await f.async_step_assistant_setup(None)
        back = await f.async_step_assistant_setup({"assistant_answer": ""})
        many = await f.async_step_assistant_setup({"assistant_answer": answer([{"key": "two_zone", "value": True, "reason": ""}] * 13)})
        temps = assistant.parse_setup_answer(answer([{"key": const.CONF_DHW_SETPOINT, "value": 55, "reason": ""}]))
        ok = await f.async_step_assistant_setup({"assistant_answer": answer([{"key": "two_zone", "value": True, "reason": "x"}])})
        return shown, back, many, temps, ok, f._data
    shown, back, many, temps, ok, data = run(go())
    return (back["step_id"] == "finish_setup" and many["errors"] and ok["step_id"] == "quick_setup" and keys(ok)["two_zone"] is True
            and data == CREDS and not temps.accepted), f"empty->{back['step_id']}; 13 items errors={many['errors']}; reply->{ok['step_id']}; nothing saved={data == CREDS}; temp accepted={temps.accepted}"


@probe
def assistant_suggestions_unchecked_truth():
    p = assistant.parse_setup_answer(answer([{"key": const.CONF_HEATED_AREA, "value": 999, "reason": "guess"}]))
    return bool(p.accepted), "parser checks type/range only; any in-range value (999 m2) is accepted"


@probe
def setup_brief_static_no_temps():
    f = flow_new({**CREDS, "secret_thing": "XYZZY"})
    r = run(f.async_step_assistant_setup(None))
    text = r["description_placeholders"]["summary"]
    return "XYZZY" not in text and "weather.home" not in text and "temperature" not in json.dumps(assistant.build_setup_brief()), f"prompt len={len(text)}; no entry data in it"


@probe
def ai_task_setup():
    async def go():
        f = flow_new(CREDS)
        sent = {}
        async def fake(hass, entity, instructions, ks):
            sent["i"] = instructions
            return answer([{"key": "two_zone", "value": True, "reason": ""}])
        real = assistant_flow.async_answer_from_ai_task
        assistant_flow.async_answer_from_ai_task = fake
        try:
            back = await f.async_step_assistant_setup_ai_task({"assistant_notes": "x"})
            shown = await f.async_step_assistant_setup_ai_task(None)
            r = await f.async_step_assistant_setup_ai_task({"ai_task_entity": "ai_task.a", "assistant_notes": "two floors 150 m2"})
        finally:
            assistant_flow.async_answer_from_ai_task = real
        return back, shown, r, sent["i"], f._data
    back, shown, r, sent, data = run(go())
    base = shown["description_placeholders"]["summary"]
    return (back["step_id"] == "finish_setup" and "two floors 150 m2" in sent and base.split("Brief JSON")[0] in sent
            and r["step_id"] == "quick_setup" and data == CREDS), f"empty entity->{back['step_id']}; notes in sent prompt; notes stored={'assistant_notes' in data}"


@probe
def tuning_never_temps():
    ks = [r.key for r in cf._OPTION_FIELDS if r.suggest]
    banned = [const.CONF_TARGET_TEMP, const.CONF_MIN_TEMP, const.CONF_MAX_TEMP, const.CONF_COMFORT_TEMP_DAY,
              const.CONF_COMFORT_TEMP_NIGHT, const.CONF_DHW_SETPOINT, const.CONF_DHW_MIN_TEMP,
              const.CONF_DHW_LEGIONELLA_TEMP, const.CONF_DHW_IDLE_MIN_TEMP]
    hit = sorted(set(ks) & set(banned))
    return not hit, f"suggestible comfort/DHW temperature keys={hit}"


@probe
def options_assistant():
    async def go():
        f, entry, hass = opt_flow()
        shown = await f.async_step_assistant(None)
        both = await f.async_step_assistant({"assistant_answer": "x", "ai_task_entity": "ai_task.a"})
        many = await f.async_step_assistant({"assistant_answer": answer([{"key": "price_weight", "value": 1.0, "reason": ""}] * 13)})
        rev = await f.async_step_assistant({"assistant_answer": answer([{"key": "price_weight", "value": 1.5, "reason": "r"}])})
        return shown, both, many, rev, dict(entry.options)
    shown, both, many, rev, opts = run(go())
    text = shown["description_placeholders"]["summary"]
    return (both["errors"] == {"base": "assistant_one_source"} and many["errors"] and "price_weight" in keys(rev)
            and opts == {} and CREDS[const.CONF_WEATHER_ENTITY] not in text and '"t"' not in text), f"both->{both['errors']}; 13->{many['errors']}; review fields={list(keys(rev))[:3]}; saved={opts}"


@probe
def ai_task_sends_prompt():
    async def go():
        f, entry, hass = opt_flow()
        sent = {}
        async def fake(h, entity, instructions, ks):
            sent["i"] = instructions; sent["e"] = entity
            return answer([])
        real = assistant_flow.async_answer_from_ai_task
        assistant_flow.async_answer_from_ai_task = fake
        try:
            shown = await f.async_step_assistant(None)
            await f.async_step_assistant({"ai_task_entity": "ai_task.a"})
        finally:
            assistant_flow.async_answer_from_ai_task = real
        return shown, sent
    shown, sent = run(go())
    return sent["i"] == shown["description_placeholders"]["summary"] and sent["e"] == "ai_task.a", "instructions equal the shown text, to the chosen entity"


# ---- options building / quick setup ------------------------------------------
@probe
def preset_page():
    async def go():
        f, entry, hass = opt_flow()
        _, off = await cf._preset_save(f, "building_preset", {**QA, const.CONF_BUILDING_PRESET_ENABLED: False}, {})
        _, on = await cf._preset_save(f, "building_preset", {**QA, const.CONF_BUILDING_PRESET_ENABLED: True}, {"house_thermal_mass": 99})
        return off, on
    off, on = run(go())
    rows = {r.key for r in cf._OPTION_FIELDS if r.step == "thermal_model"}
    title = NB["options"]["step"]["thermal_model"]["title"]
    return ("house_thermal_mass" not in off and on["house_thermal_mass"] != 99 and {"house_thermal_mass", "slab_thermal_mass", "house_heat_loss_coefficient"} <= rows
            and title == "Termisk modell (ekspert)"), f"off derives nothing; on overwrites mass={on['house_thermal_mass']} on page '{title}'"


@probe
def options_quick_setup():
    async def go(change):
        f, entry, hass = opt_flow()
        shown = await f.async_step_quick_setup(None)
        sub = {k: v for k, v in keys(shown).items() if v is not None}
        if change:
            sub[const.CONF_BUILDING_ERA] = "post_2005"
        await f.async_step_quick_setup(sub)
        return shown, dict(entry.options)
    shown, a = run(go(False))
    _, b = run(go(True))
    fresh = run(flow_new(CREDS).async_step_quick_setup(None))
    return (a == {} and "house_heat_loss_coefficient" in b and set(keys(fresh)) <= set(keys(shown))), f"untouched writes={a}; changed writes {len(b)} keys incl. derived"


@probe
def options_quick_no_prefill():
    async def go():
        f, entry, hass = opt_flow()
        r = await f.async_step_quick_setup({const.CONF_BUILDING_ERA: "post_2005"})
        return r
    r = run(go())
    title = NB["options"]["step"]["modbus_prefill"]["title"]
    return r.get("step_id") != "modbus_prefill" and title == "Forhåndsutfyll fra en varmepumpeenhet", f"after submit: {r.get('type')} {r.get('step_id')}; page title={title}"


if __name__ == "__main__":
    sys.exit(main())
