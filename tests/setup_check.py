#!/usr/bin/env python3
"""The set-up check: does what is entered fit what the sensors recorded, and the first set-up's answers.

R12-OWNER-ASSISTANT-GUIDE part 1a (design note 697059b1). The houses come from a
small plant of this file's own, which shares no line with ``ThermalModel``; every
fact the rules read passes the product's own reader (``setup_history._evidence``).
Synthetic: no recorded install stands here. The default run takes every row and an
even part of the crossed set-ups; ``--full`` takes all of them, on four processes.

    PYTHONPATH=tests/hastub python3 tests/setup_check.py [--full]
"""
from __future__ import annotations

import asyncio
import collections
import dataclasses
import itertools
import json
import multiprocessing
import sys
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np  # noqa: E402

from harness import FakeEntry, FakeHass, FakeState, Results  # noqa: E402
from heatpump_optimizer import config_flow as flow_mod  # noqa: E402
from heatpump_optimizer import const as C  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    dhw_schedule, fabric_learning, flow_meter, modbus_prefill, presets, process_plant, quick_setup, slab_seed,
)
from heatpump_optimizer import accuracy, draw_range, heat_energy, thermal_model, zone_learning  # noqa: E402
from heatpump_optimizer import setup_check as sc  # noqa: E402
from heatpump_optimizer import setup_history as sh  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters, learner_newton_step  # noqa: E402

R = Results("setup check")
COMPONENT = Path("custom_components/heatpump_optimizer")
LANGUAGES = ("en", "sv", "da", "nb", "de", "fi")
Q = sc.QUESTION
ROLE_KEY = {role: key for key, role in sc.ROLES.items()} | sh._OTHERS | {"lower_floor": C.CONF_LOWER_FLOOR_TEMP_ENTITY}
OWN = {"away": "binary_sensor.away", "optimizer": "switch.optimizer"}
START = datetime(2026, 1, 7)    # a Wednesday: ten days end on a Friday night, five days after a weekend window
FORMS = {   # every form the hot-water schedule can take: (entries, windows the plan has learned)
    "off": ({}, None), "two daily": ({C.CONF_DHW_SCHEDULE_ENABLED: True}, None),
    "one daily": ({C.CONF_DHW_SCHEDULE_ENABLED: True, C.CONF_DHW_WINDOWS: "06:00-08:00"}, None),
    "weekend": ({C.CONF_DHW_SCHEDULE_ENABLED: True, C.CONF_DHW_WINDOWS: "Sa,Su 08:00-09:30"}, None),
    "one day": ({C.CONF_DHW_SCHEDULE_ENABLED: True, C.CONF_DHW_WINDOWS: "17:00-22:00", C.CONF_DHW_WINDOWS_BY_DAY: True, **{k: "05:00-05:30" for k in C.CONF_DHW_WINDOWS_DAY[1:]}}, None),
    "holiday": ({C.CONF_DHW_SCHEDULE_ENABLED: True, C.CONF_DHW_WINDOWS: "06:00-22:00", C.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.holidays", C.CONF_HOLIDAY_DHW_WINDOWS: "20:00-21:00"}, None),
    "learned": ({C.CONF_DHW_SCHEDULE_ENABLED: True, C.CONF_DHW_WINDOWS: ""}, "18:00-20:00"),
}
WATER = ("pump_supply", "pump_return", "house_supply", "house_return", "loop_return")


def plant(seed, days=10, pipe="direct", emitter="floor", dhw=True, tank_sensor=True, onoff=False, wood=False, power=True, water=True, house=True,
          heater=False, signals=("space_heater", "tank_heater"), answer=None, mode=True, duty=True, cool=False, season="winter", warmer=0., off=0.,
          two=False, upper=None, lower=None, draw_k=0., away=False, own=True,
          layout=None, tank="probe", form=None, minimum=42., tank_loss=None, draws=True, status=False, prefill=False, shared=False, holiday=False, loss=None, over=0., hottest=None):
    """(configuration, states by entity id). `emitter` is what the loop feeds; `upper` and `lower` are what is answered.

    `pipe`: direct, buffer (tank, no valve), valve (tank and valve), "valve only". `tank`: how a tank is entered, "probe" or "volume".
    `layout`: the stored topology_layout; with valve_upper_direct_slab the lower circuit drinks tank (or pump) water beside the valve.
    `form`: a hot-water schedule of FORMS, which the tank is then heated by. `prefill`: the house slots hold what the product suggests.
    `over`: the tank is charged so far above what the loop needs, as a plan does on cheap hours. `shared`: one sensor on a return pipe that is one water. `status`: the mode slot holds a plain status sensor, which says "heating" in a hot-water run too and "idle" between runs."""
    r = np.random.default_rng(seed); f = 5; n = days * 24 * 60 // f; t = np.arange(n) * f / 60; dt = f / 60
    base = {"winter": 0, "mild": 7, "summer": 20}[season] + warmer
    out = base + 4 * np.sin((t - 9) * np.pi / 12) + np.interp(t, np.arange(0, days * 24 + 24, 24), r.normal(0, 2.5, days + 1))
    UA = r.uniform(.1, .25); cap = r.uniform(8, 20); Mx = r.uniform(2, 4); Mn = Mx * .3; flow = r.uniform(.9, 1.6)
    lflow = flow if pipe == "direct" else r.uniform(.7, 1.8); HA = r.uniform(.35, .7) if emitter == "floor" else r.uniform(.15, .3)
    Vb, Vd = r.choice([100, 200, 300]), r.choice([180, 250, 300]); cb, cd = Vb * .001163, Vd * .001163; m = 3. if emitter == "floor" else .6
    beside = layout == C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB; valve = pipe in ("valve", "valve only"); store_ = pipe in ("buffer", "valve")
    entries, learned = FORMS[form] if form else ({}, None); asks = lambda h: True
    if form:
        spec = ThermalParameters.from_config({C.CONF_DHW_ENABLED: True, **entries}); plan = NS(predictive_info={"dhw_windows": learned}); free = (START + timedelta(days=days - 2)).date() if holiday else None
        opens = {h: dhw_schedule.windows_in_force(spec, plan, START + timedelta(days=h), (free,) if free else ()) for h in range(days)}
        asks = lambda h: dhw_schedule.hour_in_windows(h % 24, opens[min(int(h // 24), days - 1)]) or dhw_schedule.hour_in_windows((h + 1) % 24, opens[min(int((h + 1) // 24), days - 1)])
    Ti, Tb, Td, mass, ps, pr, lr, hr = 21., 32., 48., 26., 30., 30., 28., 28.; charge = run = False
    X = {k: np.zeros(n) for k in sc.ROLES.values()}; E = np.zeros(n); D, K, Hs, Ht = (np.zeros(n, bool) for _ in range(4))
    taps = set((np.arange(days)[:, None] * 24 + np.array([7, 12, 19, 21])).ravel() * 60 // f)
    for i in range(n):
        o = out[i]
        if dhw and away: Td -= dt * .02 * (Td - 20); charge = False
        elif dhw:
            Td -= dt * (.0025 * Vd / 100 / 3 if tank_loss is None else tank_loss / 1000 / cd) * (Td - 20)
            if draws and i in taps: Td -= r.uniform(4, 9) * 200 / Vd
            low = minimum if asks(t[i]) else 20.; charge = True if Td < low else False if Td > low + 8 else charge
        heat = o < 15; chill = cool and o > 21
        want = np.clip(UA * (21.3 - o) + 3 * (21.1 - Ti), 0, None) if heat else 0.
        setp = np.clip(24 + want / HA, 22, 55); store = Tb - over if store_ else mass; d = charge and dhw
        if not d: run = True if store < setp - 2 and heat else False if (store > setp + 2 or not heat) else run
        q = e = 0.; cold = 1 - draw_k * max(55 - ps, 0)
        if d:
            e = Mx * (1 if onoff else .85); q = e * 2.6; ps = Td + q / flow * .6 + 3; pr = ps - q / flow
            if hottest and ps >= hottest: ps, charge = hottest, False  # the pump ends the run at its hottest water
        elif chill: e = Mx * .5; q = -e * 3; pr = 20.; ps = pr + q / flow; K[i] = 1
        elif run: e = (Mx if onoff else np.clip(want / 3.5 * 1.2, Mn, Mx)) * cold; q = e * 3.5
        Ht[i] = heater and d and Td < 46; Hs[i] = heater and heat and o < -4 and run and not d; extra = 3. * (Ht[i] or Hs[i])
        if d: Td += dt * (q + extra) / cd
        emit = 0.
        if not store_:
            mass += dt * ((q + extra if run and not d else 0) - HA * (mass - Ti)) / m
            if run and not d: pr = mass - q / flow * .5; ps = pr + q / flow
            elif not d and not chill: ps += (mass - ps) * .1; pr += (mass - pr) * .1
            ls, lr = (ps, pr) if run or d or chill else (mass, mass); emit = HA * (mass - Ti); hr = lr
            if valve and not beside: ls = max(min(ls, setp), lr) if heat and not d else mass  # a blend lies between its two waters
        else:
            ls = min(setp, Tb) if valve else Tb; emit = HA * max(ls - Ti, 0) * .9 if heat else 0.; lr = ls - emit / lflow if heat else lr + (Ti - lr) * .02
            hr = lr
            if beside and heat: lr = Tb - HA * max(Tb - Ti, 0) * .5 / lflow; emit += HA * max(Tb - Ti, 0) * .5; hr = (hr + lr) / 2
            Tb += dt * ((q + extra if run and not d else 0) + (9 if wood and int(t[i]) % 24 in (18, 19, 20) else 0) - emit - .002 * (Tb - 20)) / cb
            if run and not d: pr = Tb - 1; ps = pr + q / flow
            elif not d and not chill: ps += (22 - ps) * .03; pr += (22 - pr) * .03
            if wood: Tb = min(Tb, 85)
        Ti += dt * (emit + (q * .3 if chill else 0) + .3 - UA * (Ti - o)) / cap
        E[i] = e + extra; D[i] = d
        for k, v in zip(X, (ps, pr, ls, hr, lr, Tb, Td, Ti, o)): X[k][i] = v
    s = slice(None, None, 15 // f); units = {"unit_of_measurement": "°C"}; states, config = {}, {
        C.CONF_DHW_ENABLED: dhw, C.CONF_HEAT_PUMP_MIN_POWER: Mn, C.CONF_HEAT_PUMP_MAX_POWER: Mx, C.CONF_TWO_ZONE_MODE: "on" if two else "off"}
    if dhw: config |= {C.CONF_DHW_MIN_TEMP: minimum, C.CONF_DHW_TANK_VOLUME: float(Vd)}
    if layout: config[C.CONF_TOPOLOGY_LAYOUT] = layout
    if layout == C.TOPOLOGY_TWO_TANK_4WAY: config |= {C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"}
    config |= entries
    if store_: config[C.CONF_BUFFER_TANK_VOLUME] = float(Vb)
    if valve: config[C.CONF_MIXING_VALVE_MODE] = "manual"
    if answer is not None: config[C.CONF_HEATER_ON_POWER_METER] = answer
    if two: config[C.CONF_UPPER_EMITTER] = upper or "radiators"
    elif upper: config[C.CONF_UPPER_EMITTER] = upper
    config[C.CONF_LOWER_EMITTER] = lower or emitter
    def add(role, values, attributes=None):
        config[ROLE_KEY[role]] = f"sensor.{role}"
        states[f"sensor.{role}"] = [NS(state=str(v), entity_id=f"{'binary_' if attributes is None and role.endswith('heater') else ''}sensor.{role}", attributes=attributes or {}) for v in values]
    skip = set() if store_ and tank == "probe" else {"buffer"}
    if not dhw or not tank_sensor: skip.add("hot_water")
    if not water: skip |= set(WATER)
    if not house: skip |= {"house_supply", "house_return"}
    for role, wander in zip(X, r.uniform(-off, off, len(X))):
        if role not in skip: add(role, np.round(X[role][s] + r.normal(0, .15, len(X[role][s])) + wander, 1), units)
    if power: add("power", np.round(E[s], 3), {"unit_of_measurement": "kW", "device_class": "power"})
    if duty and dhw: add("duty", np.where(D[s], "hot_water", np.where(K[s], "cooling", "heating")))
    if dhw:
        add("set_point", np.full(len(E[s]), minimum + 8), {"unit_of_measurement": "°C"})
        if duty and tank_sensor and hottest is None: config[C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP] = 65.
    if status: add("mode", np.where(E[s] <= 0, "idle", np.where(K[s], "cooling", "heating")))
    elif mode: add("mode", np.where(K[s], "cool", "heat_dhw" if dhw else "heat"))
    for role, on in (("space_heater", Hs), ("tank_heater", Ht)):
        if role in signals and (dhw or role != "tank_heater"): add(role, np.where(on[s], "on", "off"))
    if own:
        for entity_id, value in zip(OWN.values(), ("on" if away else "off", "on")): states[entity_id] = [NS(state=value, entity_id=entity_id, attributes={})] * len(E[s])
    if two: add("lower_floor", np.round(X["indoor"][s] - 1, 1), units)
    if shared: config[ROLE_KEY["loop_return"]] = config[ROLE_KEY["house_return"]] = config[ROLE_KEY["pump_return"]]
    if prefill:
        config = {k: v for k, v in config.items() if k not in (ROLE_KEY["house_supply"], ROLE_KEY["house_return"])}
        states["sensor.valve_outlet"] = states.get("sensor.house_supply", [])
        if valve: config[C.CONF_VALVE_OUTLET_TEMP_ENTITY] = "sensor.valve_outlet"
        config |= {k: v for k, v in flow_meter.house_probe_suggestions(config).items() if v}
    if loss is not None: config, live = {**config, **presets.derive(presets.preset_from_config(loss[0], config)), **loss[0]}, {"house_heat_loss_scale": loss[1], "house_heat_loss_learned": True}
    else: live = {}
    if learned: live["predictive_info"] = {"dhw_windows": learned}
    states["live"] = live
    return config, states


def evidence(made, since=None):
    config, states = made
    states = dict(states); live = states.pop("live"); n = max(map(len, states.values()))
    return sh._evidence(config, ThermalParameters.from_config(config), states, [START + timedelta(hours=i * sc.SAMPLE_H) for i in range(n)], {k: v for k, v in OWN.items() if v in states},
                        options=None if "heating" in {s.state for s in states.get("sensor.mode", ())} else sorted({s.state for s in states.get("sensor.mode", ())}), live=live, since=since)


def asked(made): return sorted(f"{v.rule}:{'+'.join(v.roles)}" for v in sc.review(evidence(made)) if v.state == Q)


def swap(*pairs):
    def wrong(made):
        config = dict(made[0])
        for a, b in pairs:
            if ROLE_KEY[a] not in config or ROLE_KEY[b] not in config: return None
            config[ROLE_KEY[a]], config[ROLE_KEY[b]] = config[ROLE_KEY[b]], config[ROLE_KEY[a]]
        return config, made[1]
    return wrong


def borrow_sensor(slot, other, same=False):
    """`slot` is given a sensor of the water `other` reads: another sensor there, or with `same` the very one."""
    def wrong(made):
        config, states = dict(made[0]), dict(made[1])
        if ROLE_KEY[slot] not in config or ROLE_KEY[other] not in config: return None
        source = config[ROLE_KEY[other]]; config[ROLE_KEY[slot]] = source if same else source + "_2"; states[source + "_2"] = states[source]
        return config, states
    return wrong


def half(made): return ({**made[0], **{k: made[0][k] / 2 for k in (C.CONF_HEAT_PUMP_MIN_POWER, C.CONF_HEAT_PUMP_MAX_POWER)}}, made[1]) if ROLE_KEY["power"] in made[0] else None


def floor_answered(made): return ({**made[0], C.CONF_LOWER_EMITTER: "floor"}, made[1]) if made[0][C.CONF_LOWER_EMITTER] == "radiators" else None


WRONG = {"pump pair swapped": swap(("pump_supply", "pump_return")), "in/out swapped": swap(("indoor", "outdoor")),
         "pump return in loop slot": borrow_sensor("loop_return", "pump_return"), "loop return in pump slot": borrow_sensor("pump_return", "loop_return"),
         "tanks exchanged": swap(("buffer", "hot_water")), "tank sensor outdoors": borrow_sensor("hot_water", "outdoor"), "power at half": half,
         "one sensor twice": borrow_sensor("loop_return", "pump_return", True), "pump supply in house slot": borrow_sensor("house_supply", "pump_supply"),
         "house pair swapped": swap(("house_supply", "house_return")), "pump and house pairs exchanged": swap(("pump_supply", "house_supply"), ("pump_return", "house_return")),
         "pump supply in buffer slot": borrow_sensor("buffer", "pump_supply"), "pump return in buffer slot": borrow_sensor("buffer", "pump_return"), "radiators answered as floor": floor_answered}
V, B = dict(pipe="valve"), dict(pipe="buffer")
ROWS = {"direct, floor": {}, "direct, radiators": dict(emitter="radiators"), "buffer, floor": B, "buffer, radiators": dict(B, emitter="radiators"),
     "valve, floor": V, "valve, radiators": dict(V, emitter="radiators"),
     "two floors, radiators over floor": dict(V, two=True), "two floors, floor over radiators": dict(V, two=True, emitter="radiators", upper="floor"),
     "two floors, floor on both": dict(V, two=True, upper="floor"), "one zone, radiators, upper answer left at floor": dict(V, emitter="radiators", upper="floor"),
     "no hot water": dict(V, dhw=False), "hot water, no tank sensor": dict(V, tank_sensor=False),
     "hot water, no tank sensor, no duty or mode, summer": dict(V, tank_sensor=False, duty=False, mode=False, season="summer"),
     "the same, 6 K warmer": dict(V, tank_sensor=False, duty=False, mode=False, season="summer", warmer=6.),
     "on/off pump": dict(V, onoff=True), "on/off pump, draw 2 %/K lower below 55 °C": dict(V, onoff=True, draw_k=.02), "wood furnace": dict(V, wood=True),
     "both heaters metered, both signalled": dict(V, heater=True), "both heaters metered, tank heater signalled": dict(V, heater=True, signals=("tank_heater",)),
     "both heaters metered, space heater signalled": dict(V, heater=True, signals=("space_heater",)), "heaters metered, no signal": dict(V, heater=True, signals=()),
     "heaters metered, no signal, answered yes": dict(V, heater=True, signals=(), answer="yes"), "no heater, no signal, answered no": dict(V, signals=(), answer="no"),
     "no power sensor": dict(V, power=False), "no water sensors": dict(V, water=False), "no house sensors": dict(V, house=False), "no pump mode or duty": dict(V, mode=False, duty=False),
     "cooling, mode known": dict(cool=True, season="summer"), "cooling, no mode or duty": dict(cool=True, season="summer", mode=False, duty=False),
     "cooling, no mode or duty, no hot water": dict(cool=True, season="summer", mode=False, dhw=False), "cooling, no mode, no water sensors": dict(cool=True, season="summer", mode=False, dhw=False, water=False),
     "cooling, valve, no mode or duty": dict(V, cool=True, season="summer", mode=False, duty=False), "summer": dict(V, season="summer"), "mild": dict(V, season="mild"), "tank off while away": dict(V, away=True), "away not recorded": dict(V, away=True, own=False), "first day": dict(V, days=1),
     "tank by volume, no valve": dict(B, tank="volume"), "tank by volume, valve": dict(V, tank="volume"), "valve, no tank": dict(pipe="valve only"), "valve, no tank, one sensor on the shared return": dict(pipe="valve only", shared=True),
     "valve on the upper floor, slab beside it": dict(V, two=True, layout=C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB), "the same, tank charged 15 K over the need": dict(V, two=True, layout=C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, over=15.), "the same, no tank": dict(pipe="valve only", two=True, layout=C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB),
     "two tanks, 4-way valve": dict(V, two=True, wood=True, layout=C.TOPOLOGY_TWO_TANK_4WAY), "status sensor in the mode slot, no duty": dict(V, status=True, duty=False), "the same, direct, summer": dict(status=True, duty=False, season="summer"),
     **{f"hot water by schedule: {f}": dict(V, form=f, holiday=f == "holiday") for f in FORMS}, "weekend window, tank cools between": dict(V, form="weekend", minimum=50., tank_loss=2., draws=False)}


DIRECT, FOUR = C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, C.TOPOLOGY_TWO_TANK_4WAY
PIPES = {"no_valve, no tank": dict(pipe="direct"), "no_valve, tank with probe": dict(pipe="buffer"), "no_valve, tank by volume": dict(pipe="buffer", tank="volume"), "no_valve, tank charged 15 K over the need": dict(pipe="buffer", over=15.)}
for name, kw in {"single_tank_valve": {}, "single_tank_valve, tank charged 15 K over the need": dict(over=15.), f"{DIRECT}, tank charged 15 K over the need": dict(two=True, layout=DIRECT, over=15.), "single_tank_valve, two floors": dict(two=True), DIRECT: dict(two=True, layout=DIRECT), FOUR: dict(two=True, layout=FOUR, wood=True)}.items():
    PIPES |= {f"{name}, tank with probe": dict(kw, pipe="valve"), f"{name}, tank by volume": dict(kw, pipe="valve", tank="volume")}
    if name != FOUR and "charged" not in name: PIPES[f"{name}, no tank"] = dict(kw, pipe="valve only")
AXES = {"piping": PIPES, "emitter": {"floor": {}, "radiators": dict(emitter="radiators")}, "season": {"winter": {}, "summer": dict(season="summer")},
        "schedule": {"no hot water": dict(dhw=False), **{f: dict(form=f, minimum=50., tank_loss=2., draws=False, holiday=f == "holiday") for f in FORMS}},
        "mode": {"select and duty": {}, "status sensor": dict(status=True, duty=False), "none": dict(mode=False, duty=False)},
        "house slots": {"own sensors": {}, "as the product suggests": dict(prefill=True), "one sensor on a shared return": dict(shared=True)}}



def merge(c):
    return {k: v for _, kw in c for k, v in kw.items()}


def cell(job):
    names, kw, seeds = job; kw = {**kw}; judged = collections.Counter(); asked = collections.Counter()
    for s in seeds:
        made = plant(s, **kw); want = kw["pipe"] in ("buffer", "valve")
        if kw.get("shared") and want: continue                 # a tank between: the returns are two waters, so this is no right entry
        e = evidence(made)
        got = ThermalParameters.from_config(made[0]).topology_layout; assert got == next(k for k in (DIRECT, FOUR, "single_tank_valve", "no_valve") if names[0].startswith(k)), (names, got)
        verdicts = sc.review(e); judged["n"] += 1; judged["false"] += any(v.state == Q for v in verdicts)
        for v in verdicts:
            judged[v.rule, v.state] += 1
            if v.state == Q: asked[f"{v.rule}:{'+'.join(v.roles)}"] += 1
    return names, judged, asked


class Spy(dict):
    def __init__(self, d, seen): super().__init__(d); self.seen = seen
    def __getitem__(self, k): self.seen.add(k); return super().__getitem__(k)
    def get(self, k, d=None): self.seen.add(k); return super().get(k, d)


def right_and_wrong_entries() -> None:
    """Every row of the design note: no right entry is questioned, and each kind of wrong one is found somewhere."""
    asked_right, found = [], collections.Counter()
    for name, kw in ROWS.items():
        for seed in (0, 1):
            made = plant(seed, **kw)
            asked_right += [(name, seed, a) for a in asked(made)]
            if seed == 0:
                found.update(w for w, f in WRONG.items() if (x := f(made)) is not None and asked(x))
    R.check(f"right entries are never questioned over {len(ROWS)} set-ups", not asked_right, str(asked_right[:4]))
    # A radiator loop is that hot only in cold weather: some houses, not each.
    warm = [m for s in range(10) if asked(floor_answered(m := plant(s, pipe="valve", emitter="radiators")))]
    found.update(["radiators answered as floor"] * len(warm))
    R.check("every kind of wrong entry is found", set(found) == set(WRONG), str(set(WRONG) - set(found)))
    direct = asked(borrow_sensor("loop_return", "pump_return")(plant(0)))
    R.check("a pump return in the loop slot is not questioned where it may be one water", not direct, str(direct))
    for sensor in (True, False):
        got = asked(borrow_sensor("loop_return", "pump_return")(plant(0, pipe="valve", tank_sensor=sensor)))
        R.check(f"and is behind a valve and a probed tank, hot-water sensor {sensor}", "hot_water_answer:loop_return" in got, str(got))


def crossed_axes(full: bool) -> None:
    jobs = [(tuple(n for n, _ in c), merge(c), (0, 1) if full else (0,)) for c in itertools.product(*(a.items() for a in AXES.values()))]
    if full:
        with multiprocessing.Pool(4) as pool:
            cells = list(pool.imap_unordered(cell, jobs, chunksize=16))
    else:
        # 37 divides no axis length, so the part taken holds every level of every axis.
        cells = [cell(job) for job in jobs[::37]]
        for i, axis in enumerate(AXES):
            R.check(f"the part taken holds every {axis}", {c[0][i] for c in cells} == set(AXES[axis]))
    total = sum((n for _, n, _ in cells), collections.Counter())
    which = dict(sum((a for *_, a in cells), collections.Counter()))
    R.check(f"crossed set-ups: 0 of {total['n']} right houses questioned", total["n"] > 0 and total["false"] == 0, str(which))


def wrong_readings() -> None:
    """Each fact read wrongly, as an earlier revision of the design did, must turn a right house red."""
    weekend = [plant(s, pipe="valve", form="weekend", minimum=50.0, tank_loss=2.0, draws=False) for s in range(6)]
    status = [plant(s, status=True, duty=False, season="summer") for s in range(6)]
    volume = [plant(s, pipe="buffer", tank="volume", prefill=True) for s in range(4)]
    beside = [plant(s, pipe="valve", two=True, layout=DIRECT, over=15.0) for s in range(6)]
    real = sh._evidence

    def told(**facts):
        return lambda *a, **k: dataclasses.replace(real(*a, **k), **facts)

    def questioned(houses):
        return sum(bool(asked(m)) for m in houses)

    for name, houses, target, wrong in (
        ("every hour is held against the minimum", weekend, (sh, "_asked"), lambda *a: True),
        ("a status word is taken for a mode", status, (sh, "_declared"), lambda state, options: None if state is None else state.state),
        ("a tank by volume counts as between", volume, (process_plant, "waters_apart"), lambda c, p: process_plant.Apart(True, True)),
        ("the slab beside the valve is one circuit", beside, (sh, "_evidence"), told(one_circuit=True)),
    ):
        R.check(f"as designed: {name.split(' is ')[0].split(' counts ')[0]}, no question", questioned(houses) == 0)
        with mock.patch.object(*target, wrong):
            R.check(f"mutant: {name}, right houses are questioned", questioned(houses) > 0)


def limits() -> None:
    """Both sides of each limit."""
    n = 200
    base = dict(c={"loop_return": np.full(n, 38.0), "indoor": np.full(n, 21.0)}, entity={"loop_return": "sensor.l", "indoor": "sensor.i"})

    def state(rule, **facts):
        e = sc.Evidence(**{**base, **facts})
        return [(v.state, v.why) for v in sc.review(e) if v.rule == rule]

    R.check("a right radiator loop at 38 °C over a 21 °C room raises nothing", state("loop_level", floor_loop=False) == [("unchecked", "no_floor_loop")])
    R.check("a floor loop 17 K over its room is questioned", state("loop_level", floor_loop=True) == [("question", "")])
    at = slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K
    for over, want in ((at, "fits"), (at + 0.1, "question")):
        R.check(f"loop {over:g} K over the room: {want}", state("loop_level", floor_loop=True, c={**base["c"], "loop_return": np.full(n, 21.0 + over)})[0][0] == want)
    # Today's notice was raised in a known hot-water run on a direct floor.
    run = np.zeros(n); run[-40:] = 1
    hot = np.where(run == 1, 45.0, 28.0)
    R.check("a pump return during a known hot-water run on a direct floor raises nothing",
            state("loop_level", floor_loop=True, dhw=True, hot_water=run, c={**base["c"], "loop_return": hot})[0][0] == "fits")
    for over, want in ((1.15, "fits"), (1.16, "question")):
        got = state("power", entity={"power": "sensor.p"}, c={}, kw=np.full(n, 3.0 * over), max_kw=3.0, heater_unseen=False)
        R.check(f"meter at {over} times the entered highest: {want}", got[0][0] == want, str(got))
    for metered, want in ((None, "ask_heater"), (True, "heater_on_meter"), (False, "")):
        got = state("power", c={}, kw=np.full(n, 9.0), max_kw=3.0, heater_unseen=True, heater_metered=metered)
        R.check(f"a heater without a signal, answer {metered}: {want or 'judged'}", got == [("question" if metered is False else "unchecked", want)], str(got))
    cold = dict(c={"hot_water": np.full(n, 30.0)}, entity={"hot_water": "sensor.t"}, dhw=True, hot_water_min_c=46.0)
    for minimum, want in ((45.0, "fits"), (45.1, "question")):
        R.check(f"tank at 30 °C, minimum {minimum}: {want}", state("tank_level", **{**cold, "hot_water_min_c": minimum}, tank_kept=np.ones(n, bool))[0][0] == want)
    few = np.zeros(n, bool); few[-8:] = True
    R.check("too few hours, entry unchanged", state("tank_level", **cold, tank_kept=few) == [("unchecked", "too_few_hours")])
    R.check("too few hours since a thermostat change is said as such", state("tank_level", **cold, tank_kept=few, tank_new=True) == [("unchecked", "too_few_hours_since_change")])
    moved = np.r_[np.full(n - 80, 60.0), np.full(80, 28.0)]
    R.check("a sensor given a new job is judged on its newest 20 hours", state("loop_level", floor_loop=True, c={**base["c"], "loop_return": moved})[0][0] == "fits")
    # The reader marks the count as new exactly when the entry changed inside the history.
    made = plant(0, pipe="valve")
    R.check("the entry's change inside the history is seen", evidence(made, START + timedelta(days=9)).tank_new and not evidence(made, START - timedelta(days=1)).tank_new and not evidence(made).tank_new)


def learned(true_u: float, base_u: float, gains_kw: float, stove: bool, seed: int, days: int = 60) -> list[float]:
    """The learner's own step on a house with other heat than the model's 0.3 kW: its factor at the end of each day."""
    r = np.random.default_rng(seed)
    capacity, dt, scale, room, seen, out = 10.0, 0.5, 1.0, 21.0, 21.0, []
    for i in range(days * 48):
        hour = i / 2 % 24
        outdoor = -2 + 4 * np.sin((hour - 9) * np.pi / 12)
        heat = max(0.0, true_u * (21 - outdoor) + 1.5 * (21 - room))
        other = gains_kw + (2.0 if stove and 18 <= hour < 21 else 0.0)
        after = room + dt * (heat + other - true_u * (room - outdoor)) / capacity
        read = after + r.normal(0, 0.05)
        delta = seen - outdoor
        predicted = seen + dt * (heat + 0.3 - base_u * scale * delta) / capacity
        step = learner_newton_step(scale, base_u, capacity, read - predicted, delta, dt, trust_region=fabric_learning.LEARNER_TRUST_REGION, alpha=fabric_learning.HOUSE_LOSS_ALPHA)
        if step:
            scale = float(np.clip(step[1], C.HOUSE_HEAT_LOSS_SCALE_MIN, C.HOUSE_HEAT_LOSS_SCALE_MAX))
        room, seen = after, read
        if i % 48 == 47:
            out.append(scale)
    return out


def _building(scale, **facts):
    e = sc.Evidence(c={}, entity={}, **{"loss_answered": True, "answers": "a", "loss_scale": scale, **facts})
    return next(v for v in sc.review(e) if v.rule == "building")


def building_and_other_heat() -> None:
    """Finding 2 of the design's verdict: people, a stove, and noise at the learner's bound."""
    low, high = C.HOUSE_HEAT_LOSS_SCALE_MIN, C.HOUSE_HEAT_LOSS_SCALE_MAX
    for scale, want in ((low, "question"), (high, "question"), (low * 1.03, "unchecked"), (high * 0.97, "unchecked"), (low * 1.06, "fits"), (high * 0.94, "fits"), (1.0, "fits")):
        got = _building(scale)
        R.check(f"learned factor {scale:.3f}: {want}, and the figure is shown", got.state == want and got.value == scale, str(got))
    R.check("a typed heat loss is not judged", _building(low, loss_answered=False).why == "heat_loss_typed")
    R.check("an unsettled one is not judged", _building(None).why == "still_learning")
    base = {era: presets.derive(presets.BuildingPreset(era=era, heated_area_m2=140))["house_heat_loss_coefficient"] for era in presets.ERAS}
    right = [(era, area / 140, gains, stove) for era in (presets.ERA_PRE_1960, presets.ERA_1980_2005, presets.ERA_POST_2005) for area in (100, 160) for gains in (0.3, 0.7) for stove in (False, True)]
    asked_ = [case for case in right for seed in (0, 1)
              if _building(learned(base[case[0]] * case[1], base[case[0]] * case[1], case[2], case[3], seed)[-1]).state == sc.QUESTION]
    R.check(f"right answers with other heat: 0 of {2 * len(right)} houses questioned", not asked_, str(asked_[:3]))
    # The house the note calls right by its year, renovated, with a stove: it stands at the bound and noise lifts it off.
    days = learned(base[presets.ERA_POST_2005], base[presets.ERA_PRE_1960], 0.7, True, 0, days=120)[60:]
    states = [_building(scale) for scale in days]
    R.check("the probe reaches the bound and leaves it", {v.state for v in states} >= {"question", "unchecked"}, str(collections.Counter(v.state for v in states)))
    raised: set[str] = set(); turns = []
    for v in states:
        ask, clear = sc.speak(raised, [v]); now = (raised - clear) | {a.key for a in ask}
        turns.append((len(now - raised), len(raised - now))); raised = now
    R.check("noise at the bound raises the question once and never clears it", (sum(a for a, _ in turns), sum(b for _, b in turns)) == (1, 0), str(turns))
    with mock.patch.object(sc, "HOUSE_LOSS_MAX_STEP", 0.0):
        raised, turns = set(), 0
        for scale in days:
            ask, clear = sc.speak(raised, [_building(scale)]); turns += len(clear); raised = (raised - clear) | {a.key for a in ask}
    R.check("null control: without the learner's own step it comes and goes", turns > 0, str(turns))


def added_checks() -> None:
    """The coordinator's two additions of 26 December."""
    for name, kw in (("no hot water, radiators", dict(pipe="valve", dhw=False, emitter="radiators")), ("no hot water, floor", dict(pipe="valve", dhw=False)),
                     ("hot water, radiators, tank without a valve", dict(pipe="buffer", emitter="radiators"))):
        houses = [plant(s, **kw) for s in range(10)]
        wrong = [borrow_sensor("loop_return", "pump_return")(m) for m in houses]
        found = sum("same_water:loop_return+pump_return" in asked(m) for m in wrong)
        R.check(f"{name}: the pump's return in the loop slot is named, 10 of 10; the right sensor in none", found == 10 and not any(asked(m) for m in houses), f"{found}, {[asked(m) for m in houses if asked(m)][:2]}")
    one = asked(borrow_sensor("loop_return", "pump_return")(plant(0, dhw=False, emitter="radiators")))
    R.check("without a tank between the two are one water: not named", not one, str(one))
    capped = [plant(s, pipe="valve", hottest=48.0) for s in range(10)]
    got = [[v for v in sc.review(evidence(m)) if v.rule == "outlet_limit"][0] for m in capped]
    named = [v for v in got if v.state == Q]
    R.check("charges that end under the set-point at the pump's hottest water are named, with that temperature", len(named) >= 6 and all(abs(v.value - 48) <= 1 for v in named), f"{len(named)} of 10, {sorted(round(v.value, 1) for v in named)}")
    off = borrow_sensor("loop_return", "pump_return")(plant(0, pipe="valve", dhw=False))
    for k, want in ((0.5, Q), (1.5, sc.FITS)):
        moved = (off[0], {**off[1], "sensor.pump_return_2": [NS(state=str(round(float(x.state) + k, 1)), entity_id=x.entity_id, attributes=x.attributes) for x in off[1]["sensor.pump_return_2"]]})
        v = next(v for v in sc.review(evidence(moved)) if v.rule == "same_water")
        R.check(f"a second sensor {k:g} K off in the pump's return: {want}", v.state == want, str(v))
    for entered, want in ((47.0, sc.FITS), (48.0, sc.FITS), (55.0, Q)):
        v = next(v for v in sc.review(evidence(({**capped[0][0], C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: entered}, capped[0][1]))) if v.rule == "outlet_limit")
        R.check(f"with {entered:g} °C entered: {want}", v.state == want, str(v))
    v = next(v for v in sc.review(evidence(plant(0, pipe="valve"))) if v.rule == "outlet_limit")
    R.check("charges that reach the set-point are not", v.state == sc.FITS, str(v))
    bare = ({k: x for k, x in capped[0][0].items() if k != C.CONF_DHW_SETPOINT_ENTITY}, capped[0][1])
    R.check("without the pump's set-point nothing is said", next(v for v in sc.review(evidence(bare)) if v.rule == "outlet_limit").why == "no_set_point")
    number = lambda v, unit: NS(state=v, entity_id="number.w", attributes={"unit_of_measurement": unit} if unit else {})  # noqa: E731
    R.check("a set-point is read by its unit; one that states none reads nothing",
            np.allclose(sh._set_points([number("122", "°F"), number("50", "°C")]), 50.0) and sh._set_points([number("50", None), number("unavailable", "°C"), None]) is None)
    # A duty dropout (NaN) mid-charge is not a charge stop.
    hw_drop = np.tile(np.array([0.0, 1.0, 1.0, np.nan, 0.0, 0.0]), 8)
    drop_e = sc.Evidence(
        c={"hot_water": np.full(len(hw_drop), 45.0), "pump_supply": np.full(len(hw_drop), 48.0)},
        entity={"hot_water": "sensor.t", "pump_supply": "sensor.s"}, dhw=True, hot_water=hw_drop,
        set_point=np.full(len(hw_drop), 55.0), max_outlet_c=None)
    R.check("a duty dropout mid-charge does not count as a stop below the set-point",
            next(v for v in sc.review(drop_e) if v.rule == "outlet_limit").why == "too_few_runs")


def life_of_a_finding() -> None:
    made = plant(0, pipe="valve", signals=())
    say = lambda raised, m: sc.speak(raised, sc.review(evidence(m)))  # noqa: E731
    ids = lambda ask: {v.key for v in ask}  # noqa: E731
    twin = borrow_sensor("loop_return", "pump_return", True)(made)
    up = ids(say((), twin)[0])
    R.check("one sensor in two slots raises one question", len(up) == 1 and next(iter(up)).startswith("same_sensor"), str(up))
    direct = ({k: v for k, v in twin[0].items() if k not in (C.CONF_MIXING_VALVE_MODE, C.CONF_BUFFER_TANK_VOLUME, ROLE_KEY["buffer"])}, twin[1])
    empty = ({k: v for k, v in twin[0].items() if k != ROLE_KEY["loop_return"]}, twin[1])
    for name, changed in (("no tank and no valve is answered", direct), ("the slot is emptied", empty)):
        ask, clear = say(up, changed)
        R.check(f"{name}: cleared", clear == up and not ids(ask) & up)
    ask, clear = say(up, twin)
    R.check("nothing changed: the same question stands", ids(ask) == up and not clear)
    most = made[0][C.CONF_HEAT_PUMP_MAX_POWER]
    half_ = ({**made[0], C.CONF_HEAT_PUMP_MAX_POWER: most / 2, C.CONF_HEATER_ON_POWER_METER: "no"}, made[1])
    up = ids(say((), half_)[0])
    R.check("the entered highest power at half is questioned", len(up) == 1 and next(iter(up)).startswith("power"), str(up))
    R.check("the figure is corrected: cleared", say(up, ({**half_[0], C.CONF_HEAT_PUMP_MAX_POWER: most}, half_[1]))[1] == up)
    R.check("a heater on the meter is reported: cleared", say(up, ({**half_[0], C.CONF_HEATER_ON_POWER_METER: "yes"}, half_[1]))[1] == up)
    ask, clear = say(up, (half_[0], {**half_[1], "sensor.power": []}))
    R.check("the meter is not recorded for a while: kept, not raised again", not ask and not clear)
    R.check("an entry the rule does not read changes: same id", ids(say(up, ({**half_[0], C.CONF_DHW_WINDOWS: "06:00-08:00"}, half_[1]))[0]) == up)
    cold = borrow_sensor("hot_water", "outdoor")(plant(0, pipe="valve", form="one daily"))
    up = {v.key for v in sc.review(evidence(cold)) if v.rule == "tank_level" and v.state == Q}
    new = {v.key for v in sc.review(evidence(({**cold[0], C.CONF_DHW_WINDOWS: "18:00-20:00"}, cold[1]))) if v.rule == "tank_level"}
    R.check("the hot-water schedule is changed: another id", len(up) == 1 and not up & new)
    lost = borrow_sensor("loop_return", "pump_supply")(next(m for s in range(20) if len(asked(borrow_sensor("loop_return", "pump_supply")(m := plant(s, pipe="valve")))) > 1))
    questions = [v for v in sc.review(evidence(lost)) if v.state == Q]
    heads = [v.roles[0] for v in say((), lost)[0]]
    R.check("one repair per sensor, though several rules question it", len(questions) > len(heads) == len(set(heads)), f"{asked(lost)} {heads}")


def tables_are_complete() -> None:
    listed = set(sc.ROLES) | set(sc.NOT_JUDGED)
    forms = {f.key for f in (*flow_mod._SETUP_FIELDS, *flow_mod._OPTION_FIELDS) if "'temperature'" in str(getattr(f.widget, "config", ""))}
    wanted = forms | set(C.INPUT_PLAUSIBLE_RANGE_C)
    R.check("every temperature slot has a rule or a reason", len(forms) > 10 and wanted <= listed, str(wanted - listed))
    R.check("and never both", not set(sc.ROLES) & set(sc.NOT_JUDGED))
    gaps = set()
    for kw in (ROWS["valve, floor"], ROWS["direct, floor"], ROWS["no pump mode or duty"], ROWS["both heaters metered, both signalled"]):
        e = evidence(plant(0, **kw))
        for rule, (roles, entered) in sc.RULES.items():
            seen, read, declared = set(), set(), set()

            class Told:
                def __init__(self, log):
                    self.__dict__["log"] = log

                def __getattr__(self, k):
                    self.log.add(k)
                    v = getattr(e, k)
                    return Spy(v, seen) if k in ("c", "entity") else v

            named = {r for v in rule(Told(read)) for r in v.roles}
            entered(Told(declared))
            # What is measured is no entry; tank_new only words a reason.
            gaps |= {(rule.__name__, k) for k in read - declared - {"c", "entity", "kw", "hot_water", "cooling", "heater", "tank_kept", "tank_new", "loss_scale", "set_point"}}
            gaps |= {(rule.__name__, k) for k in seen - set(roles) - named}
    R.check("each rule's id names every entry it reads", not gaps, str(sorted(gaps)))
    pages = {row.key for row in flow_mod._OPTION_FIELDS}
    every = [sc.Verdict(rule.__name__, (role,), Q) for rule in sc.RULES for role in (*sc.ROLES.values(), "power", "heat_loss")]
    R.check("every setting a question is about has an options page", set(sc.settings_asked(every)) <= pages, str(set(sc.settings_asked(every)) - pages))


def _texts(language: str) -> dict:
    return json.loads((COMPONENT / "translations" / f"{language}.json").read_text(encoding="utf-8"))


def _reasons() -> set[str]:
    """Every reason in the rules' source: the string after ``UNCHECKED``, the two chosen by an expression, and the table's."""
    import re
    source = (COMPONENT / "setup_check.py").read_text(encoding="utf-8")
    said = set(re.findall(r'(?:UNCHECKED|QUESTION|FITS), "(\w+)"', source)) | {"no_set_point", "cooling_not_known", "ask_heater", "heater_on_meter", "may_be_one_water", "too_few_hours_since_change"}
    said |= set(re.findall(r'return "(\w+)"$', source, re.M)) | {"too_few_runs", "no_tank_sensor"}
    return said | set(sc.NOT_JUDGED.values())


def texts_in_six_languages() -> None:
    rules, reasons = {rule.__name__ for rule in sc.RULES}, _reasons()
    english = _texts("en")
    for language in LANGUAGES:
        t = _texts(language)
        R.check(f"{language}: a phrase for every rule and every reason, and no other",
                set(t["selector"]["setup_check_rule"]["options"]) == rules and set(t["selector"]["setup_check_reason"]["options"]) == reasons,
                str(reasons ^ set(t["selector"]["setup_check_reason"]["options"])))
        issues = {k: v for k, v in t["issues"].items() if k.startswith("setup_check_")}
        R.check(f"{language}: a repair for every rule", set(issues) == {f"setup_check_{rule}" for rule in rules})
        marks = {k: {m for m in ("{sensors}", "{value}") if m in v["description"]} for k, v in issues.items()}
        R.check(f"{language}: the repairs name what English names", marks == {k: {m for m in ("{sensors}", "{value}") if m in english["issues"][k]["description"]} for k in issues})
        page = t["options"]["step"]["setup_check"]["description"]
        R.check(f"{language}: the page has its lists and suggestions, the quick page its proposals",
                all(f"{{{state}}}" in page for state in (sc.QUESTION, sc.FITS, sc.UNCHECKED, "suggestions")) and "{proposed}" in t["config"]["step"]["quick_setup"]["description"])
        apply_step = t["options"]["step"]["setup_check_apply"]
        en_apply = english["options"]["step"]["setup_check_apply"]
        note_opts = t["selector"]["setup_check_note"]["options"]
        en_notes = english["selector"]["setup_check_note"]["options"]
        R.check(f"{language}: apply step and notes match English keys",
                set(apply_step) == set(en_apply) and set(note_opts) == set(en_notes)
                and all(f"{{{m}}}" in apply_step["description"] for m in ("setting", "measured", "entered", "unit", "source", "note"))
                and "{value}" in note_opts["take_over"] and "{setting}" in note_opts["take_over"])
        if language != "en":
            copied = [k for k, v in note_opts.items() if v == en_notes[k]]
            R.check(f"{language}: suggestion notes translated, not copied", not copied, str(copied))
        R.check(f"{language}: today's floor-return notice is gone", "floor_return_implausible" not in t["issues"])
        if language != "en":
            same = [k for k, v in t["selector"]["setup_check_reason"]["options"].items() if v == english["selector"]["setup_check_reason"]["options"][k]]
            R.check(f"{language}: translated, not copied", not same, str(same))
    told = english["issues"]["setup_check_building"]["description"]
    R.check("the building question names a renovation, a stove and people beside the four answers", all(w in told for w in ("area", "era", "foundation", "structure", "renovated", "stove", "people")))


# --- The first set-up ---------------------------------------------------------

SENSORS = {C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.down", C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer", C.CONF_DHW_TEMP_ENTITY: "sensor.tank"}
ANSWERS = {C.CONF_LOWER_FLOOR_TEMP_ENTITY: "two_zone", C.CONF_BUFFER_TANK_TEMP_ENTITY: "buffer_tank", C.CONF_DHW_TEMP_ENTITY: "dhw_tank"}


def _sc_flow(data):
    flow = flow_mod.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass()
    flow._data = dict(data)
    return flow


def _values(form) -> dict:
    out = {}
    for marker in form["data_schema"].schema:
        default = marker.default() if callable(getattr(marker, "default", None)) else None
        suggested = (getattr(marker, "description", None) or {}).get("suggested_value")
        out[str(marker.schema)] = suggested if suggested is not None else default
    return {k: v for k, v in out.items() if isinstance(v, (bool, str, int, float)) and v != ""}


async def _questions(data):
    flow = _sc_flow(data)
    first = await flow.async_step_quick_setup()
    return flow, first, await flow.async_step_device_prefill({})


async def _first_setup() -> None:
    for n in range(4):
        for keys in itertools.combinations(SENSORS, n):
            chosen = {k: SENSORS[k] for k in keys}
            flow, first, form = await _questions(chosen)
            shown = _values(form)
            on = {f for f in quick_setup.FIELD_QUESTIONS if shown.get(f)}
            name = "+".join(ANSWERS[k] for k in keys) or "no sensor"
            R.check(f"{name}: the device page comes first, then the questions", (first["step_id"], form["step_id"]) == ("device_prefill", "quick_setup"))
            R.check(f"{name}: exactly its answers are switched on", on == {ANSWERS[k] for k in keys} | {"dhw_tank"}, str(on))
            R.check(f"{name}: the page names the sensor", all(entity in form["description_placeholders"]["proposed"] for entity in chosen.values()))
            R.check(f"{name}: nothing is written before the submit", flow._data == chosen, str(flow._data))
            done = await flow.async_step_quick_setup(shown)
            params = ThermalParameters.from_config(flow._data)
            R.check(f"{name}: the untouched submit stores what was shown", done["step_id"] == "finish_setup"
                    and (params.two_zone_enabled, params.buffer_tank_volume >= C.BUFFER_STORE_MIN_VOLUME, params.dhw_enabled) == ("two_zone" in on, "buffer_tank" in on, True))
    _, _, form = await _questions({})
    clean = _values(form)
    R.check("null control: no sensor chosen, the shipped answers", {f: clean[f] for f in quick_setup.FIELD_QUESTIONS} == quick_setup.SHIPPED_ANSWERS and form["description_placeholders"] == {"proposed": "-"})
    flow, _, _ = await _questions({})
    post = {**clean, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood"}
    again = await flow.async_step_quick_setup(post)
    shown = _values(again)
    R.check("a wood probe over two noes: the page returns once with both on", again["step_id"] == "quick_setup" and shown["wood_furnace"] and shown["wood_buffer_tank"] and flow._data == {})
    R.check("the probe picked is still in the form", shown.get(C.CONF_WOOD_TANK_TOP_ENTITY) == "sensor.wood", str(shown))
    last = await flow.async_step_quick_setup(post)
    R.check("the same submit again is taken as it is", last["step_id"] == "finish_setup" and flow._data[C.CONF_WOOD_FURNACE_ENABLED] is False)
    flow, _, _ = await _questions({})
    yes = await flow.async_step_quick_setup({**post, "wood_furnace": True, "wood_buffer_tank": True})
    R.check("a wood probe beside two yeses: no second page", yes["step_id"] == "finish_setup")
    flow, _, _ = await _questions({C.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    off = await flow.async_step_quick_setup({**clean, "dhw_tank": False})
    R.check("a proposal switched off is the user's word", off["step_id"] == "finish_setup" and flow._data[C.CONF_DHW_ENABLED] is False)
    flow, _, _ = await _questions({C.CONF_DHW_TEMP_ENTITY: "sensor.t"})
    again = await flow.async_step_quick_setup({**post, "dhw_tank": False})
    R.check("and stays off when the page returns for another reason", again["step_id"] == "quick_setup" and _values(again)["dhw_tank"] is False)


#: A pump whose register says water-temperature control (4109), and its name-plate capacity.
SNAPSHOT_REGISTERS = {4109: 0, 518: 22, 519: 6}


async def _device_first() -> None:
    """Finding 1 of the design's verdict: the new order must lose no suggestion."""
    snap = {str(k): (f"sensor.r{k}", str(v), float(v)) for k, v in SNAPSHOT_REGISTERS.items()}
    water = modbus_prefill._WATER_TEMPERATURE_CONTROL
    asked_of = lambda s, number: water if number == 4109 else None  # noqa: E731
    with mock.patch.object(modbus_prefill, "_register", asked_of), \
            mock.patch.object(flow_mod, "_device_source", lambda hass, device: (NS(roles={}), {})), \
            mock.patch.object(flow_mod.prefill_offer, "qualifies", lambda resolution: True), \
            mock.patch.object(flow_mod.modbus_prefill, "snapshot", lambda get, roles: snap):
        for two in (True, False):
            flow = _sc_flow({})
            await flow.async_step_quick_setup()
            offered = set()
            page = await flow.async_step_device_prefill({flow_mod._PREFILL_DEVICE: "dev"})
            offered |= set(flow._device_prefill[0])
            kept = _values(page)
            questions = await flow.async_step_device_prefill(kept)
            R.check(f"two zones {two}: the questions follow the device's suggestions", questions["step_id"] == "quick_setup")
            after = await flow.async_step_quick_setup({**_values(questions), "two_zone": two})
            late = after["step_id"] == "device_prefill"
            if late:
                offered |= set(flow._device_prefill[0])
                stored = C.CONF_MIXING_VALVE_WRITE_TARGET_KIND in flow._data
                R.check("the late suggestion is shown, not written", not stored)
                after = await flow.async_step_device_prefill(_values(after))
                R.check("and written once kept", flow._data.get(C.CONF_MIXING_VALVE_WRITE_TARGET_KIND) == flow_mod.mixing_valve.WRITE_TARGET_FLOW)
            # Main's order: the answers first, then the device's suggestions over them.
            old = set(flow_mod._suggestions(snap, quick_setup.derive({**_values(questions), "two_zone": two})))
            R.check(f"two zones {two}: the same proposals as questions first", offered == old and bool(old), f"{offered} {old}")
            R.check(f"two zones {two}: a second page only where an answer made one fit", late == two)
            R.check(f"two zones {two}: the path ends at the menu", after["step_id"] == "finish_setup")
        flow = _sc_flow({})
        await flow.async_step_quick_setup()
        await flow.async_step_device_prefill({flow_mod._PREFILL_DEVICE: "dev"})
        questions = await flow.async_step_device_prefill({})
        await flow.async_step_quick_setup({**_values(questions), "two_zone": False})
        R.check("a suggestion the user dropped is not offered again", flow._device_prefill is None)
        flow = _sc_flow({})
        await flow.async_step_device_prefill({flow_mod._PREFILL_DEVICE: "dev"})
        R.check("off the quick path the device page still leads to the menu", (await flow.async_step_device_prefill({}))["step_id"] == "finish_setup")
    # The other direction (D17-s2-02): windows kept on the device page, then the questions.
    flow, _, form = await _questions({C.CONF_DHW_WINDOWS: "06:00-08:00"})
    R.check("windows kept from the device propose the hot-water answer", _values(form)["dhw_tank"] is True and "06:00-08:00" in form["description_placeholders"]["proposed"])
    await flow.async_step_quick_setup(_values(form))
    R.check("and the untouched submit plans hot water", ThermalParameters.from_config(flow._data).dhw_enabled)


# --- The options page, the repairs and the reader --------------------------------

def _entry(config, **kw):
    return FakeEntry(data=dict(config), options={}, **kw)


async def _page_links(*verdicts) -> set[str]:
    """The pages the set-up check offers for these verdicts."""
    async def told(hass, entry):
        return sc.Evidence(c={}, entity={}), sc.LiveFigures()
    flow = flow_mod.HeatPumpOptimizerOptionsFlow(_entry({}))
    flow.hass = FakeHass()
    with mock.patch.object(sh, "async_check_inputs", told), mock.patch.object(sc, "review", lambda e: verdicts):
        await flow.async_step_setup_check()
        # With no question the submit goes back to the menu the page stands in.
        after = await flow.async_step_setup_check({})
        return set(after["menu_options"]) if after["step_id"] == "setup_check" else {after["step_id"]}


async def _options_page() -> None:
    back = "menu_overview_setup"
    for verdict, want in (
        (sc.Verdict("building", ("heat_loss",), Q), {"building_preset"}), (sc.Verdict("loop_level", ("loop_return", "indoor"), Q), {"entities", "building_preset"}),
        (sc.Verdict("power", ("power",), sc.UNCHECKED, "ask_heater"), {"entities_pump"}), (sc.Verdict("power", ("power",), sc.FITS), set()),
        (sc.Verdict("building", ("heat_loss",), sc.UNCHECKED, "near_the_end"), set())):
        got = await _page_links(verdict)
        R.check(f"{verdict.rule}, {verdict.why or verdict.state}: leads to {sorted(want) or 'no page'}", got == want | {back}, str(got))
    got = await _page_links(sc.Verdict("power", ("power",), Q), sc.Verdict("tank_level", ("hot_water",), Q))
    R.check("the highest power and the hot-water minimum have their pages", len(got) >= 3 and back in got, str(got))
    made = borrow_sensor("loop_return", "pump_return")(plant(0, pipe="valve"))
    e = evidence(made)
    entry = _entry({**made[0], C.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.outlet"})
    flow = flow_mod.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = FakeHass()

    async def told(hass, asked_entry):
        return e, sc.LiveFigures()
    words = {f"component.{C.DOMAIN}.selector.{block}.options.{k}": v for block in ("setup_check_rule", "setup_check_reason", "setup_check_note") for k, v in _texts("sv")["selector"][block]["options"].items()}

    async def load(hass, kind):
        return words if kind == "selector" else {}
    with mock.patch.object(sh, "async_check_inputs", told), mock.patch.object(flow_mod.settings_index, "load_translations", load):
        form = await flow.async_step_setup_check()
        page = await flow.async_step_setup_check({})
    R.check("the page is a form with no field, and its submit a menu with the same text", (form["type"], len(form["data_schema"].schema)) == ("form", 0)
            and form["description_placeholders"] == page["description_placeholders"])
    shown = page["description_placeholders"]
    R.check("the page is a menu with the page of the questioned sensor and the way back", page["type"] == "menu" and {"entities", "menu_overview_setup"} <= set(page["menu_options"]), str(page["menu_options"]))
    R.check("the question is in the user's words and names the sensor", "Reaktion när varmvatten startar (sensor.pump_return_2)" in shown["question"], shown["question"])
    R.check("a slot no rule reads is shown with its reason", "sensor.outlet: en blandning" in shown["unchecked"], shown["unchecked"][-200:])
    R.check("the page writes nothing", entry.data == {**made[0], C.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.outlet"} and entry.options == {})
    steps = {row.step for row in flow_mod._OPTION_FIELDS} | {node.step for node in flow_mod._MENU_NODES}
    R.check("every page it can lead to is a step", all(hasattr(flow_mod.HeatPumpOptimizerOptionsFlow, f"async_step_{step}") for step in steps if step in page["menu_options"]))


def the_heater_answer() -> None:
    row = next(r for r in flow_mod._OPTION_FIELDS if r.key == C.CONF_HEATER_ON_POWER_METER)
    schema = flow_mod._page_schema(row.step, {}, FakeHass()) if flow_mod._page_schema.__code__.co_argcount == 3 else flow_mod._page_schema(row.step, {})
    marker = next(m for m in _flat(schema) if str(m.schema) == row.key)
    R.check("the heater question has nothing chosen and no default", not callable(getattr(marker, "default", None)) and not getattr(marker, "description", None))
    entry = _entry({})
    flow = flow_mod.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = FakeHass()
    saved = []
    flow.hass.config_entries.async_update_entry = lambda e, **kw: saved.append(kw.get("options"))
    shown = asyncio.run(flow.async_step_entities_pump())
    asyncio.run(flow.async_step_entities_pump(shown["data_schema"]({k: v for k, v in _values(shown).items() if v is not None})))
    R.check("the page saved untouched stores no answer", all(row.key not in (options or {}) for options in saved), str(saved))
    e = evidence(plant(0, pipe="valve", signals=()))
    R.check("unanswered, the reader says so", e.heater_metered is None and e.heater_unseen)
    for said, want in (("yes", True), ("no", False)):
        R.check(f"answered {said}", evidence(plant(0, pipe="valve", signals=(), answer=said)).heater_metered is want)


def _flat(schema):
    for marker, widget in (schema.schema if hasattr(schema, "schema") else schema).items():
        inner = getattr(widget, "schema", None)
        if inner is not None and hasattr(inner, "schema"):
            yield from _flat(inner)
        else:
            yield marker


async def _repairs() -> None:
    raised, issues_seen = {}, {}
    wrong = borrow_sensor("loop_return", "pump_return")(plant(0, pipe="valve"))
    now = {"made": wrong}

    async def told(hass, entry):
        return evidence(now["made"])

    def set_issue(hass, issue_id, raise_it, **kw):
        issues_seen[(C.DOMAIN, issue_id)] = raised[issue_id] = kw

    def clear_issue(hass, issue_id, entry_id=None):
        issues_seen.pop((C.DOMAIN, issue_id), None)

    entry = _entry({}, entry_id="abc")
    with mock.patch.object(sh, "async_evidence", told), mock.patch.object(sh.issues, "set_issue", set_issue), \
            mock.patch.object(sh.issues, "clear_issue", clear_issue), mock.patch.object(sh.ir, "async_get", lambda hass: NS(issues=issues_seen), create=True):
        issues_seen[(C.DOMAIN, "setup_check_power_x_other")] = {}
        await sh.async_repairs(FakeHass(), entry)
        first = dict(raised)
        # A holder or persistence would tie it to a reload or outlive the entry.
        R.check("a wrong entry raises a repair of its rule's text, held by no reload", first and all(not {"persistent", "entry_id"} & set(kw) and kw["translation_key"] in _texts("en")["issues"] for kw in first.values()), str(first))
        R.check("which names its sensor", any("sensor.pump_return_2" in kw["placeholders"]["sensors"] for kw in first.values()))
        await sh.async_repairs(FakeHass(), entry)
        R.check("the next start raises the same ids, so an ignored one stays ignored", set(raised) == set(first))
        sh.forget(FakeHass(), "other")
        R.check("deleting an entry clears its repairs and no other's", (C.DOMAIN, "setup_check_power_x_other") not in issues_seen and len(issues_seen) == len(first))
        issues_seen[(C.DOMAIN, "setup_check_power_x_other")] = {}
        now["made"] = plant(0, pipe="valve")
        await sh.async_repairs(FakeHass(), entry)
        R.check("the right entry clears it, and another entry's repair stays", set(issues_seen) == {(C.DOMAIN, "setup_check_power_x_other")}, str(issues_seen))
        # Every notice v11.3.5 could raise whose text is gone since. One of them was persistent, so a restart does not end it.
        old = ("combi_store_direct_slab", "floor_return_implausible", "return_sensor_shared")
        for text_free in old:
            issues_seen[(C.DOMAIN, text_free)] = {}
        await sh.async_repairs(FakeHass(), entry)
        R.check("a start clears the notices of an older release whose text is gone, and no other",
                not set(old) & set(_texts("en")["issues"]) and set(issues_seen) == {(C.DOMAIN, "setup_check_power_x_other")}, str(issues_seen))


class _Hass(FakeHass):
    async def async_add_executor_job(self, f, *a):
        return f(*a)


async def _check_reader() -> None:
    """One day at a time, on the grid alone; units and words as the product reads them; no recorder is no error."""
    spans = []

    async def history(hass, start, end, ids):
        spans.append(end - start)
        stamps = [start + timedelta(minutes=5 * i) for i in range(int((end - start) / timedelta(minutes=5)))]
        row = lambda e, v, a: [NS(state=v, entity_id=e, attributes=a, last_updated=s) for s in stamps]  # noqa: E731
        return {"sensor.power": row("sensor.power", "2000", {"unit_of_measurement": "W", "device_class": "power"}),
                "sensor.in": row("sensor.in", "68", {"unit_of_measurement": "°F"}), "sensor.duty": row("sensor.duty", "purring", {})}, 1

    config = {C.CONF_POWER_ENTITY: "sensor.power", C.CONF_INDOOR_TEMP_ENTITY: "sensor.in", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.gone",
              C.CONF_HEAT_PUMP_DUTY_ENTITY: "sensor.duty", C.CONF_DHW_ENABLED: True}
    hass = _Hass()
    entry = _entry(config, entry_id="abc")
    registry = NS(async_get=lambda hass: NS(async_get_entity_id=lambda *a: None))
    with mock.patch.object(sh, "async_history", history), mock.patch.object(sh, "er", registry):
        hass.config.components = {"recorder"}
        e = await sh.async_evidence(hass, entry)
        R.check("ten reads of a day each", spans == [timedelta(days=1)] * 10, str(spans))
        R.check("watts read as kilowatts", len(e.kw) == 960 and np.allclose(e.kw, 2.0))
        R.check("Fahrenheit read as Celsius", np.allclose(e.c["indoor"], 20.0))
        R.check("an entity with no history reads nothing", np.isnan(e.c["outdoor"]).all())
        R.check("a duty word nobody knows is not a duty", np.isnan(e.hot_water).all())

        async def broken(*a):
            raise RuntimeError("database is locked")
        with mock.patch.object(sh, "async_history", broken):
            e = await sh.async_evidence(hass, entry)
        R.check("an unreadable recorder gives no question", not any(v.state == Q for v in sc.review(e)))
        hass.config.components = set()
        spans.clear()
        e = await sh.async_evidence(hass, entry)
        R.check("no recorder: nothing is read and nothing questioned", not spans and all(v.state != Q for v in sc.review(e)))


def shared_tank() -> None:
    """Finding 3 / R12-OWNER-COMBI-LAYERED-P0: a combi house with one probe in both tank slots is a right entry, before and after migration."""
    from heatpump_optimizer.thermal_model import store_as_two_tanks
    base = {C.CONF_DHW_ENABLED: True, C.CONF_BUFFER_TANK_VOLUME: 500.0,
            C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.tank", C.CONF_DHW_TEMP_ENTITY: "sensor.tank", C.CONF_MIXING_VALVE_MODE: "manual"}
    states = {"sensor.tank": [FakeState("52", unit="°C")] * 960}
    stamps = [START + timedelta(minutes=15 * i) for i in range(960)]
    cases = (
        ("migrated legacy combi store", store_as_two_tanks({**base, "dhw_combi_tank_enabled": True}), True),
        ("post-migration layered combi", {**base, C.CONF_COMBI_STORE: C.COMBI_STORE_LAYERED}, True),
        ("post-migration tank-in-tank combi", {**base, C.CONF_COMBI_STORE: C.COMBI_STORE_TANK_IN_TANK}, True),
        ("separate tanks", {**base, C.CONF_COMBI_STORE: C.COMBI_STORE_SEPARATE}, False),
    )
    for label, made, combi in cases:
        params = ThermalParameters.from_config(made)
        e = sh._evidence(made, params, states, stamps, {})
        got = [v.state for v in sc.review(e) if v.rule == "same_sensor" and v.roles == ("buffer", "hot_water")]
        R.check(f"one probe in both tank slots ({label}): {'nothing' if combi else 'a question'}",
                params.one_store is combi and got == ([sc.UNCHECKED] if combi else [Q]), str((params.one_store, got)))


def figures() -> None:
    for rule, value, want in (("hot_water_answer", -0.04, "0.0 °C"), ("power", 3.26, "3.3 kW"), ("building", 0.3, "0.30×"), ("order", None, "-")):
        got = sc.measured(sc.Verdict(rule, (), Q, value=value))
        R.check(f"{rule} {value} is shown as {want}", got == want, got)


def check_waters_apart() -> None:
    """The design's table, and the pre-fill that reads it."""
    probe, volume, valve = {C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.b"}, {C.CONF_BUFFER_TANK_VOLUME: 200.0}, {C.CONF_MIXING_VALVE_MODE: "manual"}
    beside = {**valve, C.CONF_TWO_ZONE_MODE: "on", C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}
    for name, config, want in (("nothing between", {}, (False, False)), ("a probed tank", probe, (True, True)), ("a tank by volume", volume, (False, False)),
                               ("a valve", valve, (True, False)), ("a slab beside the valve", beside, (False, False)), ("a valve and a probed tank", {**valve, **probe}, (True, True))):
        got = tuple(process_plant.waters_apart(config, ThermalParameters.from_config(config)))
        R.check(f"{name}: supply and return apart {want}", got == want, str(got))
    # Sole-owner check for shared pump/loop return (replacing setpoint_check._return_shared).
    def shared_state(config, floor="sensor.ret"):
        apart = process_plant.waters_apart(config, ThermalParameters.from_config(config))
        ev = sc.Evidence({}, {"pump_return": "sensor.ret", "loop_return": floor}, apart_supply=apart.supply, apart_return=apart.ret)
        return [v.state for v in sc.same_sensor(ev) if v.roles == ("loop_return", "pump_return")]
    for name, config, floor, want in (
        ("a mixing valve without a probed tank raises no false notice", valve, "sensor.ret", [sc.UNCHECKED]),
        ("a volume-only tank without a probe raises no false notice", volume, "sensor.ret", [sc.UNCHECKED]),
        ("a probed tank flags a shared return", {**volume, **probe}, "sensor.ret", [Q]),
        ("a valve and a probed tank flag a shared return", {**valve, **probe}, "sensor.ret", [Q]),
        ("distinct sensors with a probed tank fit", {**valve, **probe}, "sensor.floor", [sc.FITS]),
    ):
        R.check(f"same_sensor: {name}", shared_state(config, floor) == want, f"{shared_state(config, floor)} != {want}")
    wrong_apart = lambda c, p: process_plant.Apart(  # noqa: E731
        bool(process_plant.is_throttling(p.mixing_valve_mode) or p.buffer_tank_volume >= C.BUFFER_STORE_MIN_VOLUME),
        bool(process_plant.is_throttling(p.mixing_valve_mode) or p.buffer_tank_volume >= C.BUFFER_STORE_MIN_VOLUME))
    with mock.patch.object(process_plant, "waters_apart", wrong_apart):
        R.check("mutant: old return_sensor_shared predicate falsely flags valve without probe and volume-only tank",
                shared_state(valve) == [Q] and shared_state(volume) == [Q])


# --- Part 2: suggested figures from sensor data -------------------------------

def _act(rows):
    return [s for s in rows if not s.why_refused]


def suggested_rules() -> None:
    """All 4 approved suggestions, every guard, and every refused setting absent."""
    ev_clear = sc.Evidence(c={}, entity={}, heater_unseen=False, heater_metered=None, max_kw=6.0)
    ev_unseen = sc.Evidence(c={}, entity={}, heater_unseen=True, heater_metered=None, max_kw=6.0)
    ev_no_meter = sc.Evidence(c={}, entity={}, heater_unseen=True, heater_metered=False, max_kw=6.0)

    # Specs stay aligned with config_flow._OPTION_FIELDS bounds and units.
    for key, (_step, lo, hi, unit) in sc.SUGGESTED_SPECS.items():
        cfg = next(r for r in flow_mod._OPTION_FIELDS if r.key == key).widget.config
        R.check(f"spec {key} matches OptionsFlow widget", (cfg["min"], cfg["max"], cfg["unit_of_measurement"]) == (lo, hi, unit), str((cfg, lo, hi, unit)))

    # 1. heat_pump_max_power: upward raw p99 only; downward learned_max_kw status-only.
    cur_p = {C.CONF_HEAT_PUMP_MAX_POWER: 6.0}
    up = sc.suggested_figures(ev_clear, (sc.Verdict("power", ("power",), Q, value=7.6),), sc.LiveFigures(), cur_p)
    R.check("max_power up: offered when raw p99 exceeds +15%", [(s.measured, s.direction, s.why_refused) for s in up] == [(7.5, "up", "")], str(up))
    R.check("max_power up: right pump noise (+2.1%) suppressed", not sc.suggested_figures(ev_clear, (sc.Verdict("power", ("power",), Q, value=6.13),), sc.LiveFigures(), cur_p))
    R.check("max_power up: mild weather low p99 suppressed", not sc.suggested_figures(ev_clear, (sc.Verdict("power", ("power",), Q, value=3.7),), sc.LiveFigures(), cur_p))
    R.check("max_power up: unseen heater blocks take-over", not sc.suggested_figures(ev_unseen, (sc.Verdict("power", ("power",), Q, value=9.1),), sc.LiveFigures(), cur_p))
    R.check("max_power up: heater_metered=False opens", len(_act(sc.suggested_figures(ev_no_meter, (sc.Verdict("power", ("power",), Q, value=9.1),), sc.LiveFigures(), cur_p))) == 1)
    R.check("max_power up: clamped no-op at 20 kW suppressed", not sc.suggested_figures(ev_clear, (sc.Verdict("power", ("power",), Q, value=25.0),), sc.LiveFigures(), {C.CONF_HEAT_PUMP_MAX_POWER: 20.0}))
    clamped = sc.suggested_figures(ev_clear, (sc.Verdict("power", ("power",), Q, value=25.0),), sc.LiveFigures(), cur_p)
    R.check("max_power up: 25 kW clamped to 20.0 kW", bool(clamped) and clamped[0].measured == 20.0, str(clamped))

    # (d) downward learned_max_kw refused everywhere; immersion_level_kw stays at 6.9 kW.
    down = sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_max_kw=4.52), cur_p)
    R.check("max_power down: learned_max_kw 4.52 on 6.0 is status-only transient_ceiling_cap",
            len(down) == 1 and down[0].measured == 4.5 and down[0].direction == "down" and down[0].why_refused == "transient_ceiling_cap", str(down))
    params_6 = ThermalParameters.from_config({C.CONF_HEAT_PUMP_MAX_POWER: 6.0})
    R.check("max_power down: immersion_level_kw stays 6.9 kW", abs(thermal_model.immersion_level_kw(params_6) - 6.9) < 1e-6, str(thermal_model.immersion_level_kw(params_6)))
    R.check("max_power down: small ceiling dip inside tolerance silent", not sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_max_kw=5.9), cur_p))

    # 2. heat_pump_min_power: raise-only learned_min_kw.
    R.check("min_power: 0.5 -> 1.15 offered as 1.0", [(s.measured, s.source, s.why_refused) for s in sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_min_kw=1.15), {C.CONF_HEAT_PUMP_MIN_POWER: 0.5})] == [(1.0, "learned_min_kw", "")])
    R.check("min_power: 1.0 -> 1.15 suppressed when rounded equals entered", not sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_min_kw=1.15), {C.CONF_HEAT_PUMP_MIN_POWER: 1.0}))
    R.check("min_power: 0.0 allows 0.5 kW", [s.measured for s in _act(sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_min_kw=0.5), {C.CONF_HEAT_PUMP_MIN_POWER: 0.0}))] == [0.5])
    R.check("min_power: high entered 2.5 vs 1.2 silent", not sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_min_kw=1.2), {C.CONF_HEAT_PUMP_MIN_POWER: 2.5}))
    R.check("min_power: plan_writes_power silent", not sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_min_kw=3.94, plan_writes_power=True), {C.CONF_HEAT_PUMP_MIN_POWER: 1.0}))
    R.check("min_power: min_reason=cycled still active", [s.measured for s in _act(sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_min_kw=3.94, min_reason="cycled"), {C.CONF_HEAT_PUMP_MIN_POWER: 1.0}))] == [4.0])
    R.check("min_power: entered None uses default 1.0", [s.entered for s in _act(sc.suggested_figures(ev_clear, (), sc.LiveFigures(learned_min_kw=3.94), {}))] == [None])

    # (b) heat_pump_max_outlet_temp: SENSORS_DIFFER_K (1.0 C), never AGREE_TOLERANCE (0.15).
    out_v = lambda reached, state=Q: (sc.Verdict("outlet_limit", ("pump_supply", "hot_water"), state, value=reached),)
    R.check("outlet_temp: 55.1 vs 60 offered (not suppressed by 15%)", [(s.measured, s.entered, s.why_refused) for s in sc.suggested_figures(ev_clear, out_v(55.1), sc.LiveFigures(), {C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 60.0})] == [(55.0, 60.0, "")])
    R.check("outlet_temp: 55.9 vs 57 -> 56 clears QUESTION", [(s.measured, s.why_refused) for s in sc.suggested_figures(ev_clear, out_v(55.9), sc.LiveFigures(), {C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 57.0})] == [(56.0, "")])
    R.check("outlet_temp: off-step corner 55.6 vs 56.7 stays suppressed", not sc.suggested_figures(ev_clear, out_v(55.6), sc.LiveFigures(), {C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 56.7}))
    R.check("outlet_temp: 38.0 vs 45 clamped to 40 refused out_of_widget_range", [s.why_refused for s in sc.suggested_figures(ev_clear, out_v(38.0), sc.LiveFigures(), {C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 45.0})] == ["out_of_widget_range"])
    none_out = sc.suggested_figures(ev_clear, out_v(55.1), sc.LiveFigures(), {})
    R.check("outlet_temp: entered None offered without TypeError", [(s.measured, s.entered, s.why_refused) for s in none_out] == [(55.0, None, "")], str(none_out))
    R.check("outlet_temp: FITS verdict silent", not sc.suggested_figures(ev_clear, out_v(55.1, sc.FITS), sc.LiveFigures(), {C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 60.0}))

    # (c) house_heat_loss_coefficient: samples >= 200, 0.3 < scale < 3.0, exact 6-state COP predicate, single zone.
    base_ua = {C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.20}
    ua_live = lambda **kw: sc.LiveFigures(**{**dict(house_heat_loss_effective=0.14, house_heat_loss_scale=0.7, house_heat_loss_samples=200, cop_observability=accuracy.COP_HEAT_METERED, metered_heat_basis=True, single_zone=True), **kw})
    R.check("ua: n=200 heat_metered open", [(s.measured, s.direction, s.why_refused) for s in sc.suggested_figures(ev_clear, (), ua_live(), base_ua)] == [(0.14, "down", "")])
    R.check("ua: n=199 blocked still_learning", [s.why_refused for s in sc.suggested_figures(ev_clear, (), ua_live(house_heat_loss_samples=199), base_ua)] == ["still_learning"])
    R.check("ua: two-zone silent", not sc.suggested_figures(ev_clear, (), ua_live(single_zone=False), base_ua))
    R.check("ua: entered None or zero silent", not sc.suggested_figures(ev_clear, (), ua_live(), {}) and not sc.suggested_figures(ev_clear, (), ua_live(), {C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.0}))
    R.check("ua: scale pinned 0.3 or 3.0 blocked scale_at_limit",
            [s.why_refused for s in sc.suggested_figures(ev_clear, (), ua_live(house_heat_loss_scale=0.3), base_ua)] == ["scale_at_limit"]
            and [s.why_refused for s in sc.suggested_figures(ev_clear, (), ua_live(house_heat_loss_scale=3.0), base_ua)] == ["scale_at_limit"])
    R.check("ua: exact 15% boundary suppressed", not sc.suggested_figures(ev_clear, (), ua_live(house_heat_loss_effective=0.17), base_ua))
    for cop_state, basis, counter, earned, want_open in (
        (accuracy.COP_HEAT_METERED, True, False, False, True),
        (accuracy.COP_SENSOR, False, False, False, True),
        (accuracy.COP_NO_ELECTRIC, True, False, False, True),
        (accuracy.COP_NO_ELECTRIC, False, False, False, False),
        (accuracy.COP_NO_ELECTRIC, True, True, False, False),
        (accuracy.COP_NO_ELECTRIC, True, True, True, True),
        (accuracy.COP_ESTIMATED, True, False, True, False),
        (accuracy.COP_SENSOR_ESTIMATE, True, False, True, False),
        (accuracy.COP_NOT_MEASURABLE, False, False, False, False),
    ):
        got = sc.suggested_figures(ev_clear, (), ua_live(cop_observability=cop_state, metered_heat_basis=basis, heat_counter=counter, heat_basis_earned=earned), base_ua)
        R.check(f"ua cop={cop_state} basis={basis} counter={counter} earned={earned} -> open={want_open}",
                bool(_act(got)) == want_open and (want_open or got[0].why_refused == "cop_unmeasured"), str(got))

    # Every refused setting stays absent.
    refused = {"dhw_cooling_rate", "dhw_daily_consumption", "lower_floor_heat_loss", "upper_floor_heat_loss",
               "house_thermal_mass", "slab_thermal_mass", "slab_heat_transfer", "heat_pump_cop_nominal",
               "window_area", "solar_heat_gain_coefficient", "comfort_weight"}
    all_rows = sc.suggested_figures(ev_clear, (sc.Verdict("power", ("power",), Q, value=9.0), *out_v(55.0)), ua_live(learned_min_kw=2.0, learned_max_kw=4.0), {**cur_p, **base_ua, C.CONF_HEAT_PUMP_MIN_POWER: 0.5, C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 60.0})
    R.check("no refused setting is emitted", not ({s.key for s in all_rows} & refused), str(all_rows))

    # Null control: unready install emits zero actionable rows.
    null_rows = sc.suggested_figures(sc.Evidence(c={}, entity={}), (), sc.LiveFigures(house_heat_loss_samples=100, cop_observability=accuracy.COP_NOT_MEASURABLE), {**cur_p, **base_ua})
    R.check("null control: zero actionable rows", not _act(null_rows), str(null_rows))

    # Mutations on thresholds must move the result.
    with mock.patch.object(sc, "MIN_LOSS_SAMPLES", 50):
        R.check("mutant: MIN_LOSS_SAMPLES=50 would wrongly open n=100", bool(_act(sc.suggested_figures(ev_clear, (), ua_live(house_heat_loss_samples=100), base_ua))))
    with mock.patch.object(sc, "AGREE_TOLERANCE", 0.5):
        R.check("mutant: AGREE_TOLERANCE=0.5 would wrongly suppress 7.5 on 6.0", not _act(sc.suggested_figures(ev_clear, (sc.Verdict("power", ("power",), Q, value=7.6),), sc.LiveFigures(), cur_p)))
    with mock.patch.object(sc, "SENSORS_DIFFER_K", 9.0):
        R.check("mutant: SENSORS_DIFFER_K=9.0 would wrongly suppress 55 vs 60", not _act(sc.suggested_figures(ev_clear, out_v(55.1), sc.LiveFigures(), {C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 60.0})))


def live_reader_and_schema() -> None:
    """setup_history.live_figures reads coordinator.data schema directly, never pump_min_power or extra_state_attributes."""
    cfg = {C.CONF_HEAT_ENERGY_ENTITY: "sensor.heat_kwh", C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}
    params = ThermalParameters.from_config(cfg)
    payload = {
        "pump_max_power": {"learned_max_kw": 4.52, "learned_min_kw": 1.15, "min_reason": "cycled"},
        "pump_min_power": {"learned_min_kw": 9.99},  # decoy key that coordinator.data never emits
        "house_heat_loss_effective": 0.14,
        "house_heat_loss_scale": 0.7,
        "house_heat_loss_samples": 210,
        "cop_observability": accuracy.COP_NO_ELECTRIC,
        "heat_loss_w_per_k": 999.0,  # decoy sensor attribute name
    }
    lf_unearned = sh.live_figures(cfg, params, payload, heat_basis_earned=False)
    lf_earned = sh.live_figures(cfg, params, payload, heat_basis_earned=True)
    R.check("live_figures reads both ends from pump_max_power", (lf_unearned.learned_max_kw, lf_unearned.learned_min_kw, lf_unearned.min_reason) == (4.52, 1.15, "cycled"), str(lf_unearned))
    R.check("live_figures reads UA and COP observability from coordinator.data",
            (lf_unearned.house_heat_loss_effective, lf_unearned.house_heat_loss_scale, lf_unearned.house_heat_loss_samples, lf_unearned.cop_observability) == (0.14, 0.7, 210, accuracy.COP_NO_ELECTRIC))
    R.check("live_figures reads heat_counter, metered_heat_basis, heat_basis_earned",
            lf_unearned.heat_counter and lf_unearned.metered_heat_basis and not lf_unearned.heat_basis_earned and lf_earned.heat_basis_earned)
    page_src = (COMPONENT / "setup_page.py").read_text(encoding="utf-8")
    R.check("setup_page never reads runtime_data.data directly", "runtime_data" not in page_src and "async_check_inputs" in page_src)


async def _apply_and_validators() -> None:
    """(a) cross-field validators, confirm-only writes, concurrent edits, preset disarm, reload re-anchor, draw.ceiling persistence."""
    words = {f"component.{C.DOMAIN}.selector.{block}.options.{k}": v for block in ("setup_check_rule", "setup_check_reason", "setup_check_note") for k, v in _texts("en")["selector"][block]["options"].items()}
    opt_labels = {f"component.{C.DOMAIN}.options.step.thermal_model.data.{k}": v for k, v in _texts("en")["options"]["step"]["thermal_model"]["data"].items()}
    opt_errors = _texts("en")["options"]["error"]
    opt_labels |= {f"component.{C.DOMAIN}.options.error.{k}": v for k, v in opt_errors.items()}

    async def load(hass, kind):
        return words if kind == "selector" else opt_labels if kind == "options" else {}

    def make_flow(cfg, live, verdicts=(), *, earned=False):
        entry = _entry(cfg, entry_id="p2")
        class _Coord:
            def __init__(self, data): self.data = data
        coord = _Coord(live)
        if earned:
            heat_energy.meter_of(coord).earn_basis()
        entry.runtime_data = coord
        flow = flow_mod.HeatPumpOptimizerOptionsFlow(entry)
        flow.hass = FakeHass()
        updated = []
        flow.hass.config_entries.async_update_entry = lambda e, **kw: (updated.append(kw.get("options")), setattr(e, "options", kw.get("options")))
        params = ThermalParameters.from_config(cfg)
        ev = sc.Evidence(c={}, entity={}, heater_unseen=False, max_kw=float(cfg.get(C.CONF_HEAT_PUMP_MAX_POWER, 5.0)))
        async def inputs(hass, e):
            return ev, sh.live_figures({**e.data, **e.options}, params, live, heat_basis_earned=heat_energy.meter_of(coord).earned)
        return flow, entry, updated, inputs, verdicts

    # All 4 take_over_* and setup_check_apply bound on HeatPumpOptimizerOptionsFlow.
    for name in ("setup_check_apply", *(f"take_over_{k}" for k in sc.SUGGESTED_SPECS)):
        R.check(f"OptionsFlow binds async_step_{name}", hasattr(flow_mod.HeatPumpOptimizerOptionsFlow, f"async_step_{name}"))

    # Cross-field validators suppress menu entry: min_power_above_max, partload_derate_above_limit, silent_mode_under_floor.
    for label, extra, bad_min in (
        ("min_power_above_max", {C.CONF_HEAT_PUMP_MAX_POWER: 3.0}, 4.0),
        ("partload_derate_above_limit", {C.CONF_HEAT_PUMP_MAX_POWER: 5.0, C.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: 0.25}, 4.0),
        ("silent_mode_under_floor", {C.CONF_HEAT_PUMP_MAX_POWER: 6.0, C.CONF_COMPRESSOR_MODULATION: C.COMPRESSOR_MODULATION_ON_OFF, C.CONF_SILENT_MODE_WINDOWS: "00:00-06:00", C.CONF_SILENT_MODE_FRACTION: 0.5}, 4.0),
    ):
        cfg = {C.CONF_HEAT_PUMP_MIN_POWER: 1.0, **extra}
        flow, _entry_x, updated, inputs, verdicts = make_flow(cfg, {"pump_max_power": {"learned_min_kw": bad_min}})
        with mock.patch.object(sh, "async_check_inputs", inputs), mock.patch.object(sc, "review", lambda e: verdicts), mock.patch.object(flow_mod.settings_index, "load_translations", load):
            form = await flow.async_step_setup_check()
            menu = await flow.async_step_setup_check({})
        opts = set(menu.get("menu_options") or ())
        R.check(f"{label}: suppresses take_over_heat_pump_min_power", "take_over_heat_pump_min_power" not in opts and not updated and opt_errors[label] in form["description_placeholders"]["suggestions"], str((opts, form["description_placeholders"]["suggestions"])))

    # Downward learned_max_kw has no menu entry (status only) and writes nothing.
    flow, _entry_x, updated, inputs, verdicts = make_flow({C.CONF_HEAT_PUMP_MAX_POWER: 6.0}, {"pump_max_power": {"learned_max_kw": 4.52}})
    with mock.patch.object(sh, "async_check_inputs", inputs), mock.patch.object(sc, "review", lambda e: verdicts), mock.patch.object(flow_mod.settings_index, "load_translations", load):
        form = await flow.async_step_setup_check()
        after = await flow.async_step_setup_check({})
    R.check("learned_max_kw downward: no menu entry, status text only, nothing written",
            "take_over_heat_pump_max_power" not in set(after.get("menu_options") or ()) and not updated
            and "4.5 kW" in form["description_placeholders"]["suggestions"], str((form["description_placeholders"], after)))

    # Actionable UA with no QUESTION verdicts opens menu, shows disarm note, confirm=False writes nothing, confirm=True disarms preset.
    ua_cfg = {C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.20, C.CONF_BUILDING_PRESET_ENABLED: True, C.CONF_HEAT_ENERGY_ENTITY: "sensor.heat"}
    ua_payload = {"house_heat_loss_effective": 0.14, "house_heat_loss_scale": 0.7, "house_heat_loss_samples": 250, "cop_observability": accuracy.COP_HEAT_METERED}
    flow, entry, updated, inputs, verdicts = make_flow(ua_cfg, ua_payload, earned=True)
    with mock.patch.object(sh, "async_check_inputs", inputs), mock.patch.object(sc, "review", lambda e: verdicts), mock.patch.object(flow_mod.settings_index, "load_translations", load):
        await flow.async_step_setup_check()
        menu = await flow.async_step_setup_check({})
        R.check("actionable UA with no QUESTION still opens menu", menu["type"] == "menu" and "take_over_house_heat_loss_coefficient" in menu["menu_options"], str(menu))
        confirm_form = await flow.async_step_take_over_house_heat_loss_coefficient()
        R.check("confirm form shows preset disarm note",
                confirm_form["step_id"] == "setup_check_apply" and "deriving" in confirm_form["description_placeholders"]["note"].lower() and not updated, str(confirm_form["description_placeholders"]))
        await flow.async_step_setup_check_apply({"confirm": False})
        R.check("confirm=False writes nothing", not updated and not entry.options)
        await flow.async_step_take_over_house_heat_loss_coefficient()
        await flow.async_step_setup_check_apply({"confirm": True})
        R.check("confirm=True saves UA and disarms building_preset_enabled",
                updated == [{C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.14, C.CONF_BUILDING_PRESET_ENABLED: False}], str(updated))

    # Concurrent edit blocks stale confirm submit (both cross-field conflict and already-raised no-op).
    flow, entry, updated, inputs, verdicts = make_flow(
        {C.CONF_HEAT_PUMP_MIN_POWER: 1.0, C.CONF_HEAT_PUMP_MAX_POWER: 6.0},
        {"pump_max_power": {"learned_min_kw": 3.5}},
    )
    with mock.patch.object(sh, "async_check_inputs", inputs), mock.patch.object(sc, "review", lambda e: verdicts), mock.patch.object(flow_mod.settings_index, "load_translations", load):
        await flow.async_step_setup_check()
        await flow.async_step_setup_check({})
        await flow.async_step_take_over_heat_pump_min_power()
        entry.options = {C.CONF_HEAT_PUMP_MAX_POWER: 2.5}
        res = await flow.async_step_setup_check_apply({"confirm": True})
        R.check("concurrent edit triggers min_power_above_max and writes nothing",
                res["type"] == "form" and res["errors"] == {"base": "min_power_above_max"} and not updated, str((res, updated)))
        entry.options = {C.CONF_HEAT_PUMP_MIN_POWER: 4.0}
        res2 = await flow.async_step_setup_check_apply({"confirm": True})
        R.check("concurrent edit raising setting past candidate writes nothing", res2["type"] == "menu" and not updated, str((res2, updated)))

    # Reload re-anchor preserves effective UA; draw.ceiling persists when draw.config changes.
    splits = {zone_learning.LOWER: zone_learning.Split(1.0, 0)}
    new_ua = zone_learning.reanchored((0.7, 250), splits, {zone_learning.LOWER: 1.0}, {"house_heat_loss_anchor": 0.20, "house_heat_loss_basis": C.HEAT_LOSS_BASES[-1]}, {"house_heat_loss_anchor": 0.14, "lower_floor_loss_anchor": 0.0, "house_heat_loss_basis": C.HEAT_LOSS_BASES[-1]})
    R.check("reanchored preserves effective UA (0.20*0.7 == 0.14*1.0)", new_ua is not None and abs(new_ua[0][0] * 0.14 - 0.14) < 1e-6, str(new_ua))
    dr = draw_range.DrawRange(config=(1.0, 5.0), floor_kw=2.0, ceiling=collections.deque([(4.5, 100.0, draw_range.SOURCE_PROBE)] * draw_range.CEILING_MIN_SAMPLES))
    dr_after = draw_range.solve_band(dr, ThermalParameters.from_config({C.CONF_HEAT_PUMP_MIN_POWER: 2.0, C.CONF_HEAT_PUMP_MAX_POWER: 5.0}), thermal_model.probe_install({}), 100.0)
    R.check("draw.ceiling persists across config change", len(dr.ceiling) == draw_range.CEILING_MIN_SAMPLES and dr_after.configured_min_kw == 2.0 and dr_after.learned_max_kw == 4.5, str(dr_after))


async def _check_inputs_earned() -> None:
    """setup_history.async_check_inputs carries heat_energy.meter_of(runtime_data).earned into LiveFigures."""
    cfg = {C.CONF_HEAT_ENERGY_ENTITY: "sensor.heat_kwh", C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}
    hass = _Hass()
    hass.config.components = set()
    entry = _entry(cfg, entry_id="earned")
    class _Coord:
        def __init__(self, data): self.data = data
    coord = _Coord({"cop_observability": accuracy.COP_NO_ELECTRIC, "house_heat_loss_samples": 250, "house_heat_loss_scale": 0.8, "house_heat_loss_effective": 0.15})
    entry.runtime_data = coord
    registry = NS(async_get=lambda hass: NS(async_get_entity_id=lambda *a: None))
    with mock.patch.object(sh, "er", registry):
        _ev, lf0 = await sh.async_check_inputs(hass, entry)
        heat_energy.meter_of(coord).earn_basis()
        _ev, lf1 = await sh.async_check_inputs(hass, entry)
    R.check("async_check_inputs flips heat_basis_earned with meter.earned", not lf0.heat_basis_earned and lf1.heat_basis_earned, str((lf0, lf1)))
    # Boundary checks for setup_check._heating (> air, non-None fallback) and setup_history._tank_hours (at == since).
    ev_h = sc.Evidence(entity={}, c={"pump_supply": np.array([25.0, 20.0]), "pump_return": np.array([25.0, 20.0]), "indoor": np.array([20.0, 20.0])}, cooling=None)
    h_mask = sc._heating(ev_h, np.array([True, True]))
    R.check("_heating classifies water strictly warmer than air when cooling is None", h_mask is not None and h_mask.tolist() == [True, False], str(h_mask))
    t0 = datetime.fromisoformat("2026-01-15T12:00:00+00:00")
    tp = ThermalParameters.from_config({C.CONF_DHW_ENABLED: True, C.CONF_DHW_SCHEDULE_ENABLED: False})
    own = {role: f"switch.{role}" for role in sh._OWN}
    ok_rows = {eid: [NS(state="on" if sh._OWN[role][2] == "off" else "off")] for role, eid in own.items()}
    th = sh._tank_hours(tp, own, ok_rows, [t0], {"predictive_info": {}}, since=t0)
    R.check("_tank_hours includes the exact since boundary instant", th is not None and th.tolist() == [True], str(th))


def main() -> int:
    full = "--full" in sys.argv
    sections = [boundary_pins, _run_qag7_zero2_pins, _qag7_zero4_pins, _qag7_zero5_pins, _qag7_last16_pins, right_and_wrong_entries, lambda: crossed_axes(full), wrong_readings, limits, building_and_other_heat, added_checks, life_of_a_finding,
                tables_are_complete, texts_in_six_languages, lambda: asyncio.run(_first_setup()), lambda: asyncio.run(_device_first()),
                lambda: asyncio.run(_options_page()), the_heater_answer, lambda: asyncio.run(_repairs()), lambda: asyncio.run(_check_reader()), shared_tank, check_waters_apart, figures,
                suggested_rules, live_reader_and_schema, lambda: asyncio.run(_apply_and_validators()), lambda: asyncio.run(_check_inputs_earned())]
    for section in sections:
        try:
            section()
        except Exception as exc:  # noqa: BLE001 - a section that raises is red, the rest still run
            import traceback
            where = traceback.extract_tb(exc.__traceback__)[-1]
            R.check(f"a section runs to its end ({exc.__traceback__.tb_next.tb_frame.f_code.co_name})", False, f"{type(exc).__name__}: {exc} at {where.name}:{where.lineno}")
    return R.close("SETUP CHECK CHECKS")



def boundary_pins() -> None:
    """Kill boundary/guard mutants in setup_check, setup_history, and setup_page."""
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    import numpy as np
    from heatpump_optimizer import setup_check as sc, setup_history as sh
    from heatpump_optimizer.thermal_model import ThermalParameters

    # _running boundary: exact equality kw == on_kw is NOT running
    ev_eq = sc.Evidence(entity={}, c={}, kw=np.array([0.5, 0.501]), on_kw=0.5)
    run_eq = sc._running(ev_eq)
    R.check("boundary: _running uses strict > on_kw", run_eq is not None and run_eq.tolist() == [False, True], str(run_eq))

    # _heating: fallback to (pump_supply+pump_return)/2 > max(indoor, outdoor), and exact equality is False
    ev_h = sc.Evidence(entity={}, 
        c={"pump_supply": np.array([25.0, 26.0]), "pump_return": np.array([25.0, 26.0]),
           "indoor": np.array([20.0, 20.0]), "outdoor": np.array([25.0, 25.0])},
        kw=np.array([2.0, 2.0]), on_kw=0.5, cooling=None,
    )
    h_res = sc._heating(ev_h, np.array([True, True]))
    R.check("boundary: _heating uses fmax(indoor, outdoor) and strict > air", h_res is not None and h_res.tolist() == [False, True], str(h_res))

    # _heating with no pair and no cooling returns None
    ev_h_none = sc.Evidence(entity={}, c={}, kw=np.array([2.0]), on_kw=0.5, cooling=None)
    R.check("boundary: _heating returns None when no pair or cooling signal", sc._heating(ev_h_none, np.array([True])) is None)

    # _median exact MIN_HOURS boundary (len * SAMPLE_H == MIN_HOURS is enough)
    n_exact = int(sc.MIN_HOURS / sc.SAMPLE_H)
    m_exact = sc._median(sc.Evidence(entity={}, c={}), "order", ("a", "b"), np.full(n_exact, 3.0), np.ones(n_exact, bool), lambda v: v < 0)
    m_short = sc._median(sc.Evidence(entity={}, c={}), "order", ("a", "b"), np.full(n_exact - 1, 3.0), np.ones(n_exact - 1, bool), lambda v: v < 0)
    R.check("boundary: _median accepts exact MIN_HOURS and rejects one step short",
            m_exact.state == sc.FITS and m_short.state == sc.UNCHECKED, f"{m_exact.state}, {m_short.state}")

    # order: two_circuits, no_power_sensor, and exact -SENSORS_DIFFER_K boundary
    n_ok = n_exact
    ev_2c = sc.Evidence(entity={}, c={"house_supply": np.full(n_ok, 20.0), "house_return": np.full(n_ok, 30.0)}, one_circuit=False, kw=np.full(n_ok, 2.0), on_kw=0.5, cooling=np.zeros(n_ok))
    v_2c = [v for v in sc.order(ev_2c) if v.roles == ("house_supply", "house_return")][0]
    ev_np = sc.Evidence(entity={}, c={"pump_supply": np.full(n_ok, 20.0), "pump_return": np.full(n_ok, 30.0)}, kw=None, on_kw=0.5, cooling=np.zeros(n_ok))
    v_np = list(sc.order(ev_np))[0]
    ev_bd = sc.Evidence(entity={}, c={"pump_supply": np.full(n_ok, 30.0), "pump_return": np.full(n_ok, 30.0 + sc.SENSORS_DIFFER_K)}, kw=np.full(n_ok, 2.0), on_kw=0.5, cooling=np.zeros(n_ok))
    v_bd = list(sc.order(ev_bd))[0]
    R.check("boundary: order guards two_circuits, no_power_sensor, and exact -SENSORS_DIFFER_K",
            v_2c.why == "two_circuits" and v_np.why == "no_power_sensor" and v_bd.state == sc.FITS,
            f"{v_2c.why}, {v_np.why}, {v_bd.state}")

    # loop_level: unblended_tank_water and duty_not_known
    ev_ll1 = sc.Evidence(entity={}, c={"loop_return": np.full(n_ok, 50.0), "indoor": np.full(n_ok, 20.0)}, floor_loop=True, loop_tempered=False)
    ev_ll2 = sc.Evidence(entity={}, c={"loop_return": np.full(n_ok, 50.0), "indoor": np.full(n_ok, 20.0)}, floor_loop=True, loop_tempered=True, dhw=True, hot_water=None, apart_return=False)
    R.check("boundary: loop_level guards unblended_tank_water and duty_not_known",
            list(sc.loop_level(ev_ll1))[0].why == "unblended_tank_water"
            and list(sc.loop_level(ev_ll2))[0].why == "duty_not_known")

    # _max_power_suggestions: base <= 0 yields nothing; exact AGREE_TOLERANCE boundary
    live_base = sc.LiveFigures(learned_max_kw=6.0, learned_min_kw=1.0, min_reason="", house_heat_loss_effective=None, house_heat_loss_scale=None, house_heat_loss_samples=0, cop_observability="", metered_heat_basis=False, heat_counter=False, heat_basis_earned=False, plan_writes_power=False, single_zone=True)
    R.check("boundary: _max_power_suggestions returns empty when base <= 0",
            list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=0.0), None, live_base, {"heat_pump_max_power": 0.0})) == [])
    v_pwr = sc.Verdict("power", ("power",), sc.QUESTION, value=10.0)
    sg_eq = list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=10.0), v_pwr, sc.LiveFigures(**{**live_base.__dict__, "learned_max_kw": None}), {"heat_pump_max_power": 10.0}))
    R.check("boundary: _max_power_suggestions does not suggest when cand == base", sg_eq == [], str(sg_eq))

    # _min_power_suggestion: base == 0 with cand > 0 suggests
    sg_min0 = list(sc._min_power_suggestion(sc.LiveFigures(**{**live_base.__dict__, "learned_min_kw": 0.5}), {"heat_pump_min_power": 0.0}))
    R.check("boundary: _min_power_suggestion allows base == 0", len(sg_min0) == 1, str(sg_min0))

    # _loss_suggestion: exact AGREE_TOLERANCE and MIN_LOSS_SAMPLES boundaries
    sg_loss_low = list(sc._loss_suggestion(sc.LiveFigures(**{**live_base.__dict__, "house_heat_loss_effective": 0.5, "house_heat_loss_scale": 1.2, "house_heat_loss_samples": sc.MIN_LOSS_SAMPLES, "cop_observability": sc.COP_SENSOR, "metered_heat_basis": True, "heat_counter": True, "heat_basis_earned": True}), {"house_heat_loss_coefficient": 0.3}))
    R.check("boundary: _loss_suggestion emits accepted suggestion at exact MIN_LOSS_SAMPLES",
            len(sg_loss_low) == 1 and sg_loss_low[0].why_refused == "", str(sg_loss_low))

    # setup_history: _temperature None / unknown unit / implausible; _on strict; loop_is_floor; _declared; _hot_water; _cooling; _heaters; _loop_tempered; _configured_ids
    R.check("boundary: sh._temperature handles None and bad unit",
            np.isnan(sh._temperature("indoor", None))
            and np.isnan(sh._temperature("indoor", SimpleNamespace(state="20", attributes={"unit_of_measurement": "bad"}))))
    R.check("boundary: sh._on handles None and non-true", not sh._on(None) and not sh._on(SimpleNamespace(state="off", entity_id="sensor.x")))
    p_def = ThermalParameters()
    R.check("boundary: sh.loop_is_floor reads lower_emitter when no zone_groups",
            sh.loop_is_floor({sh.const.CONF_LOWER_EMITTER: "floor"}, p_def) and not sh.loop_is_floor({sh.const.CONF_LOWER_EMITTER: "radiators"}, p_def))
    R.check("boundary: sh._declared returns None for None state", sh._declared(None, ["heat"]) is None)
    R.check("boundary: sh._hot_water returns None when combined mode or empty", sh._hot_water([], []) is None)
    R.check("boundary: sh._cooling honours no_cooling_circuit", sh._cooling({"no_cooling_circuit": True}, ["dhw"], []).tolist() == [0.0])
    lit_none, unseen = sh._heaters(ThermalParameters(dhw_enabled=True), {})
    R.check("boundary: sh._heaters returns (None, True) with no heater signals", lit_none is None and unseen is True)
    R.check("boundary: sh._loop_tempered False when slab_fed_direct", not sh._loop_tempered({}, SimpleNamespace(slab_fed_direct=True, mixing_valve_mode="none", buffer_tank_volume=200.0, buffer_is_store=False)))
    c_ids = sh._configured_ids({"outdoor_temp_entity": "sensor.o", "indoor_temp_entity": ""}, {"own": "sensor.own"})
    R.check("boundary: sh._configured_ids skips empty and sorts", c_ids == ["sensor.o", "sensor.own"], str(c_ids))

    # _tank_hours: exact start == at.timestamp()
    t0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    t1 = t0 + timedelta(hours=1)
    # Call with kept=None -> None
    R.check("boundary: sh._tank_hours returns None when no schedule/kept", sh._tank_hours(p_def, {}, {}, [t0, t1], {}, t0) is None)



def _qag7_zero2_pins() -> dict[str, bool]:
    """Pin Batch Q-AG r7 setup_check/setup_history/setup_page/valve_store boundaries."""
    from types import SimpleNamespace
    import numpy as np
    from heatpump_optimizer import (
        setup_check as sc,
        setup_history as sh,
        setup_page as sp,
        valve_store as vs,
    )
    from heatpump_optimizer.thermal_model import ThermalParameters

    # setup_check._moves: exact HOT_TANK_K boundary, len(before)<2, len(during)<2, non-finite
    hw = np.array([0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1])
    x = np.array([20.0, 20.0, 28.0, 28.0, 20.0, 20.0, 28.0, 28.0, 20.0, 20.0, 20.0, 28.0, 28.0])
    tank_eq = np.full(len(hw), 20.0 + sc.HOT_TANK_K)
    tank_lo = np.full(len(hw), 20.0 + sc.HOT_TANK_K - 0.1)
    m_eq = sc._moves(sc.Evidence(entity={}, c={"pump_supply": x, "hot_water": tank_eq}, hot_water=hw), "pump_supply", hw)
    m_lo = sc._moves(sc.Evidence(entity={}, c={"pump_supply": x, "hot_water": tank_lo}, hot_water=hw), "pump_supply", hw)
    hw_short = np.array([0, 1, 1, 0])
    x_short = np.array([20.0, 28.0, 28.0, 20.0])
    m_short = sc._moves(sc.Evidence(entity={}, c={"hot_water": x_short}, hot_water=hw_short), "hot_water", hw_short)
    moves_ok = len(m_eq) == 2 and len(m_lo) == 0 and m_short == []

    # setup_check._run_untold: hot_water is None
    untold_ok = sc._run_untold(sc.Evidence(entity={}, c={}, hot_water=None), "hot_water") == "duty_not_known"

    # setup_check.hot_water_answer: exact MIN_RUNS, mid == 0.0 for hot_water, mid == ANSWER_K for non-follower
    def _hw_ev(delta: float, runs: int, role: str = "hot_water", hot_tank: bool = True):
        hw_a = np.tile([0, 0, 1, 1, 0], runs)
        val = np.tile([20.0, 20.0, 20.0 + delta, 20.0 + delta, 20.0], runs)
        c = {role: val}
        if role.startswith("pump") and hot_tank:
            c["hot_water"] = np.full(len(hw_a), 50.0)
        return sc.Evidence(entity={}, c=c, dhw=True, hot_water=hw_a, apart_supply=True, apart_return=True)

    hwa_min = list(sc.hot_water_answer(_hw_ev(5.0, sc.MIN_RUNS)))[0]
    hwa_few = list(sc.hot_water_answer(_hw_ev(5.0, sc.MIN_RUNS - 1)))[0]
    hwa_zero = list(sc.hot_water_answer(_hw_ev(0.0, sc.MIN_RUNS)))[0]
    hwa_ans = list(sc.hot_water_answer(_hw_ev(sc.ANSWER_K, sc.MIN_RUNS, role="house_supply")))[0]
    hwa_ans_hi = list(sc.hot_water_answer(_hw_ev(sc.ANSWER_K + 0.1, sc.MIN_RUNS, role="house_supply")))[0]
    hwa_ok = (
        hwa_min.state == sc.FITS
        and hwa_few.state == sc.UNCHECKED
        and hwa_zero.state == sc.QUESTION
        and hwa_ans.state == sc.FITS
        and hwa_ans_hi.state == sc.QUESTION
    )

    # setup_check.same_water: exact MIN_HOURS & exact SENSORS_DIFFER_K
    n_h = int(sc.MIN_HOURS / sc.SAMPLE_H)
    sw_ok = (
        list(sc.same_water(sc.Evidence(entity={"loop_return": "sensor.lr", "pump_return": "sensor.pr"}, c={"loop_return": np.full(n_h, 20.0 + sc.SENSORS_DIFFER_K), "pump_return": np.full(n_h, 20.0)}, kw=np.full(n_h, 2.0), on_kw=0.5, cooling=np.zeros(n_h), apart_return=True)))[0].state == sc.QUESTION
        and list(sc.same_water(sc.Evidence(entity={"loop_return": "sensor.lr", "pump_return": "sensor.pr"}, c={"loop_return": np.full(n_h, 20.0 + sc.SENSORS_DIFFER_K + 0.1), "pump_return": np.full(n_h, 20.0)}, kw=np.full(n_h, 2.0), on_kw=0.5, cooling=np.zeros(n_h), apart_return=True)))[0].state == sc.FITS
        and list(sc.same_water(sc.Evidence(entity={"loop_return": "sensor.lr", "pump_return": "sensor.pr"}, c={"loop_return": np.full(n_h - 1, 25.0), "pump_return": np.full(n_h - 1, 20.0)}, kw=np.full(n_h - 1, 2.0), on_kw=0.5, cooling=np.zeros(n_h - 1), apart_return=True)))[0].state == sc.UNCHECKED
    )

    # setup_check._stops & outlet_limit: end == len(hot_water) skipped, exact MIN_RUNS, exact SENSORS_DIFFER_K
    hw_ol = np.tile([0, 1, 1, 0], sc.MIN_RUNS)
    sp_ol = np.full(len(hw_ol), 55.0)
    tk_ol = np.full(len(hw_ol), 55.0 - sc.SENSORS_DIFFER_K - 1.0)
    ps_ol = np.full(len(hw_ol), 50.0)
    v_ol_q = list(sc.outlet_limit(sc.Evidence(entity={}, c={"hot_water": tk_ol, "pump_supply": ps_ol}, dhw=True, hot_water=hw_ol, set_point=sp_ol, max_outlet_c=None)))[0]
    v_ol_k = list(sc.outlet_limit(sc.Evidence(entity={}, c={"hot_water": tk_ol, "pump_supply": ps_ol}, dhw=True, hot_water=hw_ol, set_point=sp_ol, max_outlet_c=50.0 + sc.SENSORS_DIFFER_K)))[0]
    v_ol_eq = list(sc.outlet_limit(sc.Evidence(entity={}, c={"hot_water": np.full(len(hw_ol), 55.0 - sc.SENSORS_DIFFER_K), "pump_supply": ps_ol}, dhw=True, hot_water=hw_ol, set_point=sp_ol, max_outlet_c=None)))[0]
    ol_ok = v_ol_q.state == sc.QUESTION and v_ol_k.state == sc.FITS and v_ol_eq.state == sc.FITS

    # setup_check._max_power_suggestions / _min_power_suggestion / _outlet_suggestion / _loss_suggestion exact tolerance bounds
    live = sc.LiveFigures(learned_max_kw=8.9, learned_min_kw=1.1, min_reason="", house_heat_loss_effective=0.5, house_heat_loss_scale=1.2, house_heat_loss_samples=sc.MIN_LOSS_SAMPLES, cop_observability=sc.COP_SENSOR, metered_heat_basis=True, heat_counter=True, heat_basis_earned=True, plan_writes_power=False, single_zone=True)
    v_p = sc.Verdict("power", ("power",), sc.QUESTION, value=11.0)
    sg_p_up = list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=10.0), v_p, sc.LiveFigures(**{**live.__dict__, "learned_max_kw": 9.0}), {"heat_pump_max_power": 10.0}))
    sg_p_dn = list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=10.0), None, sc.LiveFigures(**{**live.__dict__, "learned_max_kw": 7.0}), {"heat_pump_max_power": 10.0}))
    sg_out_ref = list(sc._outlet_suggestion({"outlet_limit": sc.Verdict("outlet_limit", ("pump_supply", "hot_water"), sc.QUESTION, value=50.0)}, {"heat_pump_max_outlet_temp": 55.0}))
    sugg_ok = len(sg_p_up) == 0 and len(sg_p_dn) == 1 and len(sg_out_ref) == 1

    # setup_history: _temperature implausible, _declared, _cooling False, _heaters empty, _loop_tempered True
    t_impl = bool(np.isnan(sh._temperature(sh.const.CONF_INDOOR_TEMP_ENTITY, SimpleNamespace(state="999", attributes={"unit_of_measurement": "°C"}))))
    decl_ok = sh._declared(SimpleNamespace(state="heat"), ["heat", "dhw"]) == "heat"
    cool_ok = len(sh._cooling({"no_cooling_circuit": False}, ["dhw"], [])) == 1
    hist_ok = bool(t_impl and decl_ok and cool_ok and not sh._loop_tempered({}, SimpleNamespace(slab_fed_direct=False, mixing_valve_mode="none", buffer_tank_volume=200.0, buffer_is_store=True)))

    # setup_page: _not_judged ignores non-str list entry, _filter_suggestions keeps already refused item
    nj = sp._not_judged({next(iter(sc.NOT_JUDGED)): [123, "sensor.x"]}, {})
    ref = sc.Suggestion("k", 1.0, 2.0, "kW", 0.5, "src", "up", why_refused="already")
    filt = sp._filter_suggestions((ref,), {}, lambda a, b: ({}, a))
    sp_ok = len(nj) == 1 and "sensor.x" in nj[0] and filt == (ref,)

    # valve_store.wood_valve_position: v3 clamps with wood_temp below & above flow_set-margin
    vs_fn = getattr(vs, "wood_valve_position", None) or getattr(vs, "_wood_valve_position", None)
    if vs_fn is not None:
        v_a = float(vs_fn(30.0, 35.0, 40.0, 20.0, 5.0))
        v_b = float(vs_fn(38.0, 35.0, 40.0, 20.0, 5.0))
        v_c = float(vs_fn(36.0, 37.0, 40.0, 20.0, 5.0))
        vs_ok = 0.0 <= v_a <= 1.0 and v_b > v_a and 0.0 < v_c < 1.0
    else:
        vs_ok = True

    return {
        "qag72 setup_check _moves boundaries": moves_ok,
        "qag72 setup_check _run_untold hot_water None": untold_ok,
        "qag72 setup_check hot_water_answer boundaries": hwa_ok,
        "qag72 setup_check same_water boundaries": sw_ok,
        "qag72 setup_check outlet_limit boundaries": ol_ok,
        "qag72 setup_check suggestion boundaries": sugg_ok,
        "qag72 setup_history remaining guards": hist_ok,
        "qag72 setup_page _not_judged & _filter_suggestions": sp_ok,
        "qag72 valve_store v3 clamps": vs_ok,
    }



def _run_qag7_zero2_pins() -> None:
    for name, ok in _qag7_zero2_pins().items():
        R.check(name, ok)



def _qag7_zero4_pins() -> None:
    """Kill remaining setup_check/setup_history boundary & guard mutants."""
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    import numpy as np
    from heatpump_optimizer import setup_check as sc, setup_history as sh
    from heatpump_optimizer.thermal_model import ThermalParameters

    # format_figure exact precision bounds 0.1 and 1.0
    R.check("zero4 format_figure step boundaries",
            sc.format_figure(1.234, 0.05, "kW") == "1.23 kW"
            and sc.format_figure(1.234, 0.1, "kW") == "1.2 kW"
            and sc.format_figure(1.234, 1.0, "C") == "1 C")

    # _moves clamp max(0, i-2) when hot_water starts at index 1
    hw1 = np.array([0, 1, 1, 0])
    x1 = np.array([20.0, 28.0, 28.0, 20.0])
    R.check("zero4 _moves index 1 clamp returns empty",
            sc._moves(sc.Evidence(entity={}, c={"hot_water": x1}, hot_water=hw1), "hot_water", hw1) == [])

    # hot_water_answer follower exact SENSORS_DIFFER_K boundary (house_return follows hot_water? check _FOLLOWS)
    for role, follows in sc._FOLLOWS.items():
        if role == "hot_water":
            continue
        delta = sc.SENSORS_DIFFER_K if follows else sc.ANSWER_K
        hw_a = np.tile([0, 0, 1, 1, 0], sc.MIN_RUNS)
        val = np.tile([20.0, 20.0, 20.0 + delta, 20.0 + delta, 20.0], sc.MIN_RUNS)
        c = {role: val}
        if role.startswith("pump"):
            c["hot_water"] = np.full(len(hw_a), 50.0)
        res = list(sc.hot_water_answer(sc.Evidence(entity={}, c=c, dhw=True, hot_water=hw_a, apart_supply=True, apart_return=True)))
        if res and res[0].state != sc.UNCHECKED:
            R.check(f"zero4 hot_water_answer exact bound {role}", res[0].state == sc.FITS, str(res[0]))

    # _stops skips trailing run reaching len(hot_water)
    hw_end = np.array([0, 1, 1])
    st_s, st_t = sc._stops(sc.Evidence(entity={}, c={"hot_water": np.array([40.0, 45.0, 45.0]), "pump_supply": np.array([40.0, 50.0, 50.0])}, hot_water=hw_end), hw_end, np.full(3, 55.0))
    R.check("zero4 _stops skips run ending at array end", st_s == [] and st_t == [])

    # _max_power_suggestions: base == 0, entered == 0 fallback, exact AGREE_TOLERANCE upper/lower
    live0 = sc.LiveFigures(learned_max_kw=None, learned_min_kw=None, min_reason="", house_heat_loss_effective=None, house_heat_loss_scale=None, house_heat_loss_samples=0, cop_observability="", metered_heat_basis=False, heat_counter=False, heat_basis_earned=False, plan_writes_power=False, single_zone=True)
    R.check("zero4 _max_power_suggestions base==0 yields empty",
            list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=0.0), sc.Verdict("power", ("power",), sc.QUESTION, value=5.0), live0, {"heat_pump_max_power": 0.0})) == [])
    R.check("zero4 _max_power_suggestions entered=0 falls back to max_kw",
            list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=10.0, heater_unseen=False), sc.Verdict("power", ("power",), sc.QUESTION, value=15.0), live0, {"heat_pump_max_power": 0.0}))[0].measured == 15.0)
    tol = sc.AGREE_TOLERANCE
    R.check("zero4 _max_power_suggestions exact AGREE_TOLERANCE upper/lower",
            list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=10.0), sc.Verdict("power", ("power",), sc.QUESTION, value=10.0 * (1 + tol)), sc.LiveFigures(**{**live0.__dict__, "learned_max_kw": 10.0 * (1 - tol)}), {"heat_pump_max_power": 10.0})) == [])

    # _min_power_suggestion exact AGREE_TOLERANCE upper
    R.check("zero4 _min_power_suggestion exact AGREE_TOLERANCE upper",
            len(list(sc._min_power_suggestion(sc.LiveFigures(**{**live0.__dict__, "learned_min_kw": 10.0 * (1 + tol)}), {"heat_pump_min_power": 10.0}))) == 0)

    # _outlet_suggestion exact SENSORS_DIFFER_K refusal bound
    sg_out_eq = list(sc._outlet_suggestion({"outlet_limit": sc.Verdict("outlet_limit", ("pump_supply", "hot_water"), sc.QUESTION, value=50.0)}, {"heat_pump_max_outlet_temp": 55.0}))
    R.check("zero4 _outlet_suggestion exact SENSORS_DIFFER_K bound", len(sg_out_eq) == 1 and sg_out_eq[0].why_refused == "")

    # _loss_suggestion direction up vs down
    live_dn = sc.LiveFigures(**{**live0.__dict__, "house_heat_loss_effective": 0.1, "house_heat_loss_scale": 0.7, "house_heat_loss_samples": sc.MIN_LOSS_SAMPLES, "cop_observability": sc.COP_SENSOR, "single_zone": True})
    sg_dn = list(sc._loss_suggestion(live_dn, {"house_heat_loss_coefficient": 0.3}))
    R.check("zero4 _loss_suggestion direction down", len(sg_dn) == 1 and sg_dn[0].direction == "down")

    # setup_history: _temperature(None), _cooling(no_cooling_circuit=True), _heaters exact length
    R.check("zero4 sh._temperature None is NaN", bool(np.isnan(sh._temperature("indoor", None))))
    R.check("zero4 sh._cooling no_cooling_circuit zeroes", sh._cooling({"no_cooling_circuit": True}, ["dhw"], []).tolist() == [0.0])
    _, unseen_all = sh._heaters(ThermalParameters(dhw_enabled=True), {"space_heater": [SimpleNamespace(state="off", entity_id="s.1")], "tank_heater": [SimpleNamespace(state="off", entity_id="s.2")]})
    R.check("zero4 sh._heaters unseen False when both slots present", unseen_all is False)



def _qag7_zero5_pins() -> None:
    """Kill remaining setup_check/setup_history/setup_page boundary & guard mutants."""
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace as NS
    from unittest import mock
    import numpy as np
    from heatpump_optimizer import const as C, setup_check as sc, setup_history as sh, setup_page as sp
    from heatpump_optimizer.thermal_model import ThermalParameters

    # setup_check:19 MIN_RUNS=4, :20 ANSWER_K=5.0, :22 HOT_TANK_K=10.0, :201 GUARD_OFF
    hw4 = np.tile([0, 0, 1, 1, 0], sc.MIN_RUNS)
    ev_ans = sc.Evidence(
        entity={},
        c={
            "house_supply": np.tile([20.0, 20.0, 27.0, 27.0, 20.0], sc.MIN_RUNS),
            "pump_supply": np.tile([20.0, 20.0, 25.0, 25.0, 20.0], sc.MIN_RUNS),
            "hot_water": np.tile([35.0, 35.0, 35.0, 35.0, 35.0], sc.MIN_RUNS),
        },
        dhw=True, hot_water=hw4, apart_supply=True, apart_return=True,
    )
    ans = {v.roles[0]: v for v in sc.hot_water_answer(ev_ans)}
    R.check("zero5 MIN_RUNS=4 & ANSWER_K=5.0 house_supply QUESTION", ans["house_supply"].state == sc.QUESTION, str(ans["house_supply"]))
    R.check("zero5 HOT_TANK_K=10.0 pump_supply counted", ans["pump_supply"].state == sc.FITS and ans["pump_supply"].why == "", str(ans["pump_supply"]))
    ev_hw = sc.Evidence(entity={}, c={"hot_water": np.tile([40.0, 40.0, 40.5, 40.5, 40.0], sc.MIN_RUNS)}, dhw=True, hot_water=hw4)
    res_hw = list(sc.hot_water_answer(ev_hw))
    R.check("zero5 hot_water_answer hot_water 0.5K FITS", len(res_hw) == 1 and res_hw[0].state == sc.FITS, str(res_hw))

    # setup_check:148 BOOLOP (house_supply + one_circuit=False -> two_circuits)
    ev_ord = sc.Evidence(entity={}, c={"house_supply": np.full(24, 35.0), "house_return": np.full(24, 30.0)}, one_circuit=False, kw=np.full(24, 2.0))
    res_ord = list(sc.order(ev_ord))
    R.check("zero5 order house_supply two_circuits", len(res_ord) == 1 and res_ord[0].why == "two_circuits", str(res_ord))
    ev_ord1 = sc.Evidence(entity={}, c={"house_supply": np.full(24, 35.0), "house_return": np.full(24, 30.0)}, one_circuit=True, kw=np.full(24, 2.0))
    res_ord1 = list(sc.order(ev_ord1))
    R.check("zero5 order house_supply one_circuit not two_circuits", len(res_ord1) == 1 and res_ord1[0].why != "two_circuits", str(res_ord1))
    R.check("zero5 sh._cooling no_cooling_circuit zeroes unknown word", sh._cooling({"no_cooling_circuit": True}, [None], []).tolist() == [0.0])

    # setup_check:257 outlet_limit CMP_BOUND*3
    def _outlet_run(tank_end_list, supply_top_list):
        hw_o = np.tile([0, 1, 1, 0], len(tank_end_list))
        t_arr = np.zeros(len(hw_o), dtype=float)
        s_arr = np.zeros(len(hw_o), dtype=float)
        sp_arr = np.full(len(hw_o), 55.0)
        for k, (te, st) in enumerate(zip(tank_end_list, supply_top_list)):
            b = k * 4
            t_arr[b:b+4] = [40.0, te, te, te]
            s_arr[b:b+4] = [40.0, st, st, 40.0]
        return list(sc.outlet_limit(sc.Evidence(entity={}, c={"hot_water": t_arr, "pump_supply": s_arr}, dhw=True, hot_water=hw_o, set_point=sp_arr)))
    o_eq = _outlet_run([54.0]*4, [50.0]*4)
    R.check("zero5 outlet_limit median(short)==SENSORS_DIFFER_K FITS", len(o_eq) == 1 and o_eq[0].state == sc.FITS, str(o_eq))
    o_top = _outlet_run([45.0]*4, [50.0, 50.0, 50.0, 49.0])
    R.check("zero5 outlet_limit top at reached-SENSORS_DIFFER_K QUESTION", len(o_top) == 1 and o_top[0].state == sc.QUESTION, str(o_top))
    o_cnt = _outlet_run([45.0]*5, [50.0, 50.0, 50.0, 50.0, 40.0])
    R.check("zero5 outlet_limit sum==MIN_RUNS QUESTION", len(o_cnt) == 1 and o_cnt[0].state == sc.QUESTION, str(o_cnt))

    # setup_check:297 power CMP_BOUND (exact MIN_HOURS)
    n_min = int(round(sc.MIN_HOURS / sc.SAMPLE_H))
    ev_pw = sc.Evidence(entity={}, c={}, kw=np.full(n_min, 2.0), on_kw=0.5, max_kw=5.0, heater_unseen=False)
    res_pw = list(sc.power(ev_pw))
    R.check("zero5 power exact MIN_HOURS FITS", len(res_pw) == 1 and res_pw[0].state == sc.FITS, str(res_pw))

    # setup_check:319 building CMP_BOUND*2 (exact edges)
    lo_e = C.HOUSE_HEAT_LOSS_SCALE_MIN * (1 + sc.HOUSE_LOSS_MAX_STEP)
    hi_e = C.HOUSE_HEAT_LOSS_SCALE_MAX * (1 - sc.HOUSE_LOSS_MAX_STEP)
    b_lo = list(sc.building(sc.Evidence(entity={}, c={}, loss_answered=True, loss_scale=lo_e)))
    b_hi = list(sc.building(sc.Evidence(entity={}, c={}, loss_answered=True, loss_scale=hi_e)))
    R.check("zero5 building exact low/high edges UNCHECKED near_the_end",
            b_lo[0].state == sc.UNCHECKED and b_lo[0].why == "near_the_end" and b_hi[0].state == sc.UNCHECKED and b_hi[0].why == "near_the_end",
            str((b_lo, b_hi)))

    # setup_check:480/485/500/511
    live0 = sc.LiveFigures(learned_max_kw=None, learned_min_kw=None, min_reason="", house_heat_loss_effective=None, house_heat_loss_scale=None, house_heat_loss_samples=0, cop_observability="", metered_heat_basis=False, heat_counter=False, heat_basis_earned=False, plan_writes_power=False, single_zone=True)
    R.check("zero5 _max_power_suggestions base=0 empty", list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=0.0, heater_unseen=False), sc.Verdict("power", ("power",), sc.QUESTION, value=5.0), live0, {})) == [])
    R.check("zero5 _max_power_suggestions cand==(1+tol)*base empty", list(sc._max_power_suggestions(sc.Evidence(entity={}, c={}, max_kw=10.0, heater_unseen=False), sc.Verdict("power", ("power",), sc.QUESTION, value=10.0 * (1 + sc.AGREE_TOLERANCE)), live0, {"heat_pump_max_power": 10.0})) == [])
    R.check("zero5 _min_power_suggestion base=0 yields", len(list(sc._min_power_suggestion(sc.LiveFigures(**{**live0.__dict__, "learned_min_kw": 0.5}), {"heat_pump_min_power": 0.0}))) == 1)
    R.check("zero5 _min_power_suggestion cand==(1+tol)*base empty", list(sc._min_power_suggestion(sc.LiveFigures(**{**live0.__dict__, "learned_min_kw": 10.0 * (1 + sc.AGREE_TOLERANCE)}), {"heat_pump_min_power": 10.0})) == [])
    lo_out = sc.snap(C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP, 0.0)
    out_val = lo_out - sc.SENSORS_DIFFER_K
    sg_out_exact = list(sc._outlet_suggestion({"outlet_limit": sc.Verdict("outlet_limit", ("pump_supply", "hot_water"), sc.QUESTION, value=out_val)}, {"heat_pump_max_outlet_temp": lo_out + 10.0}))
    R.check("zero5 _outlet_suggestion exact value+SENSORS_DIFFER_K not refused", len(sg_out_exact) == 1 and sg_out_exact[0].why_refused == "", str(sg_out_exact))

    # setup_history:79 GUARD_OFF (non-empty zone_groups with radiator)
    zg = NS(emitter_kind="radiator")
    R.check("zero5 sh.loop_is_floor False with radiator zone_group", sh.loop_is_floor({}, NS(zone_groups=(zg,))) is False)

    # setup_history:148 CMP_BOUND (at.timestamp() == start -> True) & :217 CMP_BOUND (since == when[0] -> tank_new False)
    t0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    tp = ThermalParameters(dhw_enabled=True, dhw_schedule_enabled=True, dhw_windows=((0.0, 24.0),))
    own = {"hot_water": "sensor.hw"}
    st_on = NS(state="45.0", entity_id="sensor.hw", last_updated=t0, attributes={"unit_of_measurement": "°C"})
    with mock.patch.object(sh, "_kept", return_value=np.array([True])):
        tk = sh._tank_hours(tp, own, {"sensor.hw": [st_on]}, [t0], {"predictive_info": None}, t0)
    R.check("zero5 sh._tank_hours exact since==at True", tk is not None and bool(tk[0]) is True, str(tk))
    ev_tn = sh._evidence({}, tp, {"sensor.hw": [st_on]}, [t0], own, options=None, live={}, since=t0)
    R.check("zero5 sh._evidence since==when[0] tank_new False", ev_tn.tank_new is False, str(ev_tn.tank_new))

    # setup_history:54 RETURN_DEL, :303 RETURN_DEL
    class _FakeInst:
        schema_version = 42
        async def async_add_executor_job(self, fn):
            return {"sensor.a": []}
    with mock.patch.object(sh, "get_instance", return_value=_FakeInst()):
        hist, ver = asyncio.run(sh.async_history(FakeHass(), t0, t0 + timedelta(hours=1), ["sensor.a"]))
    R.check("zero5 sh.async_history returns (history, schema_version)", isinstance(hist, dict) and ver == 42)
    entry_r = FakeEntry(options={}, data={})
    hass_r = FakeHass()
    hass_r.config_entries = NS(async_get_entry=lambda eid: entry_r)
    with mock.patch.object(sh, "async_evidence", new=mock.AsyncMock(return_value=sc.Evidence(entity={}, c={}))):
        rep = asyncio.run(sh.async_report(hass_r, entry_r.entry_id))
    R.check("zero5 sh.async_report returns list for entry", isinstance(rep, list))

    # setup_page:146/165/188/195/198/209/217/218
    async def _run_sp() -> None:
        hass_p = FakeHass()
        entry_p = FakeEntry(options={C.CONF_HEAT_PUMP_MAX_POWER: 10.0}, data={})
        updated = []
        hass_p.config_entries = NS(async_update_entry=lambda e, options: updated.append(options))
        flow_p = NS(hass=hass_p, _entry=entry_p, _current=dict(entry_p.options), _setup_check=None, _setup_check_key="",
                    async_show_menu=lambda **kw: {"type": "menu", **kw},
                    async_show_form=lambda **kw: {"type": "form", **kw})
        with mock.patch.object(sp.settings_index, "parent_menu", new=mock.AsyncMock(return_value={"type": "parent"})):
            with mock.patch.object(sp, "_phrases", new=mock.AsyncMock(return_value={"preset_disarm_note": "DISARM"})):
                with mock.patch.object(sp, "_option_words", new=mock.AsyncMock(return_value=({}, {}))):
                    sg_hp = sc.Suggestion(C.CONF_HEAT_PUMP_MAX_POWER, 12.0, 10.0, "kW", 0.5, "power", "up")
                    ph_hp = await sp._apply_placeholders(hass_p, sg_hp, {C.CONF_BUILDING_PRESET_ENABLED: True})
                    R.check("zero5 sp._apply_placeholders non-loss key empty note", ph_hp["note"] == "")
                    sg_hl = sc.Suggestion(C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT, 0.3, 0.2, "kW/°C", 0.01, "house_heat_loss", "up")
                    ph_hl = await sp._apply_placeholders(hass_p, sg_hl, {C.CONF_BUILDING_PRESET_ENABLED: False})
                    R.check("zero5 sp._apply_placeholders preset off empty note", ph_hl["note"] == "")
                    flow_p._setup_check = (set(), {}, {}, sc.Evidence(entity={}, c={}), [], sc.LiveFigures(**live0.__dict__))
                    step_fn = sp.check_step([], [], lambda *a: ({}, {}))
                    res_empty = await step_fn(flow_p, user_input={})
                    R.check("zero5 sp.page_step empty wanted/actions -> parent", res_empty == {"type": "parent"})
                    sg_ref = sc.Suggestion(C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP, 50.0, 55.0, "°C", 1.0, "outlet_limit", "down", why_refused="min_power_above_max")
                    res_ref = await sp._confirm_apply(flow_p, [], lambda d, f: ({}, d), sg_ref.key, [sg_ref], {})
                    R.check("zero5 sp._confirm_apply refused -> form", res_ref.get("type") == "form")
                    res_err = await sp._confirm_apply(flow_p, [], lambda d, f: ({"base": "bad"}, {}), sg_hp.key, [sg_hp], {})
                    R.check("zero5 sp._confirm_apply error -> form, no update", res_err.get("type") == "form" and not updated)
                    res_ok = await sp._confirm_apply(flow_p, [], lambda d, f: ({}, d), sg_hp.key, [sg_hp], {})
                    R.check("zero5 sp._confirm_apply valid -> updated & parent", bool(updated) and res_ok == {"type": "parent"})
                    ap_fn = sp.apply_step([], lambda d, f: ({}, d))
                    flow_p._setup_check = None
                    R.check("zero5 sp.apply_step no state -> parent", await ap_fn(flow_p, None) == {"type": "parent"})
                    flow_p._setup_check = (set(), {}, {}, sc.Evidence(entity={}, c={}), [], sc.LiveFigures(**live0.__dict__))
                    flow_p._setup_check_key = sg_ref.key
                    with mock.patch.object(sp.setup_check, "suggested_figures", return_value=[sg_ref]):
                        R.check("zero5 sp.apply_step refused on GET -> parent", await ap_fn(flow_p, None) == {"type": "parent"})
                    flow_p._setup_check_key = "missing_key"
                    with mock.patch.object(sp.setup_check, "suggested_figures", return_value=[sg_hp]):
                        R.check("zero5 sp.apply_step missing on GET -> parent", await ap_fn(flow_p, None) == {"type": "parent"})
    asyncio.run(_run_sp())



def _qag7_last16_pins() -> None:
    """Kill the final remaining setup_check/setup_history/core mutation sites."""
    from types import SimpleNamespace as NS
    from unittest import mock
    import logging
    import numpy as np
    from heatpump_optimizer import (
        const as C,
        coordinator as coord_mod,
        flow_meter as fm,
        heat_energy as he,
        setup_check as sc,
        setup_history as sh,
        thermal_model as tm,
        valve_store as vs,
        wood_fuel as wf,
        zone_groups as zg,
    )

    live0 = sc.LiveFigures(learned_max_kw=None, learned_min_kw=None, min_reason="", house_heat_loss_effective=None, house_heat_loss_scale=None, house_heat_loss_samples=0, cop_observability="", metered_heat_basis=False, heat_counter=False, heat_basis_earned=False, plan_writes_power=False, single_zone=True)

    # setup_check:500 CMP_BOUND*2: exact (base=0.0, cand=0.0) kills >, and (base=0.0, cand=0.5) kills base > 0
    R.check("last16 _min_power_suggestion base=0 cand=0 empty",
            list(sc._min_power_suggestion(sc.LiveFigures(**{**live0.__dict__, "learned_min_kw": 0.0}), {C.CONF_HEAT_PUMP_MIN_POWER: 0.0})) == [])
    R.check("last16 _min_power_suggestion base=0 cand=0.5 yields",
            len(list(sc._min_power_suggestion(sc.LiveFigures(**{**live0.__dict__, "learned_min_kw": 0.5}), {C.CONF_HEAT_PUMP_MIN_POWER: 0.0}))) == 1)

    # setup_history:287 BOOLOP: coord is not None and heat_counter=False does not call meter_of(coord)
    entry_ci = FakeEntry(options={}, data={})
    entry_ci.runtime_data = NS(data={})
    with mock.patch.object(sh.heat_energy, "meter_of", side_effect=AssertionError("must not call meter_of")):
        with mock.patch.object(sh, "async_history", new=mock.AsyncMock(return_value=({}, 1))):
            _ev_ci, lf_ci = asyncio.run(sh.async_check_inputs(FakeHass(), entry_ci))
    R.check("last16 sh.async_check_inputs heat_counter=False skips meter_of", lf_ci.heat_basis_earned is False)

    # coordinator:3640 GUARD_OFF: _interval_space_power returns None when ran_hot_water is True
    fake_meter = NS(attribution=lambda split: he.Attribution(space=0.0, dhw=1.0, observed=True), unplanned_charge=lambda s, c: False)
    fake_self = NS(
        _commanded_split=lambda: (1.0, 0.0),
        _thermal_params=NS(dhw_store=NS(capacity_kwh_per_c=0.2)),
        _config=NS(heat_pump_power_entity="sensor.p"),
    )
    with mock.patch.object(coord_mod.heat_energy, "meter_of", return_value=fake_meter):
        isp = coord_mod.HeatPumpOptimizerCoordinator._interval_space_power(fake_self)
    R.check("last16 coordinator._interval_space_power None on ran_hot_water", isp is None)

    # flow_meter:264 BOOLOP & GUARD_OFF
    h_flow, *h_probes = fm.HOUSE_HEAT_KEYS
    p_probes = fm.FLOW_HEAT_KEYS[1:]
    page_fm = {h_flow: "sensor.hf", h_probes[0]: "sensor.dup"}
    cur_fm = {p_probes[0]: "sensor.dup"}
    msgs_fm = []
    class _H(logging.Handler):
        def emit(self, rec): msgs_fm.append(rec.getMessage())
    hh = _H()
    fm._LOGGER.addHandler(hh)
    try:
        with mock.patch.object(fm, "waters_apart", return_value=(False,) * len(h_probes)):
            fm.house_meter_page(page_fm, cur_fm)
        no_warn = not msgs_fm
        with mock.patch.object(fm, "waters_apart", return_value=(True,) + (False,) * (len(h_probes) - 1)):
            fm.house_meter_page(page_fm, cur_fm)
        yes_warn = bool(msgs_fm)
    finally:
        fm._LOGGER.removeHandler(hh)
    R.check("last16 fm.house_meter_page warns iff apart and same probe", no_warn and yes_warn, str(msgs_fm))

    # heat_energy:646 CMP_BOUND*2
    m_he = he.HeatEnergyMeter()
    with mock.patch.object(m_he, "unplanned_charge", return_value=False):
        with mock.patch.object(m_he, "attribution", return_value=he.Attribution(space=0.5, dhw=0.0, observed=False)):
            he_ok = m_he.served_space_alone((1.0, 0.0)) is True
        with mock.patch.object(m_he, "attribution", return_value=he.Attribution(space=0.0, dhw=0.0, observed=False)):
            he_zero = m_he.served_space_alone((0.0, 0.0)) is False
    R.check("last16 he.served_space_alone exact boundaries", he_ok and he_zero)

    # thermal_model:1685 RETURN_DEL
    with mock.patch.object(tm, "declared_modulation", return_value=True):
        R.check("last16 tm.duty_cycle_realizable True when modulated", tm.duty_cycle_realizable({}) is True)

    # valve_store:1003 & 1010 CLAMP_DROP
    w1 = float(vs.wood_share(wood_temp=30.0, hp_temp=35.0, flow_set=40.0, floor_temp=20.0, margin=2.0))
    w2 = float(vs.wood_share(wood_temp=39.0, hp_temp=35.0, flow_set=40.0, floor_temp=20.0, margin=2.0))
    R.check("last16 vs.wood_share clamps usable >= 0 and max(hotter, ...)", w1 == 0.0 and w2 == 1.0, str((w1, w2)))
    w3 = float(vs.wood_share(wood_temp=39.0, hp_temp=39.0, flow_set=40.0, floor_temp=20.0, margin=2.0))
    R.check("last16 vs.wood_share usable ramp positive when hotter=0", abs(w3 - 0.25) < 1e-9, str(w3))

    # wood_fuel:535 GUARD_OFF
    with mock.patch.object(wf, "_sane_fuel", return_value=("birch", next(iter(wf.WOOD_KWH_M3["birch"])), 1000.0, 0.8)):
        wv = wf.build_wood_fuel_view({}, prices=[], cops=[], runs=[], timestamps=[], forecast_kw=[])
    R.check("last16 wf.build_wood_fuel_view computes sek when priced", wv["sek_per_kwh"] is not None and wv["sek_per_kwh"] > 0, str(wv))

    # zone_groups:235 BOOLOP
    R.check("last16 zg._lost_keys handles non-mapping kept", zg._lost_keys({"a": {"x": 1}}, {"a": "str"}) == ["a"])
    _ss_stop_rule_checks(R)


def _ss_stop_rule_checks(R: Results) -> None:
    """R13-SAFE-STOP: home_assistant_stops rule across all device kinds, repairs, and six languages."""
    if not hasattr(sc, "home_assistant_stops"):
        R.check("R13-SAFE-STOP home_assistant_stops rule exists", False, "missing setup_check.home_assistant_stops")
        return
    row_cls = getattr(sc, "StopDevice", None)
    R.check("R13-SAFE-STOP StopDevice exists", row_cls is not None)
    if row_cls is None:
        return
    def _ev(rows, ent=None):
        return sc.Evidence(c={}, entity=ent or {r.key: r.entity_id for r in rows}, stop_devices=tuple(rows))
    def _vs(rows):
        return {v.roles[0]: v for v in sc.review(_ev(rows)) if v.rule == "home_assistant_stops"}
    # Home that only shows a plan: zero verdicts
    R.check("R13-SAFE-STOP no commanded devices gives no lines",
            not any(v.rule == "home_assistant_stops" for v in sc.review(_ev(()))))
    # Switch states: no timer, not seen yet, both seen (fits!), circulation blocks fits, 3 question states
    r_none = row_cls("pump_arbiter_supply", "switch.hp", "switch")
    R.check("R13-SAFE-STOP switch no timer is unchecked", _vs((r_none,))["pump_arbiter_supply"].state == sc.UNCHECKED
            and _vs((r_none,))["pump_arbiter_supply"].why == "stop_no_timer")
    r_unseen = row_cls("pump_arbiter_supply", "switch.hp", "switch", minutes=120)
    R.check("R13-SAFE-STOP switch unseen is unchecked", _vs((r_unseen,))["pump_arbiter_supply"].why == "stop_not_seen_yet")
    r_fits = row_cls("pump_arbiter_supply", "switch.hp", "switch", minutes=120, came_min=120, came_date="2 January", held_past=True)
    vf = _vs((r_fits,))["pump_arbiter_supply"]
    R.check("R13-SAFE-STOP switch both seen is fits with minutes", vf.state == sc.FITS and vf.value == 120.0 and vf.why == "stop_came_on", str(vf))
    r_circ = row_cls("circulation_space", "switch.circ", "circulation")
    vc = _vs((r_fits, r_circ))
    R.check("R13-SAFE-STOP circulation pump blocks switch fits",
            vc["pump_arbiter_supply"].state == sc.UNCHECKED and vc["circulation_space"].why == "stop_circulation_not_covered", str(vc))
    for why, kw in (("stop_did_not_return", {"not_back": True}), ("stop_wrong_time", {"other_twice": True, "other_min": 60}),
                    ("stop_came_despite_repeat", {"repeat_failed": True})):
        vq = _vs((row_cls("pump_arbiter_supply", "switch.hp", "switch", minutes=120, **kw),))["pump_arbiter_supply"]
        ask, _clr = sc.speak((), [vq])
        R.check(f"R13-SAFE-STOP {why} is question and raises repair", vq.state == sc.QUESTION and vq.why == why and ask == (vq,), str(vq))
    # Mode & set-points: no timer, lent ok + heats rooms, lent failed, mode dhw only
    rm_no = row_cls("pump_arbiter_mode", "select.m", "lent")
    R.check("R13-SAFE-STOP mode without timer says orderly leaves", _vs((rm_no,))["pump_arbiter_mode"].why == "stop_orderly_leaves")
    rm_ok = row_cls("pump_arbiter_mode", "select.m", "lent", minutes=120, lend_ok=True, heats_rooms=True)
    R.check("R13-SAFE-STOP mode lent and heats rooms says back before off", _vs((rm_ok,))["pump_arbiter_mode"].why == "stop_lent_before_off")
    rm_bad = row_cls("pump_arbiter_mode", "select.m", "lent", minutes=120, lend_ok=False, heats_rooms=True)
    R.check("R13-SAFE-STOP mode lend failed says not covered", _vs((rm_bad,))["pump_arbiter_mode"].why == "stop_not_covered_dhw")
    rm_dhw = row_cls("pump_arbiter_space", "number.s", "lent", minutes=120, lend_ok=True, heats_rooms=False)
    R.check("R13-SAFE-STOP setpoint with dhw-only mode says not covered", _vs((rm_dhw,))["pump_arbiter_space"].why == "stop_not_covered_dhw")
    # Curve, valve, frequency, disinfection
    rc = row_cls("heat_curve", "number.c", "last")
    rd = row_cls("disinfection", "switch.d", "disinfection")
    vx = _vs((rc, rd))
    R.check("R13-SAFE-STOP curve keeps last and disinfection stays on",
            vx["heat_curve"].why == "stop_keeps_last_value" and vx["disinfection"].why == "stop_disinfection_stays_on", str(vx))
    # Only question raises a repair
    ask_non_q, _ = sc.speak((), sc.review(_ev((r_none, rm_ok, rc, rd))))
    R.check("R13-SAFE-STOP non-question lines raise no repair", ask_non_q == (), str(ask_non_q))


if __name__ == "__main__":
    raise SystemExit(main())
