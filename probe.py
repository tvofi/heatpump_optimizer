"""The help page of R13-HELP-PAGE in the product's own words, in houses it is wrong in.

HELP_TREE=<a checkout of the head> python3 probe.py [case ...]; without a case, every case.
Each house runs the coordinator's own update cycle; only the network reads are replaced by the
golden series. The page is the product's `help_page.troubleshoot`, its texts the product's own
translation files (the test stub answers with none).
"""
import asyncio, itertools, json, os, sys
from datetime import timedelta
CASES_ASKED = sys.argv[1:]
sys.argv = sys.argv[:1]
import houses as H
from houses import C, T, BASE, BASE_STATES, SEPARATE, TANK_STATE, SWITCH, FakeState, golden, dt_util, coordinator_module as cm
from heatpump_optimizer import boost, fault_log, help_page, manual_plan, pump_arbiter as pa
from harness import FakeEntry, FakeHass

HOUSE = itertools.count(1)  # an entry of its own per house: the test store is shared by entry id
LANGS = ("en", "sv", "nb", "da", "de", "fi")
PACKAGE = os.path.join(os.environ["HELP_TREE"], "custom_components", "heatpump_optimizer")


def strings(lang):
    with open(os.path.join(PACKAGE, "translations", lang + ".json"), encoding="utf-8") as handle:
        return json.load(handle)


def _flat(node, prefix):
    for key, value in node.items():
        if isinstance(value, dict):
            yield from _flat(value, f"{prefix}.{key}")
        else:
            yield f"{prefix}.{key}", value


async def real_words(_hass, language, category, _integrations=None):
    out = {}
    for lang in dict.fromkeys(("en", language)):
        out.update(_flat(strings(lang).get(category, {}), f"component.heatpump_optimizer.{category}"))
    return out


help_page.async_get_translations = real_words


class at:
    """The clock at ``when`` in the golden zone."""
    def __init__(self, when): self.when = when
    def __enter__(self):
        self.saved = dt_util.DEFAULT_TIME_ZONE, dt_util._FROZEN
        dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE; dt_util.freeze(self.when)
    def __exit__(self, *_):
        dt_util.DEFAULT_TIME_ZONE = self.saved[0]; dt_util.freeze(self.saved[1])


def make(config, states, *, cycles=1, before=None, between=None, start=None, ticks=False, holds=False):
    clock, states = start or golden.START, dict(states)
    with at(clock):
        hass = FakeHass()
        def put(now):
            for entity, (value, unit, *rest) in states.items():
                attributes = rest[0] if rest else H.PUMP_MODES if entity.startswith("select.pump_mode") else None
                hass.states.set(entity, FakeState(str(value), last_updated=now, unit=unit, attributes=attributes))
        put(clock)
        coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(config), entry_id=f"house_{next(HOUSE)}"))
        coord._snapshots_loaded = True
        async def reads():
            await coord._update_current_state(); H.seed(coord)
        coord._async_read_inputs = reads
        if holds:  # the pump's numbers hold what is written to them
            plain = hass.services.async_call
            async def call(domain, service, data=None, *a, **k):
                answer = await plain(domain, service, data, *a, **k)
                if service in ("set_value",) and data:
                    entity = data["entity_id"]; entity = entity[0] if isinstance(entity, list) else entity
                    states[entity] = (data["value"], T)
                    hass.states.set(entity, FakeState(str(data["value"]), last_updated=dt_util.now(), unit=T))
                return answer
            hass.services.async_call = call
        async def run():
            nonlocal clock
            if before: await before(coord)
            for i in range(cycles):
                coord.data = await coord._async_update_data()
                if i + 1 < cycles:
                    if ticks:  # the arbiter's one-minute passes
                        for minute in range(0, 14):
                            dt_util.freeze(clock + timedelta(minutes=minute)); await pa.apply(coord, clock + timedelta(minutes=minute))
                    clock = clock + timedelta(minutes=15); dt_util.freeze(clock); put(clock)
                    if between: await between(coord, i)
        asyncio.run(run())
    coord.probe_clock = clock
    return coord


def show(title, coord, rows, symptom="a", langs=("en",), admin=False, when=None):
    print(f"## {title} [symptom {symptom}, {'administrator' if admin else 'member'}]")
    for lang in langs:
        with at(when or coord.probe_clock):
            page = asyncio.run(help_page.troubleshoot(coord, symptom, lang, admin))
        for row in page["rows"]:
            if row["id"] in rows:
                print(f"   {lang} {row['id']:<11} {row['result']:<17} {' '.join(row['text'])}")


def st(indoor=21.0, more=None):
    return {**BASE_STATES, "sensor.indoor": (indoor, T), **(more or {})}


SW, SWS = {**BASE, **SWITCH}, st(more={"switch.pump": ("on", None)})
MIN20 = {C.CONF_MIN_TEMP: 20.0}
CTRL = {**SW, C.CONF_SPACE_SETPOINT_ENTITY: "number.sp", C.CONF_SPACE_SETPOINT_UNIT: "flow", C.CONF_PUMP_DUTY_MODE: "control"}
CTRL_STATES = {**SWS, "number.sp": (35.0, T)}


def away():
    c = make({**BASE, **MIN20, C.CONF_AWAY_ENABLED: True, C.CONF_AWAY_PRESENCE_ENTITY: "input_boolean.away", C.CONF_AWAY_TEMPERATURE: 16.0},
             st(17.5, {"input_boolean.away": ("on", None)}))
    print("   the program's own floor now:", c.data["min_temperature"], "configured:", c.data["configured_min_temperature"])
    show("Away on, set back to 16, lowest 20, room 17.5", c, ("rooms", "plan_cold", "your_choice"), langs=("en", "sv"))


def economy():
    async def first(coord): coord._mode = C.MODE_ECONOMY
    c = make({**BASE, **MIN20}, st(19.2), before=first)
    print("   economy lowers the floor by", C.ECONOMY_MIN_TEMP_WIDENING, "K; the plan's lowest room", round(float(min(c.plan_result.sensor_trajectory(False)[1:])), 2))
    show("economy, lowest 20, night 0.5 under it, room 19.2", c, ("rooms", "plan_cold"))


def holiday():
    c = make({**BASE, **MIN20, C.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.h", C.CONF_HOLIDAY_COMFORT_DAY: 17.0, C.CONF_HOLIDAY_COMFORT_NIGHT: 16.0},
             st(17.5, {"calendar.h": ("on", None, {"start_time": "2026-01-15 00:00:00", "end_time": "2026-01-17 00:00:00", "all_day": True, "message": "x"})}))
    show("a holiday with 17 by day and 16 at night saved, lowest 20, room 17.5", c, ("rooms", "plan_cold"))


def comfort():
    marks = []
    for mode in (C.MODE_COMFORT, C.MODE_BOOST):
        marks.clear()
        async def between(coord, i, mode=mode):
            if i < 1: coord._mode = mode
            marks.append(len(coord.hass.services.calls))
        c = make({**SW, **SEPARATE}, {**SWS, **TANK_STATE}, cycles=10, between=between)
        print("   commands sent, counted at each cycle:", marks, "plan age", c.data["plan_age_minutes"], "min")
        show(f"mode {mode} for 135 min", c, ("run_pump", "why_heat", "why_water", "plan"), symptom="f", langs=("en", "sv"))


ROOMS = {C.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.r1", "sensor.r2", "climate.r3"]}
ROOM_STATES = {"sensor.r1": (21.0, T), "sensor.r2": (20.0, T),
               "climate.r3": ("heat", None, {"current_temperature": 19.0, "temperature": 21.5, "temperature_unit": T})}


def rooms():
    plain = {k: v for k, v in BASE.items() if k != C.CONF_INDOOR_TEMP_ENTITY}
    c = make({**plain, **ROOMS}, {"sensor.outdoor": (1.0, T), **ROOM_STATES})
    show("three room thermometers, no house sensor set up", c, ("rooms", "sensors"), symptom="c", langs=("en", "sv"))
    c = make({**BASE, **ROOMS}, {**st(), **ROOM_STATES, "sensor.r1": ("unavailable", None)})
    print("   the payload's dropped rooms:", c.data["rooms"]["dropped"])
    show("the first of three room thermometers is dead", c, ("rooms", "sensors"), symptom="c", admin=True)


def asked():
    async def between(coord, i):
        await boost.set_block(coord, "space", True, refresh=False); await boost.set_channel(coord, "dhw", True, refresh=False)
    c = make({**SW, **SEPARATE}, {**SWS, **TANK_STATE}, cycles=2, between=between)
    show("heating blocked and hot water boosted by the person", c, ("why_heat", "why_water", "your_choice"), symptom="f", langs=("en", "sv"))
    async def own(coord, i):
        now = dt_util.now()
        coord._manual_override = manual_plan.build_override(
            dhw_slots=None, space_slots=[{"start": (now + timedelta(hours=1)).isoformat(), "end": (now + timedelta(hours=3)).isoformat()}],
            expires_at=now + timedelta(hours=6), now=now)
    c = make({**SW, **SEPARATE}, {**SWS, **TANK_STATE}, cycles=2, between=own)
    show("an own plan", c, ("your_choice",), symptom="j")


def quiet():
    for title, window in (("quiet Off hours 22-06, now", "22:00-06:00"), ("quiet Off hours 10-12, later in the plan", "10:00-12:00")):
        c = make({**SW, **SEPARATE, C.CONF_QUIET_OFF_WINDOWS: window}, {**SWS, **TANK_STATE})
        show(title, c, ("holds", "plan_cold", "plan_dhw"), langs=("en", "sv"))


def obeyed():
    power = {C.CONF_POWER_ENTITY: "sensor.pw"}
    c = make({**CTRL, **power, C.CONF_DHW_ENABLED: False}, {**CTRL_STATES, "sensor.pw": (0.0, "kW")}, cycles=9, ticks=True, holds=True)
    print("   ledger:", help_page.pump_arbiter.diagnostics_view(c)["ledger"]["counts"])
    show("no hot water; the pump stands still in every heating step", c, ("obeyed",), symptom="f", langs=("en", "sv"))
    c = make({**CTRL, **power}, {**CTRL_STATES, "sensor.pw": (1.5, "kW")}, holds=True)
    show("a power sensor is set up; first quarter after pump control was switched on", c, ("obeyed",))
    c = make({**CTRL, **power}, {**CTRL_STATES, "sensor.pw": (1.5, "kW")}, cycles=4, ticks=True)
    show("the pump does not hold the set-point", c, ("obeyed",), langs=("en", "sv"))
    c = make({**CTRL, **SEPARATE}, {**CTRL_STATES, **TANK_STATE}, cycles=3, ticks=True, holds=True)
    log = pa.state_for(c).log; row = dict(log[-1]); log.clear()
    log.extend({**row, "verdict": "delivered" if i in (10, 60) else "unmeasured"} for i in range(log.maxlen))
    show("no power sensor: 2 steps seen by the tank, 94 not seen (ledger written by this probe)", c, ("obeyed",))


def sensors():
    c = make({**SW, **SEPARATE}, {**SWS, **TANK_STATE, "sensor.indoor": ("unavailable", None)})
    show("the indoor sensor has not answered since the start", c, ("sensors",), langs=("en", "sv"))
    pump = {**SW, C.CONF_HEAT_PUMP_ONLINE_ENTITY: "binary_sensor.online", C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.fault",
            C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.ftext"]}
    c = make(pump, {**SWS, "binary_sensor.online": ("on", None), "binary_sensor.fault": ("on", None), "sensor.ftext": ("E4 flow switch", None)})
    show("fault alarm on, fault text 'E4 flow switch' set up", c, ("pump",), admin=True)
    c = make(pump, {**SWS, "binary_sensor.online": ("unavailable", None), "binary_sensor.fault": ("unavailable", None), "sensor.ftext": ("unavailable", None)})
    show("both pump sensors dead", c, ("pump",), langs=("en", "sv"))


def plans_only():
    show("a house that only plans, nothing watched", make(dict(BASE), st()), ("run_pump",), langs=("en", "sv"))


def options():
    """The options page is always symptom a: the pump's own mode has hot water off."""
    h = H.HOUSES["mode_heat_only"]
    c = make(h["config"], h["states"])
    for symptom in "ad":
        show("the pump's mode is Heating only" + (" (what the options page asks)" if symptom in "a" else ""), c, ("pump", "why_water", "plan_dhw"), symptom=symptom)


def morning():
    conf = {**SW, **MIN20, C.CONF_NIGHT_MIN_OFFSET: 3.0, C.CONF_COMFORT_TEMP_NIGHT: 18.0, "optimization_interval": 60}
    c = make(conf, st(18.0, {"switch.pump": ("on", None)}), start=golden.START + timedelta(hours=3))
    print("   the plan at 07:00, when the day's lowest 20 starts:", round(float(c.plan_result.sensor_trajectory(False)[1:][16]), 2))
    for late in (0, 45):
        show(f"{late} min after the plan of 03:00", c, ("plan_cold",), when=c.probe_clock + timedelta(minutes=late))


def names():
    """The names a text quotes, against the labels of the settings, per language."""
    def labels(lang, key):
        found = set()
        def walk(node, path):
            for k, v in node.items():
                if isinstance(v, dict): walk(v, path + [k])
                elif k in (key,) and "data" in path: found.add(v)
        walk(strings(lang)["options"]["step"], [])
        return sorted(found)
    for lang in LANGS:
        d = strings(lang); text = d["selector"]["help_check"]["options"]; entity = d["entity"]
        for key in (C.CONF_MIN_TEMP, C.CONF_NIGHT_MIN_OFFSET):
            own = labels(lang, key)
            quoted = any(o.split(" (")[0] in text["plan_cold_combi_cooler"] for o in own)
            print(f"   {lang} plan_cold_combi_cooler quotes the label of {key}: {'yes' if quoted else 'NO '} {own}")
        print(f"   {lang} {text['plan_cold_combi_cooler']}")
        print(f"   {lang} your_choice_away: {text['your_choice_away']} | switch {entity['switch']['away']['name']} | binary sensor {entity['binary_sensor']['away_mode']['name']}")
        print(f"   {lang} run_pump_off: {text['run_pump_off'].split(':')[0]} | sensor state {entity['sensor']['optimization_mode']['state']['off']}")
        print(f"   {lang} your_choice_none_asked: {text['your_choice_none_asked']} | switches {entity['switch']['boost_space']['name']}, {entity['switch']['dhw_boost']['name']} | second source {entity['switch']['hybrid_source']['name']}")


CASES = (away, economy, holiday, comfort, rooms, asked, quiet, obeyed, sensors, plans_only, options, morning, names)
if __name__ in ("__main__",):
    for case in CASES:
        if CASES_ASKED and case.__name__ not in CASES_ASKED: continue
        print(f"\n# {case.__name__}")
        try: case()
        except Exception as err: print("   FAILED", type(err).__name__, err)
