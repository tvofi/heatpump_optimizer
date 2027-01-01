"""D6-s10 s8: sentences of /root/work/s8.txt that earlier passes left for a full solve, driven by paired solves."""
import asyncio
import contextlib
import importlib.util
import sys
import logging
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

import probelib
from probelib import check

sys.path.insert(0, "custom_components")
import profiles as PR  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    accuracy, config_flow as cf, const as C, dhw_schedule, emitter_learning as EL, emitters as EM, off_restore,
    optimizer as OPT, presets, pump_signals as PS, slab_seed, thermal_model as TM, valve_store as VS,
)
from harness import FakeHass, FakeState  # noqa: E402

logging.disable(logging.CRITICAL)
HERE = Path(__file__).resolve().parent
START = datetime(2026, 1, 15)
H = np.arange(96) / 4
run = asyncio.run
PAIR = ("winter_typical", "winter_extreme")
_record = check


def check(unit, fact, fn, kind="drive"):
    _record(unit, fact, lambda: bool(fn()), kind)


def U(h):
    return "translations/fi.json#" + h


def _load(name):
    """A sibling probe file's rigs, without registering its checks a second time."""
    n = len(probelib.CHECKS)
    spec = importlib.util.spec_from_file_location("s8_rig_" + name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    del probelib.CHECKS[n:]
    return mod


b2 = lru_cache(None)(lambda: _load("b2"))
s7 = lru_cache(None)(lambda: _load("s7"))


def series(price):
    """A named profile, or a hashable (base, ((from_h, to_h, value), ...)) block curve."""
    if isinstance(price, str):
        return PR.prices(price, START)
    p = np.full(96, price[0])
    for a, b, v in price[1]:
        p[(H >= a) & (H < b)] = v
    return p


@lru_cache(None)
def _solve(price, cfg, dhw, two, state, extra):
    c = PR.house(two_zone=two, dhw=dhw)
    c.update(dict(cfg))
    p = TM.ThermalParameters.from_config(c)
    p.dhw_enabled = dhw
    oc = OPT.OptimizationConfig.from_mapping(c)
    extra = dict(extra)
    oc.clamp_planned_levels = extra.get("clamp", oc.clamp_planned_levels)
    if "emitters" in extra:
        p.emitter_output = (("upper", extra["emitters"]), ("lower", extra["emitters"]))
    o = OPT.HeatPumpOptimizer(TM.ThermalModel(p), oc)
    t, w, rain, sun = PR.weather("winter_cold", START)
    if "outdoor" in extra:
        t = np.full(96, extra["outdoor"])
    base = dict(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(t[0]), upper_floor_temperature=21.0,
                lower_floor_temperature=21.0, dhw_temperature=50.0, dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
    base.update(dict(state))
    floors = np.full(96, extra["floor"]) if "floor" in extra else None
    r = o.optimize(inputs=PR.solve_inputs(
        initial_state=TM.ThermalState(**base), prices=series(price), outdoor_temps=t, wind_speeds=w, precipitation=rain,
        solar_radiation=sun, start_time=START, min_temp_floors=floors, space_blocked=extra.get("blocked", False)))
    return r, o


def solve(price="winter_typical", dhw=False, two=False, state=None, extra=None, **cfg):
    key = lambda d: tuple(sorted((d or {}).items()))
    return _solve(price, key(cfg), dhw, two, key(state), key(extra))


def P(r):
    return np.array(r.power_schedule)


def D(r):
    return np.array(r.dhw_power_schedule)


def room(r):
    return np.array(r.room_temp_trajectory)[1:]


def mean_price(x, price):
    p = series(price)
    return float((x * p).sum() / x.sum() / p.mean())


# ---- minimum temperature
def floor_holds(price):
    r, o = solve(price, min_temperature=19.0)
    p = series(price)
    r100, _ = solve((0.0, tuple((i / 4, i / 4 + 0.25, float(v) * 100) for i, v in enumerate(p))), min_temperature=19.0)
    low = np.array([o.config.get_temp_bounds((i // 4) % 24, START + timedelta(minutes=15 * i))[0] for i in range(96)])
    return bool(np.all(room(r) >= low - 0.1) and np.all(room(r100) >= low - 0.1))


check(U("28f47baddf"), "at real and at 100x prices the room holds the minimum (within 0.1 K)", lambda: all(map(floor_holds, PAIR)))


def cold_still_planned():
    r, _ = solve(extra={"outdoor": -30.0}, heat_pump_max_power=1.0)
    return len(P(r)) == 96 and P(r).sum() > 0 and room(r).min() < 16.0


check(U("28f47baddf"), "a morning the pump cannot heat through still gets a plan below the minimum", cold_still_planned)

for price in ("winter_typical", "flat"):
    cost = lambda m, price=price: solve(price, min_temperature=m)[0].predicted_cost
    check(U("e3a0b68378"), f"{price}: lower minimum under the same comfort temperatures costs less",
          lambda cost=cost: cost(16.0) < cost(19.0) < cost(20.5))


def wider_coasts(price):
    dear = series(price) > np.median(series(price))
    e = lambda m: float(P(solve(price, min_temperature=m)[0])[dear].sum())
    low = lambda m: float(room(solve(price, min_temperature=m)[0])[dear].min())
    return e(16.0) <= e(19.0) <= e(20.5) and low(16.0) < low(19.0) < low(20.5)


check(U("dfba1b9d39.1"), "wider band: house coasts lower through dear hours without buying more in them", lambda: all(map(wider_coasts, PAIR)))
check(U("dfba1b9d39.1"), "wider band raises the saving against a thermostat",
      lambda: all(solve(p, min_temperature=16.0)[0].savings_percentage > solve(p, min_temperature=20.5)[0].savings_percentage
                  for p in PAIR))


def cap(price):
    hourly = lambda kw: P(solve(price, heat_pump_max_power=kw)[0]).reshape(24, 4).sum(axis=1) / 4
    return hourly(3.0).max() <= 3.0 + 1e-6 and hourly(6.0).max() <= 6.0 + 1e-6 and hourly(6.0).max() > 3.0


check(U("e9ae1942ae"), "no planned hour holds more than max power; a larger pump buys more in an hour", lambda: all(map(cap, PAIR)))


def lead(u):
    out = []
    for a in (8, 12, 16, 20):
        x = P(solve((1.0, ((a, a + 3, 4.0),)), slab_heat_transfer=u)[0])
        m = (H >= a - 8) & (H < a)
        out.append(float((x[m] * (a - H[m])).sum() / max(x[m].sum(), 1e-9)))
    return float(np.mean(out))


check(U("9a0ed2fc51"), "lower slab transfer: run-up energy bought earlier, mean over four price peaks", lambda: lead(0.15) > lead(2.5))


def to_air(u):
    m = TM.ThermalModel(TM.ThermalParameters.from_config(PR.house(dhw=False) | {"slab_heat_transfer": u}))
    s = TM.ThermalState(room_temperature=20.0, slab_temperature=30.0, outdoor_temperature=0.0)
    return s.slab_temperature - m.simulate_step(s, 0.0, 0.0, dt_hours=0.25).slab_temperature


check(U("9a0ed2fc51"), "a low-transfer slab gives its heat off more slowly", lambda: to_air(0.15) < to_air(2.5))


def no_partial_levels(pmin):
    x = P(solve(extra={"clamp": True}, heat_pump_min_power=pmin)[0])
    return x.sum() > 0 and not np.any((x > 0.05) & (x < pmin - 0.05))


check(U("9636866fe8.1"), "with no duty-cycle reading, no step is planned between zero and the minimum",
      lambda: no_partial_levels(1.0) and no_partial_levels(2.5))


def weights(w):
    profs = ("winter_typical", "shoulder")
    rs = [solve(p, price_weight=w)[0] for p in profs]
    return float(np.mean([mean_price(P(r), p) for r, p in zip(rs, profs)])), float(np.mean([room(r).std() for r in rs]))


check(U("57f58a4f11"), "higher price weight buys at a lower mean price", lambda: weights(3.0)[0] < weights(1.0)[0] < weights(0.3)[0])
check(U("57f58a4f11"), "higher price weight lets room temperature swing more", lambda: weights(3.0)[1] > weights(1.0)[1] > weights(0.3)[1])
check(U("57f58a4f11"), "control: on flat prices there is no cheaper hour to move to",
      lambda: all(abs(mean_price(P(solve("flat", price_weight=w)[0]), "flat") - 1) < 1e-9 for w in (0.3, 3.0)))


def bolder(price):
    dev = lambda m: float(np.abs(room(solve(price, min_temperature=m)[0]) - 21).mean())
    free = all(room(solve(price, min_temperature=m)[0]).min() > m for m in (16.0, 14.0))  # no floor touched
    return free and dev(14.0) > dev(16.0) + 0.2


check(U("db50f2158f"), "widening an untouched range lets the plan stray further from target", lambda: bolder("flat"))

DAYS = ("winter_typical", "winter_moderate", "flat")


def cw(w, price):
    r, _ = solve(price, comfort_weight=w)
    return r.savings_percentage, float(np.abs(room(r) - 21).mean())


check(U("42605df26a"), "weight 5 saves at least as much as 10 and 20",
      lambda: all(cw(5.0, p)[0] >= cw(10.0, p)[0] >= cw(20.0, p)[0] for p in DAYS))
check(U("42605df26a"), "weight 10 stays closer to target than 5",
      lambda: np.mean([cw(10.0, p)[1] for p in DAYS]) < np.mean([cw(5.0, p)[1] for p in DAYS]) - 0.1)


# ---- hot water
def ready(price):
    r, _ = solve(price, dhw=True)
    t = np.array(r.dhw_temp_trajectory)
    return t[24:35].min() >= 44.5 and t[68:89].min() >= 44.5


check(U("585076a5a3"), "tank stays usable through both hot water periods", lambda: all(map(ready, PAIR + ("flat",))))


def follows_cheap():
    got = lambda a, cheap: float(D(solve((1.5, ((a, a + 2, cheap),)), dhw=True)[0])[a * 4:a * 4 + 8].sum())
    pairs = [(got(a, 0.2), got(a, 1.5)) for a in (3, 13)]
    return all(x > y + 0.2 for x, y in pairs)


check(U("585076a5a3"), "heat moves into whichever pre-period hours are made cheap", follows_cheap)

IDLE_DAYS = ("winter_typical", "winter_extreme", "winter_moderate", "shoulder", "flat")
check(U("e3781029ed"), "idle minimum 20 costs less than 45, summed over five price days",
      lambda: sum(solve(p, dhw=True, dhw_idle_min_temperature=20.0)[0].dhw_heating_cost for p in IDLE_DAYS)
      < sum(solve(p, dhw=True, dhw_idle_min_temperature=45.0)[0].dhw_heating_cost for p in IDLE_DAYS))


def before_period(price, litres):
    r, o = solve(price, dhw=True, dhw_daily_consumption=litres)
    return np.array(o._dhw_requirement), np.array(r.dhw_temp_trajectory)


def needed_only():
    for litres in (60.0, 100.0):
        req, t = before_period("flat", litres)
        if not (45.0 <= req[24:35].max() <= 55.0 and req.max() <= 55.0 and t.max() <= 55.3 and t[24] - req[23] <= 1.0):
            return False
    return True


check(U("e6c1ccca89"), "flat prices: tank is brought only to the needed temperature, within usable..limit", needed_only)
check(U("e6c1ccca89"), "an extreme price day fills it higher than the need before the period",
      lambda: (lambda req, t: t[24] - req[23] > 2.0 and t.max() <= 55.3)(*before_period("winter_extreme", 100.0)))

DUE = {"dhw_hours_since_legionella": 720.0}
check(U("1670386dae"), "a due anti-legionella cycle takes the tank above the limit; without one it does not",
      lambda: all(max(solve(p, dhw=True, state=DUE, dhw_setpoint=50.0)[0].dhw_temp_trajectory) > 55.0
                  and max(solve(p, dhw=True, dhw_setpoint=50.0)[0].dhw_temp_trajectory) <= 50.3 for p in PAIR))

COOL_DAYS = ("winter_typical", "shoulder", "summer_typical")


def cooling(rate):
    lead_h, share = [], []
    for litres in (100.0, 200.0):
        for price in COOL_DAYS:
            x = D(solve(price, dhw=True, dhw_cooling_rate=rate, dhw_daily_consumption=litres)[0])
            p = series(price)
            ahead = np.where((H >= 8.5) & (H < 17), 17 - H, (6 - H) % 24)
            ahead[((H >= 6) & (H < 8.5)) | ((H >= 17) & (H < 22))] = 0
            lead_h.append(float((x * ahead).sum() / x.sum()))
            share.append(float(x[p <= np.percentile(p, 34)].sum() / x.sum()))
    return float(np.mean(lead_h)), float(np.mean(share))


check(U("b919d503dc"), "a well-insulated tank is charged further ahead of the period", lambda: cooling(0.05)[0] > cooling(2.0)[0])
check(U("b919d503dc"), "and more of its heat lands in the cheap third of hours", lambda: cooling(0.05)[1] > cooling(2.0)[1])


# ---- sensors
def updated(cfg, states):
    _h, _e, k = b2().coordinator(cfg, states)
    run(k._update_current_state())
    return getattr(k, "_ctx", k)._current_state


def now_state(v, unit):
    return FakeState(str(v), unit=unit, last_updated=datetime.now(timezone.utc))


def sun_state(wm2):
    return updated({C.CONF_SOLAR_RADIATION_ENTITY: "sensor.sun"}, {"sensor.sun": now_state(wm2, "W/m²")})


check(U("7305aa286d"), "the reading becomes the current state's sun and raises solar gain",
      lambda: sun_state(500).solar_radiation == 500 and (lambda m: m.compute_solar_gain(500) > m.compute_solar_gain(0))(
          TM.ThermalModel(TM.ThermalParameters.from_config({}))))


def learns(wm2):
    s = accuracy.AccuracySample(when=START, predicted_temp=20.0, actual_temp=20.2, outdoor_temp=0.0,
                                solar_radiation=sun_state(wm2).solar_radiation)
    return accuracy._refit_pair(s, 5.0, 1.0) is not None


check(U("7305aa286d"), "learning reads it: a sunlit interval is kept out of the heat-loss fit, a dark one is used",
      lambda: learns(0) and not learns(500))
check(U("38f423ad63.1"), "a W/m2 sensor reading is taken as the house's irradiance as is", lambda: sun_state(321).solar_radiation == 321)


def source(kind):
    return _load("b1").fetch(kind)


check(U("5e13ca8ed9.1"), "the chosen source decides: Open-Meteo is fetched only when selected",
      lambda: source(C.SOLAR_SOURCE_OPEN_METEO) and not source(C.SOLAR_SOURCE_WEATHER))

RET = lambda v: updated({C.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.r"},
                        {"sensor.r": now_state(v, "°C")} if v else {})
def seeded(return_c):
    """The slab estimate after the coordinator's own seed rule on the stock floor house."""
    cfg = PR.house(dhw=False)
    p = TM.ThermalParameters.from_config(cfg)
    st = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0)
    slab_seed.seed(TM.ThermalModel(p), st, return_c, PS.PumpSignals(), False, slab_seed.above_room_limit(cfg, p))
    return st.slab_temperature


check(U("706a0e89e0.1"), "the loop-return reading moves the loop's stored heat estimate",
      lambda: RET(30.0).slab_temperature > RET(23.0).slab_temperature + 1)
check(U("9faa630411"), "it gauges the loop's heat: a warmer return raises the slab estimate",
      lambda: RET(30.0).slab_temperature > RET(24.0).slab_temperature)
check(U("9faa630411"), "a far warmer heat-pump return (45 C) makes the plan drop space heating",
      lambda: P(solve(state={"slab_temperature": seeded(45.0)})[0]).sum() < 1.0)


def sig(key, value):
    hass = FakeHass({"binary_sensor.x": FakeState(value)})
    return PS.read(b2_reader(hass, {key: "binary_sensor.x"}))


def b2_reader(hass, cfg):
    from heatpump_optimizer import inputs
    from heatpump_optimizer.entry_config import EntryConfig
    from homeassistant.util import dt as dt_util
    return inputs.entry_reader(hass, EntryConfig.from_mapping(cfg), now=dt_util.utcnow)


DEF, FAULT, ONLINE = C.CONF_HEAT_PUMP_DEFROST_ENTITY, C.CONF_HEAT_PUMP_FAULT_ENTITY, C.CONF_HEAT_PUMP_ONLINE_ENTITY
check(U("d0ae3bc1a6.1"), "on is read as defrosting, off as not (the frost-melting itself is pump physics)",
      lambda: sig(DEF, "on").defrosting is True and sig(DEF, "off").defrosting is False)
check(U("67000caba6.1"), "a defrost interval is not booked as heat the compressor delivered (where the power goes is physics)",
      lambda: EL._cycle_stop_and_refused(TM.ThermalParameters.from_config({}), True, NS(dhw=0.0, space=1.0), False, True, False)[1]
      and not EL._cycle_stop_and_refused(TM.ThermalParameters.from_config({}), True, NS(dhw=0.0, space=1.0), False, False, False)[1])
check(U("cf79e6ef0c.1"), "on is read as a fault and freezes learning, off does not",
      lambda: sig(FAULT, "on").fault is True and sig(FAULT, "on").freeze_reason is not None and sig(FAULT, "off").freeze_reason is None)
check(U("9b1e5bf536.1"), "on is read as reachable, off freezes learning",
      lambda: sig(ONLINE, "on").online is True and sig(ONLINE, "on").freeze_reason is None and sig(ONLINE, "off").freeze_reason is not None)
check(U("aa32d8a7e4.2"), "the sensor's reading is the room temperature the plan starts from",
      lambda: updated({C.CONF_INDOOR_TEMP_ENTITY: "sensor.i"}, {"sensor.i": now_state(19.3, "°C")}).room_temperature == 19.3)


# ---- set-point writes
def setpoint_writes():
    m = s7()
    co_, calls = m.Coord(), []

    async def call(domain, service, data=None, **k):
        if data["entity_id"] == "number.sp":
            calls.append(data["value"])
            co_.hass.states.set("number.sp", FakeState(str(data["value"]), attributes={"min": 5, "max": 63, "step": 0.5}))

    co_.hass.services.async_call = call
    co_.plan.power_schedule = [2.0, 3.5, 1.0, 0.0] * 12

    async def go():
        steps = []
        for i in range(4):
            co_.action = {"mode": "eco", "power": co_.plan.power_schedule[i]}
            await m.pa.apply(co_, m.NOW + timedelta(minutes=15 * i))
            steps.append(len(calls))
        co_.mode = C.MODE_OFF
        await off_restore.async_restore(co_.hass, co_.entry, co_.cfg, "mode_off")
        return steps, calls

    return m.run(go())


check(U("623b045e36"), "with duty Control each plan step writes the set-point", lambda: setpoint_writes()[0] == [1, 2, 3, 4])
check(U("623b045e36"), "turning the optimizer off writes back the value read before the first write (35)",
      lambda: setpoint_writes()[1][-1] == 35 and setpoint_writes()[1][0] != 35)


# ---- two zones, comfort targets
def upper_cold(two):
    e = lambda t: float(P(solve(two=two, state={"upper_floor_temperature": t})[0]).sum())
    return e(18.0) - e(21.0)


check(U("43954aa64f"), "two zones: a cold upper floor changes the plan; one zone does not see it",
      lambda: abs(upper_cold(True)) > 0.5 and abs(upper_cold(False)) < 1e-6)
check(U("43954aa64f"), "two zones: both floors get their own temperature track",
      lambda: (lambda r: not np.allclose(r.upper_temp_trajectory, r.lower_temp_trajectory))(solve(two=True)[0]))


def holds_target(price):
    r, o = solve(price)
    want = np.array([o.config.get_comfort_temp((i // 4) % 24, START + timedelta(minutes=15 * i)) for i in range(96)])
    return float(np.mean(want - room(r))) < 0.5


check(U("ecf94a5ecd.1"), "with no expensive hours (flat prices) the room stays within 0.5 K of the comfort temperatures",
      lambda: holds_target("flat"))


# ---- mould guard
def hot_water_only():
    free = {"floor": 18.5}
    a, _ = solve(dhw=True, extra=free)
    b, _ = solve(dhw=True, extra={**free, "blocked": True})
    return P(b).sum() == 0 and D(b).sum() > 0 and room(b).min() < 18.0 <= room(a).min()


check(U("bab4e9845b"), "hot water only: no space heat, room free-cools under the floor the solve was given", hot_water_only)
check(U("bab4e9845b"), "the warning turns on for that shortfall", lambda: b2().breach(0.6, 0.5) and not b2().breach(0.4, 0.5))


def mold(frsi):
    k = b2().coordinator({C.CONF_MOLD_GUARD_ENABLED: True, C.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.rh",
                          C.CONF_THERMAL_BRIDGE_FRSI: frsi}, {"sensor.rh": "35"})[2]
    k._current_state.room_temperature = 21.0
    return float(k.mold_floor_series(np.array([-15.0]), target_cap=None)[0])


check(U("5c4c799cdd"), "a lower fRsi gives a higher (more cautious) mould floor", lambda: mold(0.65) > mold(0.75) > mold(0.9))
check(U("5c4c799cdd"), "default is 0.75 (that it is Swedish building-code guidance is external)",
      lambda: C.DEFAULT_THERMAL_BRIDGE_FRSI == 0.75, kind="value")

# ---- valve tank
VALVE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_target_kind": "flow", "mixing_valve_write_entity": "number.v",
         "two_zone_mode": "on", "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"}


def learnable(has_outlet):
    p = TM.ThermalParameters.from_config(VALVE)
    return EL._cycle_stop_and_refused(p, has_outlet, NS(dhw=0.0, space=1.0), False, False, False)[0] is None


check(U("2d04dc4c67"), "emitter draw is learned with the outlet sensor, not without", lambda: learnable(True) and not learnable(False))


def flow_needed(scale):
    prm = TM.ThermalParameters.from_config(VALVE)
    prm.emitter_output = (("upper", scale), ("lower", scale))
    loss = np.tile([prm.upper_floor_heat_loss, prm.lower_floor_heat_loss], (4, 1))
    return VS.nzone_flow_set(prm, loss, np.full(4, -12.0), None, None)[0]


check(U("2d04dc4c67"), "emitters learned weak raise the water temperature the plan holds for the house in the cold",
      lambda: flow_needed(0.4) > flow_needed(2.0) + 5)


# ---- wood fire
def early_charge(temp, fire):
    r, _ = solve("flat", dhw=True, state={"dhw_temperature": temp, "external_heat_active": fire})
    return float(D(r)[:8].sum()), np.array(r.dhw_temp_trajectory)[:9]


check(U("d29f0ade2a"), "a detected fire holds back early charging the tank can coast without",
      lambda: early_charge(52.0, False)[0] > 0 and early_charge(52.0, True)[0] == 0 and early_charge(52.0, True)[1].min() >= 44.5)
def detector(enabled):
    _h, _e, k = b2().coordinator({C.CONF_EXTERNAL_HEAT_ENABLED: enabled, C.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.fire"},
                                 {"binary_sensor.fire": now_state("on", None)})
    k._update_external_heat_detection()
    return k._external_heat_active


check(U("d29f0ade2a"), "the fire is acted on only with the detection option on", lambda: detector(True) and not detector(False))

# ---- radiators and floor
check(U("dc9ad64b31.1"), "radiators are given a sub-hour response, floor heating hours",
      lambda: presets._EMITTER_RESPONSE_HOURS[presets.EMITTER_RADIATORS] < 1 <= presets._EMITTER_RESPONSE_HOURS[presets.EMITTER_FLOOR])
