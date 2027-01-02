"""The line's rules as tests, and a mutant of the prototype for each: every mutant must be refused.

usage: PYTHONPATH=.:tests/hastub python3 test_line.py
"""
import json, pathlib, sys, types
from datetime import datetime, timedelta, timezone
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[6]
SRC = (HERE / 'all_well.py').read_text('utf-8')
ISSUES = json.loads((ROOT / 'custom_components/heatpump_optimizer/strings.json').read_text('utf-8'))['issues']
TEXTS = json.loads((HERE / 'texts.json').read_text('utf-8'))
from custom_components.heatpump_optimizer import const as K, messages

CALM = {'well', 'learning', 'away', 'unwatched', 'room_not_measured', 'off', 'starting'}


NOW = datetime(2027, 1, 2, 2, 7, tzinfo=timezone.utc)
T = [(datetime(2027, 1, 1, 22, tzinfo=timezone.utc) + timedelta(minutes=15 * i)).isoformat() for i in range(192)]
AT = lambda hours: (datetime(2027, 1, 2, tzinfo=timezone.utc) + timedelta(hours=hours)).isoformat()


def payload(tank=lambda h: 50.0, runs=((1, 5), (23, 24)), **kw):
    """A plan made at 22:00 for two days; the line is read at 02:07."""
    hour = lambda i: i / 4 - 2
    return {"mode": "auto", "optimization_status": "optimal", "dhw_enabled": True, "dhw_min_temperature": 45.0, "reading_ok": {"dhw_temperature": True},
            "horizon": {"t": T, "room": [15.0 if hour(i) < 2 or hour(i) >= 26.25 else 20.0 + (hour(i) == 9) - (hour(i) == 2) for i in range(192)], "dhw_temp": [tank(hour(i)) for i in range(192)]},
            "space_plan": {"slots": [{"start": AT(a), "end": AT(b)} for a, b in runs]}, **kw}


def rules(aw):
    """Yield (rule, holds)."""
    F = aw.Facts
    say = lambda **kw: aw.line(F(**kw)).state
    up = lambda *ids, ignored=False: {k: ignored for k in ids}
    yield 'nothing wrong reads well', say() == 'well'
    yield 'each urgent notice is told as urgent', all(say(notices=up(k)) in ('too_cold', 'act_now') for k in ISSUES if messages.row_of(k).urgency == 'act_now')
    yield 'ignoring silences every notice but the cold house: a pump that cools on purpose, a switch that was replaced', all(say(notices=up(k, ignored=True)) == ('too_cold' if k == 'house_cold' else 'well') for k in ISSUES)
    yield 'a notice the table does not name asks for a look', say(notices=up('dhw_legionella_overdue_never')) == 'look' and say(notices=up('from_another_version')) == 'look'
    yield 'a question about the settings changes nothing', all(say(notices=up(k)) == 'well' for k in ISSUES if messages.row_of(k).group == 'settings')
    yield 'an input without a reading is never well', all(say(silent=('x',), away=a, learned=l, measured=m) == 'cannot_see' for a in (0, 1) for l in (0, 1) for m in (True, None))
    yield 'listed rooms that are all silent are never well', say(measured=False) == 'cannot_see'
    yield 'old prices are never well', say(notices=up('price_feed_stale_network')) == 'cannot_see'
    yield 'a failed or hung update is never well, and is said before "making the plan"', say(heard=False) == 'cannot_see' == say(heard=False, planned=False, tried=False)
    yield 'no room sensor is no fault', say(measured=None) == 'room_not_measured' == say(measured=None, notices=up('cold_unwatched')) and 'room_not_measured' not in aw.ASKS
    yield 'a house whose alarm can never judge is never well, its notice ignored or not', all(say(unwatched=True, away=a, learned=l, notices=up('cold_unwatched_windows', ignored=i)) == 'unwatched' for a in (0, 1) for l in (0, 1) for i in (False, True))
    yield 'a house without a room sensor says that, not that its alarm is blind', say(measured=None, unwatched=True) == 'room_not_measured'
    yield 'a failed update names no reading', aw.line(F(heard=False)).because == ()
    yield 'a cold house stands over everything', say(off=True, solving=False, heard=False, notices=up('house_cold', 'pump_fault_hold')) == 'too_cold'
    yield 'an urgent notice stands over Off', say(off=True, solving=False, notices=up('pump_fault_hold')) == 'act_now'
    yield 'Off is calm, whatever is silent', say(off=True, solving=False, planned=False, silent=('x',)) == 'off'
    yield 'comfort and boost make no plan and miss none', say(solving=False, planned=False) == 'well'
    yield 'before the first plan', say(planned=False, tried=False) == 'starting'
    yield 'what stood before a restart is said at once, not "making the plan"', say(planned=False, tried=False, notices=up('solve_failures')) == 'look' and say(planned=False, tried=False, notices=up('price_feed_stale')) == 'cannot_see' and say(planned=False, tried=False, notices=up('solve_failures', ignored=True)) == 'starting'
    yield 'sensors that wake up late are not called silent before the first plan', say(planned=False, tried=False, silent=('x',)) == 'starting'
    yield 'a plan that is gone', say(planned=False) == 'no_plan'
    yield 'ignoring "no plan" does not bring "making the plan" back', say(planned=False, tried=False, notices=up('no_plan_after_start', ignored=True)) == 'no_plan'
    yield 'ignoring a look silences it', say(notices=up('freq_watchdog', ignored=True)) == 'well' and say(notices=up('freq_watchdog')) == 'look'
    yield 'what cannot be seen is said before what needs a look', say(silent=('x',), notices=up('freq_watchdog')) == 'cannot_see'
    yield 'away and learning are calm and in this order', say(away=True, learned=False) == 'away' and say(learned=False) == 'learning'
    yield 'the cause goes with the state', aw.line(F(notices=up('pump_fault_hold', 'freq_watchdog'))).because == ('pump_fault_hold',) and aw.line(F(silent=('a', 'b'))).because == ('a', 'b')
    fig = lambda f=F(), **kw: aw.figures(payload(**kw), f, NOW)
    yield 'the next day is this step to a day on', fig()["next_day"] == [19.0, 21.0]
    yield 'a room nobody reads gives no figure of it', "next_day" not in fig(F(room_read=False))
    yield 'a warm tank is ready now, whatever top-ups are planned', fig()["hot_water_ready"] == "now"
    yield 'a tank that is cold is ready when the plan has it warm', fig(tank=lambda h: 45.0 if h >= 6 else 44.9)["hot_water_ready"] == AT(6)
    yield 'a tank the plan never warms, none read, none at all: no figure', all("hot_water_ready" not in fig(**kw) for kw in (dict(tank=lambda h: 40.0), dict(reading_ok={}), dict(dhw_enabled=False)))
    yield 'heating in this hour is now', fig()["heating_next"] == "now"
    yield 'heating without a pause is now, never resting', fig(runs=((-2, 46),))["heating_next"] == "now"
    yield 'heating later is its time', fig(runs=((0, 1), (14, 15)))["heating_next"] == AT(14)
    yield 'no run ahead rests', fig(runs=())["heating_next"] == "resting" == fig(runs=((0, 2),))["heating_next"]
    yield 'a payload without a planned step says nothing of heating', "heating_next" not in fig(horizon={})
    yield 'comfort and boost plan no heating', "heating_next" not in fig(F(solving=False))
    yield 'no figure without a plan in force or a fresh update', fig(F(planned=False)) == {} == fig(F(heard=False))
    HOUSE = {K.CONF_POWER_ENTITY: "sensor.p", K.CONF_INDOOR_TEMP_ENTITY: "sensor.r"}; LISTED = {K.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.a", "sensor.b"]}
    def got(data=None, config=None, **kw):
        ask = dict(answered=True, limit_minutes=90.0, planned=True, room_c=20.0) | kw
        return aw.facts({**payload(), "input_ages_at": NOW - timedelta(minutes=89), **(data or {})}, HOUSE if config is None else config, {}, NOW, **ask)
    yield 'an update counts until the limit of the plan, a failed one does not', got().heard and not got({"input_ages_at": NOW - timedelta(minutes=91)}).heard and not got(answered=False).heard
    yield 'a house without a meter is learning nothing', not got().learned and got(config={}).learned and got({"house_heat_loss_learned": True}).learned
    yield 'each silent input once, and the forecast', got({"input_problems": [{"input": "b"}, {"input": "a"}, {"input": "b"}], "weather_forecast_stale_hours": 7.0}).silent == ("a", "b", "weather_entity") and got().silent == ()
    yield 'the mode says whether a plan is due', got().solving and not got({"mode": "comfort"}).solving and got({"mode": "off"}).off and not got().off
    yield 'a store that heats the tap through a coil is ready at the temperature its tap needs', "hot_water_ready" not in aw.figures(payload(), F(), NOW, ready_c=99.0) and aw.figures(payload(), F(), NOW, ready_c=0.0)["hot_water_ready"] in ('now',)
    yield 'what stands for good in a healthy house asks nothing: no tank sensor, a set-point under the disinfection temperature', all(say(notices=up(k)) in ('well',) for k in ('dhw_legionella_unverified', 'dhw_legionella_above_setpoint'))
    yield 'an inverter that sleeps is not silent at night, by day it is', tuple(got({'mode': 'auto', 'input_problems': [{'input': K.CONF_PV_PRODUCTION_ENTITY, 'problem': 'unavailable'}], 'solar_radiation': s}).silent for s in (0.0, None, 400.0)) in [((), (), (K.CONF_PV_PRODUCTION_ENTITY,))]
    yield 'the night excuses no other input', got({'mode': 'auto', 'input_problems': [{'input': K.CONF_OUTDOOR_TEMP_ENTITY, 'problem': 'unavailable'}], 'solar_radiation': 0.0}).silent in [(K.CONF_OUTDOOR_TEMP_ENTITY,)]
    yield 'a room sensor is read, silent or not chosen', (got().measured, got(room_c=None).measured, got(config={}, room_c=None, gap='cold_unwatched').measured) == (True, False, None)
    yield 'a silent room is named: the sensor by its slot, the listed rooms by their ids', got(room_c=None).silent == (K.CONF_INDOOR_TEMP_ENTITY,) and got(config=LISTED, room_c=None, silent_rooms=('sensor.a', 'sensor.b')).silent == ('sensor.a', 'sensor.b')
    yield 'rooms the alarm cannot use are not silent: the house is unwatched', (lambda f: (f.silent, f.measured, f.unwatched, f.room_read))(got(config=LISTED, room_c=None, silent_rooms=(), gap='cold_unwatched')) == ((), True, True, False)
    yield 'a zone or a floor with its own sensor counts as a room that is measured', all(got(config=c, room_c=None, gap='cold_unwatched').measured for c in ({K.CONF_ZONE_GROUPS: [{'sensor_entity': 'sensor.z'}]}, {K.CONF_LOWER_FLOOR_TEMP_ENTITY: 'sensor.l'})) and got(config={K.CONF_ZONE_GROUPS: [{}]}, room_c=None, gap='cold_unwatched').measured is None
    yield 'tried once a solve has run', got().tried and not got({"optimization_status": "not_run"}).tried
    before = payload(); kept = json.dumps(before); aw.figures(before, F(), NOW); got(before)
    yield 'reading changes nothing in the payload', json.dumps(before) == kept
    yield 'six languages have every state and no other', len(TEXTS) == 6 and all(set(t['state']) == set(aw.STATES) for t in TEXTS.values())
    yield 'calm and asking are the two halves', CALM | aw.ASKS == set(aw.STATES) and not CALM & aw.ASKS


def load(src):
    mod = types.ModuleType('aw'); exec(compile(src, 'all_well.py', 'exec'), mod.__dict__); return mod


bad = [r for r, ok in rules(load(SRC)) if not ok]
print(sum(1 for _ in rules(load(SRC))), 'rules, refused by the prototype:', bad or 'none')
MUTANTS = (
    ('"too_cold" in by', 'False'), ('"act_now" in by', 'False'), ('not f.heard', 'False'), (' and not by.keys() & {"cannot_see", "look"}', ''), ('{"cannot_see", "look"}', '{"look"}'), ('{"cannot_see", "look"}', '{"cannot_see"}'), ('none and not first', 'none'), ('("starting", first and', '("starting", False and'),
    ('f.measured is False', 'f.measured is None'), ('f.measured is None', 'False'), ('if not ignored or word == "too_cold":', 'if not ignored:'), ('("unwatched", f.unwatched, ())', '("unwatched", False, ())'),
    ('if not ignored or word == "too_cold":', 'if True:'), ('and not waited', ''), ('not f.heard, ()', 'not f.heard, ("update",)'), ('unread = (*f.silent, *by.get("cannot_see", ()))', 'unread = by.get("cannot_see", ())'), ('gap != "cold_unwatched"', 'True'), ('(set(silent_rooms) or {CONF_INDOOR_TEMP_ENTITY})', '{CONF_INDOOR_TEMP_ENTITY}'),
    ('return not dark,', 'return True,'), ('return None, set()', 'return True, set()'), ('unwatched=gap is not None', 'unwatched=False'), ('zone.get("sensor_entity")', 'True'), ('CONF_ROOM_TEMPERATURE_ENTITIES, CONF_LOWER_FLOOR_TEMP_ENTITY))', 'CONF_ROOM_TEMPERATURE_ENTITIES))'), ('return "look" if found', 'return None if found'),
    ('none = f.solving and not f.planned', 'none = not f.planned'), ('not f.learned', 'False'), ('("away", f.away, ())', '("away", False, ())'),
    ('*by.get("cannot_see", ())', ''), ('("off", f.off, ())', '("off", False, ())'), ('"look" in by', 'False'), ('("no_plan", none and not first,', '("no_plan", False,'),
    ('"cold_unwatched": None', '"cold_unwatched": "look"'), ('"price_feed_stale": "cannot_see"', '"price_feed_stale": None'),
    ('if f.room_read and (rooms', 'if (rooms'), ('or ()} - resting(data)', 'or ()}'), ('data["dhw_min_temperature"] if ready_c is None else ready_c', 'data["dhw_min_temperature"]'), ('"dhw_legionella_unverified": None', '"dhw_legionella_unverified": "look"'), ('"dhw_legionella_above_setpoint": None', '"dhw_legionella_above_setpoint": "look"'), ('set() if is_sunlit_interval(data.get("solar_radiation")) else {CONF_PV_PRODUCTION_ENTITY}', '{CONF_PV_PRODUCTION_ENTITY}'), ('else {CONF_PV_PRODUCTION_ENTITY}', 'else {problem["input"] for problem in data.get("input_problems") or ()}'), ('now - PLAN_STEP <', 'now <'), ('now + timedelta(hours=24)]', 'now + timedelta(hours=48)]'),
    ('t if i else "now"', 't'), ('>= (data["dhw_min_temperature"] if ready_c is None else ready_c)', '> data["dhw_min_temperature"]'), ('data.get("dhw_enabled") and ', ''), ('and (data.get("reading_ok") or {}).get("dhw_temperature")', ''),
    ('(run["end"]) > now', '(run["start"]) > now'), ('if runs else "resting"', 'if runs else "now"'), ('"now" if runs and datetime.fromisoformat(opens) <= now else opens', 'opens'), ('if f.solving and h', 'if h'), ('if f.solving and h.get("t"):', 'if f.solving:'),
    ('if not (f.heard and f.planned):', 'if not f.heard:'), ('if not (f.heard and f.planned):', 'if not f.planned:'), ('answered and not late', 'not late'), ('answered and not late', 'answered'),
    (' or not (meter.measured_power or meter.measured_heat)', ''), ('*forecast),', '),'), ('data.get("mode") in SOLVING_MODES', 'True'), ('data.get("mode") == MODE_OFF', 'False'), ('"house_cold": "too_cold"', '"house_cold": "look"'), ('"pump_fault_hold": "act_now"', '"pump_fault_hold": "look"'),
)
alive = []
for a, b in MUTANTS:
    if SRC.count(a) != 1: print('no single place for', a, SRC.count(a)); continue
    try: lives = all(ok for _, ok in rules(load(SRC.replace(a, b))))
    except (KeyError, IndexError, TypeError, ValueError): lives = False      # a figure that is missing is a refusal too
    if lives: alive.append((a, b))
print(len(MUTANTS), 'mutants of the prototype, still alive:', alive or 'none')
sys.exit(bool(bad or alive))
