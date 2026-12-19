"""D12-k2 M2+M4 (flow): every optional entity slot omitted and mapped, through SETUP.

Metric (one line): per arm, the count of the 63 slots whose flow step fails the bar
  "the page saves (no error, create_entry / options written) AND the stored entry
  afterwards carries the slot exactly as the user left it" -- failures classed as
  `refused` (a save returned errors), `stale` (the slot was cleared but the in-force
  entry still carries an entity id), `dropped` (mapped but not stored), `invented`
  (another of the 63 slots gained a value nobody posted), `crash` (an exception).
Count key: the in-force config `{**entry.data, **entry.options}` the production flow
  wrote (config_flow:_in_force), never the posted payload.
Arms
  init_loo / init_solo  initial ConfigFlow user -> user_sensors -> finish_now ->
                        setup_overview -> create_entry, each first-screen slot omitted
                        from the rich first screen / mapped alone.
  reconf_clear          reconfigure: each first-screen slot cleared on the rich entry.
  opt_clear             options page owning the slot, rich entry, untouched post with
                        that slot cleared (HeatPumpOptimizerOptionsFlow._page).
  opt_loo               rich entry minus the slot from the start: every slot page
                        submitted untouched; a refusal on any page counts.
  opt_solo              minimal entry (no entity slot at all) plus the slot's plant
                        gate: the slot's page with only that slot posted.
  qs_clear              options Quick setup (async_step_quick_setup) with a stored
                        wood probe cleared (the two slots that page offers).
  ref                   null control: fully mapped rich entry, every slot page untouched.
Perturbation hooks: --perturb qs_baseline  (in-memory: the options quick-setup handler
  takes a probe absent from the post as cleared (None) and derive writes that clear);
  --perturb drop_clear_absent  (instrument control: config_flow._clear_absent stops nulling).
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/m2_flow.py [--arm A] [--perturb P] [-v]
Expected at baseline (counts exact, tolerance 0): ref_fail_pages=0; qs_null_*=0;
  init_qs_ok=4; init_loo_ok=13; init_solo_ok=13; reconf_clear_ok=13; opt_clear_stale=0,
  opt_clear_refused=10 (named dependency refusals), opt_clear_ok=108; opt_loo_refused=2 (price
  entity under entity source), opt_loo_invented=9 (one write of house_supply, cumulative over
  pages); opt_solo_refused=3, opt_solo_dropped=2, opt_solo_ok=58; qs_clear_stale=2,
  qs_clear_edit_stale=2.  --perturb qs_baseline: qs_clear_stale=0, qs_clear_edit_stale=0.
  --perturb drop_clear_absent (instrument control): opt_clear_stale=116.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: cloud linux container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, argparse, tempfile, time, traceback, resource
sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
from unittest import mock
import harness  # noqa: F401  (inserts paths)
from harness import FakeHass, FakeState, FakeEntry
import voluptuous as vol
from homeassistant.data_entry_flow import AbortFlow
from heatpump_optimizer import const as C
from heatpump_optimizer import config_flow as cf
from golden import _presented_fields, empty_section_payload, _nested_schema  # noqa: F401
import logging
logging.disable(logging.CRITICAL)

_T0P, _T0T = time.process_time(), time.thread_time()

ENTS = [ln.strip() for ln in """
CONF_AWAY_PRESENCE_ENTITY CONF_BUFFER_ROOM_TEMP_ENTITY CONF_BUFFER_TANK_TEMP_ENTITY
CONF_COMPRESSOR_FREQ_ENTITY CONF_COP_ENTITY CONF_DHW_DISINFECTION_SWITCH_ENTITY
CONF_DHW_HYSTERESIS_ENTITY CONF_DHW_INLET_ENTITY CONF_DHW_SETPOINT_ENTITY CONF_DHW_TEMP_ENTITY
CONF_ENERGY_ENTITY CONF_EXTERNAL_HEAT_ENTITY CONF_FLOOR_RETURN_TEMP_ENTITY CONF_FLOW_METER_ENTITY
CONF_GRID_FEE_ENTITY CONF_HEAT_CURVE_DISPLACE_ENTITY CONF_HEAT_ENERGY_ENTITY
CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY
CONF_HEAT_PUMP_DEFROST_ENTITY CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY CONF_HEAT_PUMP_DUTY_ENTITY
CONF_HEAT_PUMP_FAULT_ENTITY CONF_HEAT_PUMP_MODE_ENTITY CONF_HEAT_PUMP_ONLINE_ENTITY
CONF_HEAT_PUMP_RETURN_TEMP_ENTITY CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY CONF_HEAT_PUMP_SWITCH_ENTITY
CONF_HOLIDAY_CALENDAR_ENTITY CONF_HOUSE_FLOW_METER_ENTITY CONF_HOUSE_POWER_ENTITY
CONF_HOUSE_RETURN_TEMP_ENTITY CONF_HOUSE_SUPPLY_TEMP_ENTITY CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY
CONF_HYBRID_SOURCE_COST_ENTITY CONF_INDOOR_HUMIDITY_ENTITY CONF_INDOOR_TEMP_ENTITY
CONF_LOWER_FLOOR_TEMP_ENTITY CONF_MIXING_VALVE_TARGET_ENTITY CONF_MIXING_VALVE_WRITE_ENTITY
CONF_OUTDOOR_TEMP_ENTITY CONF_POWER_ENTITY CONF_PRICE_ENTITY CONF_PV_EXPORT_PRICE_ENTITY
CONF_PV_PRODUCTION_ENTITY CONF_ROOM_SOURCE_A_FLAG_ENTITY CONF_ROOM_SOURCE_A_POWER_ENTITY
CONF_ROOM_SOURCE_A_SURFACE_ENTITY CONF_ROOM_SOURCE_B_FLAG_ENTITY CONF_ROOM_SOURCE_B_POWER_ENTITY
CONF_ROOM_SOURCE_B_SURFACE_ENTITY CONF_SCENARIO_ENTITY CONF_SOLAR_RADIATION_ENTITY
CONF_SPACE_HYSTERESIS_ENTITY CONF_SPACE_PUMP_ENTITY CONF_SPACE_SETPOINT_ENTITY
CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY
CONF_THERMAL_POWER_ENTITY CONF_VALVE_OUTLET_TEMP_ENTITY CONF_VVC_PUMP_ENTITY
CONF_WOOD_TANK_BOTTOM_ENTITY CONF_WOOD_TANK_TOP_ENTITY
""".split()]
KEY = {n: getattr(C, n) for n in ENTS}
ALLKEYS = set(KEY.values())


def S(state, unit=None, **attrs):
    return FakeState(str(state), unit=unit, attributes=attrs or None)


# entity id and state per slot (domains chosen to fit each slot's selector)
EID = {
    "CONF_AWAY_PRESENCE_ENTITY": "person.owner", "CONF_BUFFER_ROOM_TEMP_ENTITY": "sensor.plant_room",
    "CONF_BUFFER_TANK_TEMP_ENTITY": "sensor.buffer", "CONF_COMPRESSOR_FREQ_ENTITY": "number.comp_freq",
    "CONF_COP_ENTITY": "sensor.cop", "CONF_DHW_DISINFECTION_SWITCH_ENTITY": "switch.legionella",
    "CONF_DHW_HYSTERESIS_ENTITY": "number.dhw_hyst", "CONF_DHW_INLET_ENTITY": "sensor.dhw_inlet",
    "CONF_DHW_SETPOINT_ENTITY": "number.dhw_set", "CONF_DHW_TEMP_ENTITY": "sensor.dhw",
    "CONF_ENERGY_ENTITY": "sensor.hp_energy", "CONF_EXTERNAL_HEAT_ENTITY": "binary_sensor.stove",
    "CONF_FLOOR_RETURN_TEMP_ENTITY": "sensor.floor_return", "CONF_FLOW_METER_ENTITY": "sensor.hp_flow",
    "CONF_GRID_FEE_ENTITY": "sensor.grid_fee", "CONF_HEAT_CURVE_DISPLACE_ENTITY": "number.displace",
    "CONF_HEAT_ENERGY_ENTITY": "sensor.hp_heat_energy", "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY": "binary_sensor.backup",
    "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY": "binary_sensor.cap_limited",
    "CONF_HEAT_PUMP_DEFROST_ENTITY": "binary_sensor.defrost", "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY": "binary_sensor.dhw_booster",
    "CONF_HEAT_PUMP_DUTY_ENTITY": "sensor.hp_duty", "CONF_HEAT_PUMP_FAULT_ENTITY": "binary_sensor.hp_fault",
    "CONF_HEAT_PUMP_MODE_ENTITY": "sensor.hp_mode", "CONF_HEAT_PUMP_ONLINE_ENTITY": "binary_sensor.hp_online",
    "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY": "sensor.hp_return", "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY": "sensor.hp_supply",
    "CONF_HEAT_PUMP_SWITCH_ENTITY": "switch.heat_pump", "CONF_HOLIDAY_CALENDAR_ENTITY": "calendar.holiday",
    "CONF_HOUSE_FLOW_METER_ENTITY": "sensor.house_flow", "CONF_HOUSE_POWER_ENTITY": "sensor.house_power",
    "CONF_HOUSE_RETURN_TEMP_ENTITY": "sensor.house_return", "CONF_HOUSE_SUPPLY_TEMP_ENTITY": "sensor.house_supply",
    "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY": "binary_sensor.hybrid_ok", "CONF_HYBRID_SOURCE_COST_ENTITY": "sensor.hybrid_cost",
    "CONF_INDOOR_HUMIDITY_ENTITY": "sensor.humidity", "CONF_INDOOR_TEMP_ENTITY": "sensor.indoor",
    "CONF_LOWER_FLOOR_TEMP_ENTITY": "sensor.lower", "CONF_MIXING_VALVE_TARGET_ENTITY": "sensor.valve_target",
    "CONF_MIXING_VALVE_WRITE_ENTITY": "number.valve_write", "CONF_OUTDOOR_TEMP_ENTITY": "sensor.outdoor",
    "CONF_POWER_ENTITY": "sensor.hp_power", "CONF_PRICE_ENTITY": "sensor.price",
    "CONF_PV_EXPORT_PRICE_ENTITY": "sensor.pv_export", "CONF_PV_PRODUCTION_ENTITY": "sensor.pv_prod",
    "CONF_ROOM_SOURCE_A_FLAG_ENTITY": "binary_sensor.rs_a", "CONF_ROOM_SOURCE_A_POWER_ENTITY": "sensor.rs_a_power",
    "CONF_ROOM_SOURCE_A_SURFACE_ENTITY": "sensor.rs_a_surface", "CONF_ROOM_SOURCE_B_FLAG_ENTITY": "binary_sensor.rs_b",
    "CONF_ROOM_SOURCE_B_POWER_ENTITY": "sensor.rs_b_power", "CONF_ROOM_SOURCE_B_SURFACE_ENTITY": "sensor.rs_b_surface",
    "CONF_SCENARIO_ENTITY": "input_select.scenario", "CONF_SOLAR_RADIATION_ENTITY": "sensor.solar_rad",
    "CONF_SPACE_HYSTERESIS_ENTITY": "number.space_hyst", "CONF_SPACE_PUMP_ENTITY": "switch.space_pump",
    "CONF_SPACE_SETPOINT_ENTITY": "number.space_set", "CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY": "sensor.space_hi",
    "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY": "sensor.space_lo", "CONF_THERMAL_POWER_ENTITY": "sensor.hp_thermal",
    "CONF_VALVE_OUTLET_TEMP_ENTITY": "sensor.valve_out", "CONF_VVC_PUMP_ENTITY": "switch.vvc",
    "CONF_WOOD_TANK_BOTTOM_ENTITY": "sensor.wood_bottom", "CONF_WOOD_TANK_TOP_ENTITY": "sensor.wood_top",
}
assert set(EID) == set(ENTS) and len(ENTS) == 63

BASE = {"name": "Home", C.CONF_PRICE_SOURCE: C.PRICE_SOURCE_ENTITY, C.CONF_WEATHER_ENTITY: "weather.home"}
# The rich plant the task names. Wood and hybrid together are refused by the tree
# (hybrid_source.refusal -> REFUSED_WITH_WOOD), so the rich plant is two variants:
# RICH_WOOD (no hybrid) and RICH_HYBRID (no wood); each slot is judged on the variant
# that presents it (both where both do).
RICH_COMMON = {
    C.CONF_DHW_ENABLED: True, C.CONF_DHW_TANK_VOLUME: 200.0,
    C.CONF_BUFFER_TANK_VOLUME: 300.0, C.CONF_TWO_ZONE_MODE: C.TWO_ZONE_MODE_ON,
    C.CONF_PV_ENABLED: True, C.CONF_PV_PEAK_KW: 8.0,
    C.CONF_AWAY_ENABLED: True, C.CONF_GRID_FEE_MODE: "entity",
    C.CONF_ROOM_SOURCE_A_KIND: "stove", C.CONF_ROOM_SOURCE_B_KIND: "air-to-air",
    C.CONF_MIXING_VALVE_MODE: "smart_write",
    C.CONF_SPACE_SETPOINT_UNIT: "flow",
}
RICH_WOOD = {**RICH_COMMON, C.CONF_WOOD_FURNACE_ENABLED: True}
RICH_HYBRID = {**RICH_COMMON, C.CONF_WOOD_FURNACE_ENABLED: False, C.CONF_HYBRID_SOURCE_ENABLED: True}

FIRST_SCREEN_SLOTS = [n for n in ENTS if KEY[n] in {str(getattr(m, "schema", m)) for m in cf._first_screen_schema(FakeHass()).schema}]


def make_hass():
    hass = FakeHass()
    hass.states.set("weather.home", S("cloudy", temperature=-3.0))
    for n, eid in EID.items():
        hass.states.set(eid, S("1.0"))
    return hass


def slotted(names):
    return {KEY[n]: EID[n] for n in names}


def inforce(entry):
    return cf._in_force(entry)


def owner_page(name):
    return [r.step for r in cf._OPTION_FIELDS if r.key == KEY[name]][0]


def presented(step, cur, key):
    return any(r.key == key for r in cf._page_rows(step, cur))


def untouched_post(schema):
    out = {}
    for marker, value in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = _nested_schema(value)
        if inner is not None:
            out[key] = untouched_post(inner)
            continue
        default = getattr(marker, "default", vol.UNDEFINED)
        if default is not vol.UNDEFINED:
            out[key] = default() if callable(default) else default
            continue
        sug = (getattr(marker, "description", None) or {}).get("suggested_value")
        if sug is not None:
            out[key] = sug
    return out


def strip(post, key):
    post.pop(key, None)
    for v in post.values():
        if isinstance(v, dict):
            strip(v, key)
    return post


def put(schema, post, key, value):
    """Place key=value in the section of ``schema`` presenting it."""
    for marker, val in schema.schema.items():
        name = str(getattr(marker, "schema", marker))
        inner = _nested_schema(val)
        if inner is None and name == key:
            post[key] = value
            return True
        if inner is not None and any(str(getattr(m, "schema", m)) == key for m in inner.schema):
            post.setdefault(name, {})[key] = value
            return True
    return False


async def options_submit(hass, entry, step, edit=None):
    """Open ``step``, post it untouched with ``edit(schema, post)`` applied, validate it
    through the shown schema (HA's flow manager does), submit. Returns (errors|None, exc)."""
    flow = cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    shown = await getattr(flow, f"async_step_{step}")(None)
    schema = shown["data_schema"]
    post = untouched_post(schema)
    if edit:
        edit(schema, post)
    posted = schema(post)
    res = await getattr(flow, f"async_step_{step}")(posted)
    if res.get("type") == "form" and res.get("errors"):
        return dict(res["errors"])
    return None


def collateral(before, after, except_key):
    """Slots (of the 63) other than except_key whose truthy value changed."""
    return sorted(k for k in ALLKEYS - {except_key}
                  if (before.get(k) or None) != (after.get(k) or None))


SLOT_PAGES = sorted({owner_page(n) for n in ENTS})


def rich_for(name):
    """The rich variant(s) presenting this slot."""
    out = []
    for label, plant in (("wood", RICH_WOOD), ("hybrid", RICH_HYBRID)):
        cur = {**BASE, **plant, **slotted(ENTS)}
        if presented(owner_page(name), cur, KEY[name]):
            out.append((label, plant))
    return out


def rich_names(plant):
    """Slots a rich variant maps: those its pages present (a hidden slot is not mapped)."""
    cur = {**BASE, **plant, **slotted(ENTS)}
    return [n for n in ENTS if presented(owner_page(n), cur, KEY[n])]


# ---------------------------------------------------------------- arms
async def arm_ref(log):
    fails = 0
    for label, plant in (("wood", RICH_WOOD), ("hybrid", RICH_HYBRID)):
        hass = make_hass()
        entry = FakeEntry(data={"name": "Home"}, options={**BASE, **plant, **slotted(rich_names(plant))})
        for step in SLOT_PAGES:
            before = inforce(entry)
            try:
                err = await options_submit(hass, entry, step)
            except Exception as e:  # noqa: BLE001
                err = {"crash": repr(e)}
            col = collateral(before, inforce(entry), None)
            if err or col:
                fails += 1
                log(f"  ref[{label}] {step}: errors={err} collateral={col}")
    return fails


async def arm_opt_clear(log, names):
    res = {"refused": [], "stale": [], "invented": [], "crash": [], "ok": []}
    for n in names:
        k = KEY[n]
        for label, plant in rich_for(n) or [("none", RICH_WOOD)]:
            hass = make_hass()
            entry = FakeEntry(data={"name": "Home"}, options={**BASE, **plant, **slotted(rich_names(plant))})
            before = inforce(entry)
            step = owner_page(n)
            try:
                err = await options_submit(hass, entry, step, lambda sch, p: strip(p, k))
            except Exception as e:  # noqa: BLE001
                res["crash"].append(f"{n}[{label}]")
                log(f"  opt_clear {n}[{label}] crash {e!r}")
                continue
            after = inforce(entry)
            if err:
                res["refused"].append(f"{n}[{label}]")
                log(f"  opt_clear {n}[{label}] page={step} refused {err}")
            elif after.get(k):
                res["stale"].append(f"{n}[{label}]")
                log(f"  opt_clear {n}[{label}] page={step} STALE {after.get(k)}")
            elif collateral(before, after, k):
                res["invented"].append(f"{n}[{label}]")
                log(f"  opt_clear {n}[{label}] collateral {collateral(before, after, k)}")
            else:
                res["ok"].append(f"{n}[{label}]")
    return res


async def arm_opt_loo(log, names):
    res = {"refused": [], "invented": [], "crash": [], "ok": []}
    for n in names:
        k = KEY[n]
        variants = rich_for(n) or [("wood", RICH_WOOD)]
        bad = False
        for label, plant in variants:
            hass = make_hass()
            mapped = [m for m in rich_names(plant) if m != n]
            entry = FakeEntry(data={"name": "Home"}, options={**BASE, **plant, **slotted(mapped)})
            for step in SLOT_PAGES:
                before = inforce(entry)
                try:
                    err = await options_submit(hass, entry, step)
                except Exception as e:  # noqa: BLE001
                    res["crash"].append(f"{n}[{label}]:{step}"); bad = True
                    log(f"  opt_loo {n}[{label}] {step} crash {e!r}")
                    continue
                after = inforce(entry)
                if err:
                    res["refused"].append(f"{n}[{label}]:{step}"); bad = True
                    log(f"  opt_loo {n}[{label}] {step} refused {err}")
                elif after.get(k) or collateral(before, after, None):
                    res["invented"].append(f"{n}[{label}]:{step}"); bad = True
                    log(f"  opt_loo {n}[{label}] {step} invented {after.get(k)} {collateral(before, after, None)}")
        if not bad:
            res["ok"].append(n)
    return res


def gate_for(n):
    """The plant flag a slot's row needs to be presented (a non-slot option)."""
    k = KEY[n]
    step = owner_page(n)
    bare = {**BASE}
    if presented(step, bare, k):
        return {}
    for cand in ({C.CONF_WOOD_FURNACE_ENABLED: True},
                 # the hybrid mode is refused without a valve layout (hybrid_source._LAYOUT_REFUSALS)
                 {C.CONF_HYBRID_SOURCE_ENABLED: True, C.CONF_MIXING_VALVE_MODE: "smart_write"},
                 {C.CONF_SPACE_SETPOINT_UNIT: "flow"},
                 {C.CONF_ROOM_SOURCE_A_KIND: "stove"}, {C.CONF_ROOM_SOURCE_A_KIND: "air-to-air"},
                 {C.CONF_ROOM_SOURCE_B_KIND: "stove"}, {C.CONF_ROOM_SOURCE_B_KIND: "air-to-air"}):
        if presented(step, {**bare, **cand}, k):
            return cand
    return None


async def arm_opt_solo(log, names):
    res = {"refused": [], "dropped": [], "invented": [], "crash": [], "ok": [], "unpresentable": []}
    for n in names:
        k = KEY[n]
        gate = gate_for(n)
        if gate is None:
            res["unpresentable"].append(n); continue
        hass = make_hass()
        entry = FakeEntry(data={"name": "Home"}, options={**BASE, C.CONF_TIBBER_TOKEN: "",
                                                         **({C.CONF_PRICE_SOURCE: C.PRICE_SOURCE_ENTITY, C.CONF_PRICE_ENTITY: "sensor.price"} if n != "CONF_PRICE_ENTITY" else {}),
                                                         **gate})
        before = inforce(entry)
        step = owner_page(n)
        try:
            err = await options_submit(hass, entry, step, lambda sch, p: put(sch, p, k, EID[n]))
        except Exception as e:  # noqa: BLE001
            res["crash"].append(n); log(f"  opt_solo {n} crash {e!r}"); continue
        after = inforce(entry)
        inv = [x for x in collateral(before, after, k) if x != C.CONF_PRICE_ENTITY]
        if err:
            res["refused"].append(n); log(f"  opt_solo {n} page={step} gate={gate} refused {err}")
        elif after.get(k) != EID[n]:
            res["dropped"].append(n); log(f"  opt_solo {n} page={step} gate={gate} DROPPED stored={after.get(k)!r}")
        elif inv:
            res["invented"].append(n); log(f"  opt_solo {n} invented {inv}")
        else:
            res["ok"].append(n)
    return res


async def init_flow(first, sensors, tibber=False):
    hass = make_hass()
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    creds = {"name": "Home", C.CONF_WEATHER_ENTITY: "weather.home"}
    if tibber:
        creds[C.CONF_PRICE_SOURCE] = C.PRICE_SOURCE_TIBBER
        creds[C.CONF_TIBBER_TOKEN] = "tok"
    else:
        creds[C.CONF_PRICE_SOURCE] = C.PRICE_SOURCE_ENTITY
    creds.update(first)
    try:
        shown = await flow.async_step_user(None)
        r = await flow.async_step_user(shown["data_schema"](creds))
        if r.get("step_id") != "user_sensors":
            return r, None
        sch = r["data_schema"]
        post = untouched_post(sch)
        for k, v in sensors.items():
            put(sch, post, k, v)
        r = await flow.async_step_user_sensors(sch(post))
        if r.get("type") == "menu":
            r = await flow.async_step_finish_now(None)
            r = await flow.async_step_setup_overview({})
        return r, None
    except AbortFlow as e:
        return {"type": "abort", "reason": e.reason}, None
    except Exception as e:  # noqa: BLE001
        return {"type": "crash"}, e


async def arm_init(log, which):
    res = {"refused": [], "dropped": [], "invented": [], "crash": [], "ok": []}
    for n in FIRST_SCREEN_SLOTS:
        if which == "loo":
            mapped = [m for m in FIRST_SCREEN_SLOTS if m != n]
        else:
            mapped = [n]
        first = {KEY[m]: EID[m] for m in mapped if KEY[m] == C.CONF_PRICE_ENTITY}
        sensors = {KEY[m]: EID[m] for m in mapped if KEY[m] != C.CONF_PRICE_ENTITY}
        tibber = C.CONF_PRICE_ENTITY not in first
        with mock.patch.object(cf, "validate_tibber_token", mock.AsyncMock(return_value="ok")):
            r, exc = await init_flow(first, sensors, tibber=tibber)
        if exc is not None:
            res["crash"].append(n); log(f"  init_{which} {n} crash {exc!r}"); continue
        if r.get("type") != "create_entry":
            res["refused"].append(n); log(f"  init_{which} {n} stopped at {r.get('type')} {r.get('step_id')} {r.get('errors')}"); continue
        stored = {**r.get("data", {}), **r.get("options", {})}
        want = {KEY[m]: EID[m] for m in mapped}
        got = {k: v for k, v in stored.items() if k in ALLKEYS and v}
        if any(got.get(k) != v for k, v in want.items()):
            res["dropped"].append(n); log(f"  init_{which} {n} dropped want={want} got={got}")
        elif set(got) - set(want):
            res["invented"].append(n); log(f"  init_{which} {n} invented {set(got) - set(want)}")
        else:
            res["ok"].append(n)
    return res


async def arm_reconf_clear(log):
    res = {"stale": [], "refused": [], "crash": [], "ok": []}
    for n in FIRST_SCREEN_SLOTS:
        k = KEY[n]
        hass = make_hass()
        mapped = slotted(FIRST_SCREEN_SLOTS)
        entry = FakeEntry(data={"name": "Home"}, options={**BASE, **RICH_WOOD, **slotted(rich_names(RICH_WOOD))})
        hass.config_entries._entries = getattr(hass.config_entries, "_entries", {})
        flow = cf.HeatPumpOptimizerConfigFlow()
        flow.hass = hass
        flow._entry_from_context = lambda e=entry: e
        tibber = n == "CONF_PRICE_ENTITY"
        creds = {"name": "Home", C.CONF_WEATHER_ENTITY: "weather.home",
                 C.CONF_PRICE_SOURCE: C.PRICE_SOURCE_TIBBER if tibber else C.PRICE_SOURCE_ENTITY}
        if tibber:
            creds[C.CONF_TIBBER_TOKEN] = "tok"
        else:
            creds[C.CONF_PRICE_ENTITY] = mapped[C.CONF_PRICE_ENTITY]
        sensors = {kk: v for kk, v in mapped.items() if kk not in (k, C.CONF_PRICE_ENTITY)}
        try:
            with mock.patch.object(cf, "validate_tibber_token", mock.AsyncMock(return_value="ok")):
                r = await flow.async_step_reconfigure(creds)
                if r.get("step_id") == "user_sensors":
                    r = await flow.async_step_user_sensors(r["data_schema"](sensors))
        except AbortFlow as e:
            r = {"type": "abort", "reason": e.reason}
        except Exception as e:  # noqa: BLE001
            res["crash"].append(n); log(f"  reconf {n} crash {e!r}"); continue
        after = inforce(entry)
        if r.get("reason") != "reconfigure_successful":
            res["refused"].append(n); log(f"  reconf {n} {r.get('type')} {r.get('reason') or r.get('errors')}")
        elif after.get(k):
            res["stale"].append(n); log(f"  reconf {n} STALE {after.get(k)}")
        else:
            res["ok"].append(n)
    return res


QS_SLOTS = [n for n in ENTS if KEY[n] in {str(getattr(m, "schema", m)) for m in cf._quick_setup_schema({}).schema}]


async def arm_qs_clear(log, edit_other=False):
    """Options Quick setup: clear one stored wood probe (and optionally answer a question)."""
    res = {"stale": [], "refused": [], "crash": [], "ok": []}
    for n in QS_SLOTS:
        k = KEY[n]
        hass = make_hass()
        entry = FakeEntry(data={"name": "Home"}, options={**BASE, **RICH_WOOD, **slotted(rich_names(RICH_WOOD))})
        flow = cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
        flow.hass = hass
        try:
            shown = await flow.async_step_quick_setup(None)
            sch = shown["data_schema"]
            post = strip(untouched_post(sch), k)
            if edit_other:
                post[C.CONF_HEATED_AREA] = 151.0
            r = await flow.async_step_quick_setup(sch(post))
        except Exception as e:  # noqa: BLE001
            res["crash"].append(n); log(f"  qs_clear {n} crash {e!r}"); traceback.print_exc(); continue
        after = inforce(entry)
        if r.get("errors"):
            res["refused"].append(n); log(f"  qs_clear {n} refused {r.get('errors')}")
        elif after.get(k):
            res["stale"].append(n); log(f"  qs_clear{'+edit' if edit_other else ''} {n} STALE {after.get(k)!r}")
        else:
            res["ok"].append(n)
    return res


async def arm_init_qs(log):
    """Initial flow, quick path: user -> user_sensors -> quick_setup (wood probes) ->
    device_prefill (declined) -> finish_now -> create_entry; each probe omitted / alone."""
    res = {"refused": [], "dropped": [], "invented": [], "crash": [], "ok": []}
    for which in ("loo", "solo"):
        for n in QS_SLOTS:
            mapped = [m for m in QS_SLOTS if m != n] if which == "loo" else [n]
            hass = make_hass()
            flow = cf.HeatPumpOptimizerConfigFlow()
            flow.hass = hass
            try:
                shown = await flow.async_step_user(None)
                r = await flow.async_step_user(shown["data_schema"]({"name": "Home", C.CONF_WEATHER_ENTITY: "weather.home",
                                                                     C.CONF_PRICE_SOURCE: C.PRICE_SOURCE_ENTITY,
                                                                     C.CONF_PRICE_ENTITY: "sensor.price"}))
                r = await flow.async_step_user_sensors(r["data_schema"](untouched_post(r["data_schema"])))
                r = await flow.async_step_quick_setup(None)
                sch = r["data_schema"]
                post = untouched_post(sch)
                post[cf.quick_setup.FIELD_WOOD_FURNACE] = True
                for m in mapped:
                    put(sch, post, KEY[m], EID[m])
                r = await flow.async_step_quick_setup(sch(post))
                if r.get("step_id") == "device_prefill":
                    r = await flow.async_step_device_prefill({})
                if r.get("type") == "menu":
                    r = await flow.async_step_finish_now(None)
                    r = await flow.async_step_setup_overview({})
            except Exception as e:  # noqa: BLE001
                res["crash"].append(f"{n}[{which}]"); log(f"  init_qs {n}[{which}] crash {e!r}"); continue
            if r.get("type") != "create_entry":
                res["refused"].append(f"{n}[{which}]"); log(f"  init_qs {n}[{which}] stopped {r.get('type')} {r.get('step_id')} {r.get('errors')}"); continue
            stored = {**r.get("data", {}), **r.get("options", {})}
            want = {KEY[m]: EID[m] for m in mapped}
            want[C.CONF_PRICE_ENTITY] = "sensor.price"
            got = {k: v for k, v in stored.items() if k in ALLKEYS and v}
            if any(got.get(k) != v for k, v in want.items()):
                res["dropped"].append(f"{n}[{which}]"); log(f"  init_qs {n}[{which}] dropped {want} {got}")
            elif set(got) - set(want):
                res["invented"].append(f"{n}[{which}]"); log(f"  init_qs {n}[{which}] invented {set(got) - set(want)}")
            else:
                res["ok"].append(f"{n}[{which}]")
    return res


async def arm_qs_null(log):
    """Null control: options Quick setup submitted untouched on the rich entry (no clear),
    and the building page (the probes' other owner) clearing each probe: slots moved/stale."""
    hass = make_hass()
    entry = FakeEntry(data={"name": "Home"}, options={**BASE, **RICH_WOOD, **slotted(rich_names(RICH_WOOD))})
    before = inforce(entry)
    flow = cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    shown = await flow.async_step_quick_setup(None)
    await flow.async_step_quick_setup(shown["data_schema"](untouched_post(shown["data_schema"])))
    moved = collateral(before, inforce(entry), None)
    log(f"  qs_null untouched moved={moved}")
    r = await arm_opt_clear(log, QS_SLOTS)
    return len(moved), len(r["stale"]) + len(r["refused"])


# ---------------------------------------------------------------- perturbations
def perturb(name):
    if name == "qs_baseline":
        # One-line production edit, in memory: the quick-setup handler judges the
        # post as the form returned it, so a cleared probe is NOT re-injected from
        # the stored config, and the derive writes the clear (None) explicitly.
        orig = cf.quick_setup.derive

        def derive(answers):
            out = orig(answers)
            for key in (C.CONF_WOOD_TANK_TOP_ENTITY, C.CONF_WOOD_TANK_BOTTOM_ENTITY):
                out.setdefault(key, answers.get(key) or None)
            return out
        real_qs = cf.HeatPumpOptimizerOptionsFlow.async_step_quick_setup

        async def qs(self, user_input=None):
            if user_input is not None:
                cur = self._current
                for key in (C.CONF_WOOD_TANK_TOP_ENTITY, C.CONF_WOOD_TANK_BOTTOM_ENTITY):
                    if key not in user_input and cur.get(key):
                        user_input = {**user_input, key: None}
            return await real_qs(self, user_input)
        return [mock.patch.object(cf.quick_setup, "derive", derive),
                mock.patch.object(cf.HeatPumpOptimizerOptionsFlow, "async_step_quick_setup", qs)]
    if name == "drop_clear_absent":
        # Control on the instrument: the options save stops nulling cleared slots.
        return [mock.patch.object(cf, "_clear_absent", lambda ui, step, cur: dict(cf._flatten_section_input(ui)))]
    return []


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", default="all")
    ap.add_argument("--perturb", default="")
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    log = print if a.v else (lambda *x: None)
    patches = perturb(a.perturb)
    for p in patches:
        p.start()
    arms = ["ref", "qs_null", "init_qs", "init_loo", "init_solo", "reconf_clear", "opt_clear", "opt_loo", "opt_solo", "qs_clear"] if a.arm == "all" else a.arm.split(",")
    print(f"universe={len(ENTS)} first_screen={len(FIRST_SCREEN_SLOTS)} quick_setup={len(QS_SLOTS)} pages={SLOT_PAGES}")
    if "ref" in arms:
        print(f"RESULT ref_fail_pages={await arm_ref(log)} pages")
    if "qs_null" in arms:
        moved, bad = await arm_qs_null(log)
        print(f"RESULT qs_null_untouched_moved={moved} slots")
        print(f"RESULT qs_null_building_clear_failed={bad} slots")
    if "init_loo" in arms or "init_solo" in arms:
        for w in ("loo", "solo"):
            if f"init_{w}" in arms:
                r = await arm_init(log, w)
                for c, v in r.items():
                    print(f"RESULT init_{w}_{c}={len(v)} slots" + (f"  {v}" if v and c != 'ok' else ""))
    if "init_qs" in arms:
        r = await arm_init_qs(log)
        for c, v in r.items():
            print(f"RESULT init_qs_{c}={len(v)} slot-arms" + (f"  {v}" if v and c != 'ok' else ""))
    if "reconf_clear" in arms:
        r = await arm_reconf_clear(log)
        for c, v in r.items():
            print(f"RESULT reconf_clear_{c}={len(v)} slots" + (f"  {v}" if v and c != 'ok' else ""))
    if "opt_clear" in arms:
        r = await arm_opt_clear(log, ENTS)
        for c, v in r.items():
            print(f"RESULT opt_clear_{c}={len(v)} slot-variants" + (f"  {v}" if v and c != 'ok' else ""))
    if "opt_loo" in arms:
        r = await arm_opt_loo(log, ENTS)
        for c, v in r.items():
            print(f"RESULT opt_loo_{c}={len(v)} " + ("slots" if c == "ok" else "slot-pages") + (f"  {v}" if v and c != 'ok' else ""))
    if "opt_solo" in arms:
        r = await arm_opt_solo(log, ENTS)
        for c, v in r.items():
            print(f"RESULT opt_solo_{c}={len(v)} slots" + (f"  {v}" if v and c != 'ok' else ""))
    if "qs_clear" in arms:
        for edit in (False, True):
            r = await arm_qs_clear(log, edit_other=edit)
            for c, v in r.items():
                print(f"RESULT qs_clear{'_edit' if edit else ''}_{c}={len(v)} slots" + (f"  {v}" if v and c != 'ok' else ""))
    for p in patches:
        p.stop()
    pc, tc = time.process_time() - _T0P, time.thread_time() - _T0T
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    asyncio.run(main())
