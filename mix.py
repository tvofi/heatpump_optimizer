"""mix.py <first> <last> <out.json>: seeded mixed houses, three hours each, in the tree this process runs in.

Each house: duty mode, mode entity, frequency mode, minimum legs, plan, new plans at odd minutes, boosts, blocks, a held disinfection, a
sweep, the frost hold, outdoor cold, tank, cycle length, order of the two one-minute ticks, a clock that moves at each reading.
Written: every service call by minute, the mode and the frequency entity at each minute's end, the published frequency, the watchdog's strikes.
"""
import asyncio, itertools, json, logging, os, random, sys
from dataclasses import replace
from datetime import timedelta
sys.path[:0] = [os.environ["T"] + "/tests", os.environ["T"] + "/tests/hastub", os.environ["T"] + "/custom_components"]
import plants
from harness import FakeEntry, FakeState
from heatpump_optimizer import boost, pump_arbiter as arb
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
assert os.environ["T"] in arb.__file__, arb.__file__
logging.disable(logging.CRITICAL)
clock, T0, MODE, FREQ = plants._r11ar_dt, plants._R11AR_T0, "select.pump_mode", "number.freq"
OPTIONS = {"three": ["Heating", "DHW (Hot Water)", "Heating + DHW"], "both only": ["Off", "Heating + DHW", "Cooling + DHW"], "none": []}


def house(seed):
    r = random.Random(seed)
    pick = lambda *a: r.choice(a)
    h = {"duty": pick("control", "control", "control", "control", "observe", "off"), "select": pick("three", "three", "three", "three", "both only", "no entity"),
         "freq": pick("control", "control", "control", "observe", "none"), "legs": pick(None, None, 0, 15, (0, 15), (15, 5)),
         "cycle": pick(5, 20, 30, 30, 60), "first": pick("tick", "pass"), "frost": pick(False, False, True), "out": pick(-15.0, -5.0, 5.0),
         "tank": pick(None, 30.0, 40.0, 47.0, 55.0), "switch": pick(True, True, False), "feedback": pick(True, False), "room": pick(19.0, 21.5)}
    weights = pick("sd", "ssd-", "sdb-", "sb", "dddb-", "s-", "ssssdd")
    h["plan"] = "".join(r.choice(weights) for _ in range(12))
    h["new"] = {r.randrange(1, 170): "".join(r.choice(weights) for _ in range(12)) for _ in range(pick(0, 1, 2, 4))}
    span = lambda: (lambda a: (a, a + r.randrange(5, 70)))(r.randrange(0, 140))
    h["events"] = [(pick("boost space", "boost dhw", "block space", "block dhw", "cycle", "sweep", "mode off", "person"), *span()) for _ in range(pick(0, 0, 1, 1, 2, 3))]
    if os.environ.get("FOCUS"):
        h.update(duty="control", select="three", freq="control", legs=pick(None, None, 15, (0, 15), (15, 5), 12), frost=pick(False, False, False, True), tank=pick(40.0, 47.0, 50.0))
        h["plan"] = "".join(r.choice(weights) for _ in range(12))
        h["new"] = {r.randrange(1, 170): "".join(r.choice(pick("sd", "ssd", "sdb")) for _ in range(12)) for _ in range(pick(4, 6, 9))}
        h["events"] = [(pick("cycle", "cycle", "boost space", "boost dhw", "sweep", "person"), *span()) for _ in range(pick(0, 1, 2))]
    q = random.Random(seed * 7 + 1)
    h["pump"] = os.environ.get("PUMP") or q.choice(("ignores", "raises", "late", "sensor"))
    a = q.randrange(0, 120)
    h["window"] = q.choice(((a, a + q.randrange(5, 60)), (0, 999)))
    h["late"] = q.choice((1, 2, 3, 6))
    h["turns"] = sorted({q.randrange(1, 180) for _ in range(q.choice((0, 3, 8)))})
    if h["pump"] != "takes":
        h["select"], h["duty"], h["freq"] = "three", "control", "control"
    return h


def run(seed):
    h = house(seed)
    global MODE
    MODE = "sensor.pump_mode" if h["pump"] == "sensor" else "select.pump_mode"
    clock.freeze(T0)
    hass = plants._r11ar_hass(options=OPTIONS["both only" if h["select"] == "both only" else "three"])
    queue, calls, real_call = [], [], hass.services.async_call
    if MODE.startswith("sensor"):
        hass.states.set(MODE, FakeState("Heating", attributes={"options": OPTIONS["three"]}))

    async def call(domain, service, data=None, **kw):
        if service != "select_option":
            if (data or {}).get("entity_id") == FREQ:
                freqs.append([minute[0], float(data["value"]), hass.states.get(MODE).state if hass.states.get(MODE) else None])
            return await real_call(domain, service, data, **kw)
        calls.append([minute[0], data["option"]])
        inside = h["window"][0] <= minute[0] < h["window"][1]
        if h["pump"] == "raises" and inside:
            raise RuntimeError("cloud time-out")
        if h["pump"] == "ignores" and inside:
            return None
        if h["pump"] == "late":
            queue[:] = [(minute[0] + h["late"], data["option"])]
            return None
        writes.append([minute[0], domain, service, json.dumps(data, sort_keys=True, default=str)])
        hass.states.get(data["entity_id"]).state = str(data["option"])
    hass.services.async_call = call
    freqs, minute, writes = [], [0], []
    hass.states.set("sensor.outdoor", FakeState(str(h["out"]), unit="°C"))
    hass.states.set("sensor.indoor", FakeState(str(h["room"]), unit="°C"))
    hass.states.set("sensor.power", FakeState("1.5", unit="kW"))
    for n, v in (("sensor.sup", 33.0), ("sensor.ret", 30.0), *([("sensor.tank", h["tank"])] if h["tank"] is not None else [])):
        hass.states.set(n, FakeState(str(v), unit="°C"))
    legs = (h["legs"], h["legs"]) if not isinstance(h["legs"], tuple) else h["legs"]
    cfg = {**plants._r11ar_config(duty=h["duty"], frost=h["frost"]), "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0, "optimization_interval": h["cycle"],
           "heat_pump_power_entity": "sensor.power", "heat_pump_supply_temp_entity": "sensor.sup", "heat_pump_return_temp_entity": "sensor.ret",
           "space_setpoint_power_feedback": h["feedback"], "mode_leg_dhw_min_minutes": legs[0], "mode_leg_heat_min_minutes": legs[1]}
    if h["tank"] is not None:
        cfg["dhw_temp_entity"] = "sensor.tank"
    cfg["heat_pump_mode_entity"] = MODE
    if h["select"] == "no entity":
        cfg["heat_pump_mode_entity"] = None
    if h["freq"] == "none":
        cfg["compressor_freq_entity"] = None
    else:
        cfg["freq_control_mode"] = h["freq"]
    if not h["switch"]:
        cfg["heat_pump_switch_entity"] = None
    entry = FakeEntry(data={k: v for k, v in cfg.items() if v is not None}, entry_id=f"mix{seed}")
    c = entry.runtime_data = Coord(hass, entry)
    c._mode, c._freq_last_write = plants._R11AR_AUTO, None

    def plan(duties):
        p = plants._r11ar_plan(duties)
        p.duty_floor_kw = 1.0
        return p
    c._optimization_result = plan(h["plan"])
    c._learned.freq_map.recommend = lambda kw, lo, hi: min(max(20.0 * kw, lo), hi) if kw > 0 else None
    c._learned.observe_frequency = lambda *_a: None
    tick, real = itertools.count(), (clock.now, clock.utcnow)
    live = lambda kind: any(k == kind and a <= minute[0] < b for k, a, b in h["events"])
    inputs, cut = c.arbiter_inputs, c._cut_action
    c.arbiter_inputs = lambda: replace(inputs(), cycle_duty="dhw", disinfecting=True) if live("cycle") else inputs()

    def over(*a):
        cut(*a)
        if live("sweep"):
            c._current_action = {**(c._current_action or {}), "mode": "system_identification", "kind": "power_sweep", "power": 3.0, "dhw_power": 0.0, "heat_pump_on": True}
    c._cut_action = over
    rows, held = [], arb.state_for(c)
    barred = getattr(arb, "barred", None)

    async def day():
        for m in range(180):
            minute[0] = m
            now = T0 + timedelta(minutes=m)
            clock.freeze(now)
            for name in ("sensor.tank", "sensor.sup", "sensor.ret", "sensor.indoor", "sensor.outdoor", "sensor.power"):
                if hass.states.get(name) is not None:
                    hass.states.get(name).last_updated = now
            turned = m in h["new"]
            if queue and queue[0][0] <= m:
                hass.states.get(MODE).state = queue.pop()[1]
                await arb.apply(c)
            if h["pump"] == "sensor":
                hass.states.get(MODE).last_updated = now
                if m in h["turns"]:
                    hass.states.get(MODE).state = "DHW (Hot Water)" if hass.states.get(MODE).state == "Heating" else "Heating"
            for kind, a, b in h["events"]:
                if m == a and kind.startswith(("boost", "block")):
                    what, ch = kind.split()
                    (boost.held_for(c).until if what == "boost" else boost.held_for(c).blocked)[boost.CHANNEL_SPACE if ch == "space" else boost.CHANNEL_DHW] = T0 + timedelta(minutes=b)
                    turned = True
                if m == b and kind.startswith(("boost", "block")):
                    for rec in (boost.held_for(c).until, boost.held_for(c).blocked):
                        rec.pop(boost.CHANNEL_SPACE if kind.endswith("space") else boost.CHANNEL_DHW, None)
                    turned = True
                if kind in ("cycle", "sweep") and m in (a, b):
                    turned = True
                if kind == "mode off" and m in (a, b):
                    c._mode, turned = (plants._R11AR_OFF if m == a else plants._R11AR_AUTO), True
                if kind == "person" and m == a and hass.states.get(MODE) is not None:
                    hass.states.get(MODE).state = "Heating + DHW"
            if m in h["new"]:
                c._optimization_result = plan(h["new"][m])

            def settle():
                for d, s, data in plants._r11ar_settle(hass):
                    writes.append([m, d, s, json.dumps(data or {}, sort_keys=True, default=str)])
            if turned or m % h["cycle"] == 0:
                await c._update_current_state()
                c._last_optimization = clock.now()
                c._cut_action()
                c._observe_frequency()
                await c._actuate_plan()
            settle()
            for what in (("tick", "pass") if h["first"] == "tick" else ("pass", "tick")):
                if what == "pass":
                    await arb.apply(c)
                elif held.wiring is not None:
                    await arb.supply_tick(held, held.wiring)
                settle()
            act = c._current_action or {}
            rows.append([m, hass.states.get(MODE).state, float(hass.states.get(FREQ).state), round(float(act.get("power", 0.0)), 3), round(float(act.get("dhw_power", 0.0)), 3),
                         c._freq_view()["recommended_hz"], c._freq_watchdog.strikes, bool(held.step_pending),
                         None if barred is None else barred(c, c._pump_signals.plan_split(act), *[c._pump_signals][:barred.__code__.co_argcount - 2])])
    clock.now = lambda *a: real[0](*a) + timedelta(milliseconds=next(tick) % 20000)
    clock.utcnow = lambda: real[1]() + timedelta(milliseconds=next(tick) % 20000)
    try:
        asyncio.run(day())
        err = None
    except Exception as e:  # noqa: BLE001
        import traceback
        err = traceback.format_exc()[-600:]
    finally:
        clock.now, clock.utcnow = real
        clock.freeze(None)
    return {"seed": seed, "house": {**h, "new": {str(k): v for k, v in h["new"].items()}}, "rows": rows, "writes": writes, "err": err, "freqs": freqs, "calls": calls}


a, b = int(sys.argv[1]), int(sys.argv[2])
json.dump([run(s) for s in range(a, b)], open(sys.argv[3], "w"))
