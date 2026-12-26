"""One row per D12 set-up in a plant written for this test: what the check says of right and of wrong entries.

Every row is a configuration and recorded states, read by the spike's own reader (`setup_history._evidence`); no fact is set by hand.
Synthetic: no recorded install. Run in a tree with SPIKE.patch applied:
PYTHONPATH=tests/hastub:custom_components:<this folder> python3 rows.py [off: every sensor off by up to 1.5 °C]"""
import collections, multiprocessing, sys
from types import SimpleNamespace as NS
import numpy as np
from heatpump_optimizer import const as C, setup_check as sc, setup_history as sh
from heatpump_optimizer.thermal_model import ThermalParameters
Q = sc.QUESTION
KEY = {role: key for key, role in sc.ROLES.items()} | sh._OTHERS
OWN = {"away": "binary_sensor.away", "optimizer": "switch.optimizer"}
WATER = ("pump_supply", "pump_return", "house_supply", "house_return", "loop_return")


def plant(seed, days=10, pipe="direct", emitter="floor", dhw=True, tank_sensor=True, onoff=False, wood=False, power=True, water=True, house=True,
          heater=False, signals=("space_heater", "tank_heater"), answer=None, mode=True, duty=True, cool=False, season="winter", warmer=0., off=0.,
          two=False, upper=None, lower=None, draw_k=0., away=False, own=True):
    """(configuration, states by entity id). `emitter` is what the loop feeds; `upper` and `lower` are what is answered."""
    r = np.random.default_rng(seed); f = 5; n = days * 24 * 60 // f; t = np.arange(n) * f / 60; dt = f / 60
    base = {"winter": 0, "mild": 7, "summer": 20}[season] + warmer
    out = base + 4 * np.sin((t - 9) * np.pi / 12) + np.interp(t, np.arange(0, days * 24 + 24, 24), r.normal(0, 2.5, days + 1))
    UA = r.uniform(.1, .25); cap = r.uniform(8, 20); Mx = r.uniform(2, 4); Mn = Mx * .3; flow = r.uniform(.9, 1.6)
    lflow = flow if pipe == "direct" else r.uniform(.7, 1.8); HA = r.uniform(.35, .7) if emitter == "floor" else r.uniform(.15, .3)
    Vb, Vd = r.choice([100, 200, 300]), r.choice([180, 250, 300]); cb, cd = Vb * .001163, Vd * .001163; m = 3. if emitter == "floor" else .6
    Ti, Tb, Td, mass, ps, pr, lr = 21., 32., 48., 26., 30., 30., 28.; charge = run = False
    X = {k: np.zeros(n) for k in sc.ROLES.values()}; E = np.zeros(n); D, K, Hs, Ht = (np.zeros(n, bool) for _ in range(4))
    draws = set((np.arange(days)[:, None] * 24 + np.array([7, 12, 19, 21])).ravel() * 60 // f)
    for i in range(n):
        o = out[i]
        if dhw and away: Td -= dt * .02 * (Td - 20); charge = False
        elif dhw:
            Td -= dt * .0025 * Vd / 100 * (Td - 20) / 3
            if i in draws: Td -= r.uniform(4, 9) * 200 / Vd
            charge = True if Td < 42 else False if Td > 50 else charge
        heat = o < 15; chill = cool and o > 21
        want = np.clip(UA * (21.3 - o) + 3 * (21.1 - Ti), 0, None) if heat else 0.
        setp = np.clip(24 + want / HA, 22, 55); store = Tb if pipe != "direct" else mass; d = charge and dhw
        if not d: run = True if store < setp - 2 and heat else False if (store > setp + 2 or not heat) else run
        q = e = 0.; cold = 1 - draw_k * max(55 - ps, 0)
        if d: e = Mx * (1 if onoff else .85); q = e * 2.6; ps = Td + q / flow * .6 + 3; pr = ps - q / flow
        elif chill: e = Mx * .5; q = -e * 3; pr = 20.; ps = pr + q / flow; K[i] = 1
        elif run: e = (Mx if onoff else np.clip(want / 3.5 * 1.2, Mn, Mx)) * cold; q = e * 3.5
        Ht[i] = heater and d and Td < 46; Hs[i] = heater and heat and o < -4 and run and not d; extra = 3. * (Ht[i] or Hs[i])
        if d: Td += dt * (q + extra) / cd
        emit = 0.
        if pipe == "direct":
            mass += dt * ((q + extra if run and not d else 0) - HA * (mass - Ti)) / m
            if run and not d: pr = mass - q / flow * .5; ps = pr + q / flow
            elif not d and not chill: ps += (mass - ps) * .1; pr += (mass - pr) * .1
            ls, lr = (ps, pr) if run or d or chill else (mass, mass); emit = HA * (mass - Ti)
        else:
            ls = min(setp, Tb) if pipe == "valve" else Tb; emit = HA * max(ls - Ti, 0) * .9 if heat else 0.; lr = ls - emit / lflow if heat else lr + (Ti - lr) * .02
            Tb += dt * ((q + extra if run and not d else 0) + (9 if wood and int(t[i]) % 24 in (18, 19, 20) else 0) - emit - .002 * (Tb - 20)) / cb
            if run and not d: pr = Tb - 1; ps = pr + q / flow
            elif not d and not chill: ps += (22 - ps) * .03; pr += (22 - pr) * .03
            if wood: Tb = min(Tb, 85)
        Ti += dt * (emit + (q * .3 if chill else 0) + .3 - UA * (Ti - o)) / cap
        E[i] = e + extra; D[i] = d
        for k, v in zip(X, (ps, pr, ls, lr, lr, Tb, Td, Ti, o)): X[k][i] = v
    s = slice(None, None, 15 // f); units = {"unit_of_measurement": "°C"}; states, config = {}, {
        C.CONF_DHW_ENABLED: dhw, C.CONF_HEAT_PUMP_MIN_POWER: Mn, C.CONF_HEAT_PUMP_MAX_POWER: Mx, C.CONF_TWO_ZONE_MODE: "on" if two else "off"}
    if dhw: config |= {C.CONF_DHW_MIN_TEMP: 42., C.CONF_DHW_TANK_VOLUME: float(Vd)}
    if pipe != "direct": config[C.CONF_BUFFER_TANK_VOLUME] = float(Vb)
    if pipe == "valve": config[C.CONF_MIXING_VALVE_MODE] = "manual"
    if answer is not None: config[C.CONF_HEATER_ON_POWER_METER] = answer
    if two: config[C.CONF_UPPER_EMITTER] = upper or "radiators"
    elif upper: config[C.CONF_UPPER_EMITTER] = upper
    config[C.CONF_LOWER_EMITTER] = lower or emitter
    def add(role, values, attributes=None):
        config[KEY[role]] = f"sensor.{role}"
        states[f"sensor.{role}"] = [NS(state=str(v), entity_id=f"{'binary_' if attributes is None and role.endswith('heater') else ''}sensor.{role}", attributes=attributes or {}) for v in values]
    skip = set() if pipe != "direct" else {"buffer"}
    if not dhw or not tank_sensor: skip.add("hot_water")
    if not water: skip |= set(WATER)
    if not house: skip |= {"house_supply", "house_return"}
    for role, wander in zip(X, r.uniform(-off, off, len(X))):
        if role not in skip: add(role, np.round(X[role][s] + r.normal(0, .15, len(X[role][s])) + wander, 1), units)
    if power: add("power", np.round(E[s], 3), {"unit_of_measurement": "kW", "device_class": "power"})
    if duty and dhw: add("duty", np.where(D[s], "hot_water", np.where(K[s], "cooling", "heating")))
    if mode: add("mode", np.where(K[s], "cool", "heat_dhw" if dhw else "heat"))
    for role, on in (("space_heater", Hs), ("tank_heater", Ht)):
        if role in signals and (dhw or role != "tank_heater"): add(role, np.where(on[s], "on", "off"))
    if own:
        for entity_id, value in zip(OWN.values(), ("on" if away else "off", "on")): states[entity_id] = [NS(state=value, entity_id=entity_id, attributes={})] * len(E[s])
    return config, states


def evidence(made):
    config, states = made
    return sh._evidence(config, ThermalParameters.from_config(config), states, max(map(len, states.values())), {k: v for k, v in OWN.items() if v in states})


def asked(made): return sorted(f"{v.rule}:{'+'.join(v.roles)}" for v in sc.review(evidence(made)) if v.state == Q)


def swap(*pairs):
    def wrong(made):
        config = dict(made[0])
        for a, b in pairs:
            if KEY[a] not in config or KEY[b] not in config: return None
            config[KEY[a]], config[KEY[b]] = config[KEY[b]], config[KEY[a]]
        return config, made[1]
    return wrong


def take(slot, other, same=False):
    """`slot` is given a sensor of the water `other` reads: another sensor there, or with `same` the very one."""
    def wrong(made):
        config, states = dict(made[0]), dict(made[1])
        if KEY[slot] not in config or KEY[other] not in config: return None
        source = config[KEY[other]]; config[KEY[slot]] = source if same else source + "_2"; states[source + "_2"] = states[source]
        return config, states
    return wrong


def half(made): return ({**made[0], **{k: made[0][k] / 2 for k in (C.CONF_HEAT_PUMP_MIN_POWER, C.CONF_HEAT_PUMP_MAX_POWER)}}, made[1]) if KEY["power"] in made[0] else None


WRONG = {"pump pair swapped": swap(("pump_supply", "pump_return")), "in/out swapped": swap(("indoor", "outdoor")),
         "pump return in loop slot": take("loop_return", "pump_return"), "loop return in pump slot": take("pump_return", "loop_return"),
         "tanks exchanged": swap(("buffer", "hot_water")), "tank sensor outdoors": take("hot_water", "outdoor"), "power at half": half,
         "one sensor twice": take("loop_return", "pump_return", True), "pump supply in house slot": take("house_supply", "pump_supply"),
         "house pair swapped": swap(("house_supply", "house_return")), "pump and house pairs exchanged": swap(("pump_supply", "house_supply"), ("pump_return", "house_return")),
         "pump supply in buffer slot": take("buffer", "pump_supply"), "pump return in buffer slot": take("buffer", "pump_return")}
V, B = dict(pipe="valve"), dict(pipe="buffer")
R = {"direct, floor": {}, "direct, radiators": dict(emitter="radiators"), "buffer, floor": B, "buffer, radiators": dict(B, emitter="radiators"),
     "valve, floor": V, "valve, radiators": dict(V, emitter="radiators"),
     "two floors, radiators over floor": dict(V, two=True), "two floors, floor over radiators": dict(V, two=True, emitter="radiators", upper="floor"),
     "two floors, floor on both": dict(V, two=True, upper="floor"), "one zone, radiators, upper answer left at floor": dict(V, emitter="radiators", upper="floor"),
     "no hot water": dict(V, dhw=False), "hot water, no tank sensor": dict(V, tank_sensor=False),
     "hot water, no tank sensor, no duty or mode, summer": dict(V, tank_sensor=False, duty=False, mode=False, season="summer"),
     "the same, 6 K warmer": dict(V, tank_sensor=False, duty=False, mode=False, season="summer", warmer=6.),
     "on/off pump": dict(V, onoff=True), "on/off pump, draw 2 %/K lower below 55 °C": dict(V, onoff=True, draw_k=.02), "wood furnace": dict(V, wood=True),
     "both heaters metered, both signalled": dict(V, heater=True), "both heaters metered, tank heater signalled": dict(V, heater=True, signals=("tank_heater",)),
     "both heaters metered, space heater signalled": dict(V, heater=True, signals=("space_heater",)), "heaters metered, no signal": dict(V, heater=True, signals=()),
     "heaters metered, no signal, answered yes": dict(V, heater=True, signals=(), answer=True), "no heater, no signal, answered no": dict(V, signals=(), answer=False),
     "no power sensor": dict(V, power=False), "no water sensors": dict(V, water=False), "no house sensors": dict(V, house=False), "no pump mode or duty": dict(V, mode=False, duty=False),
     "cooling, mode known": dict(cool=True, season="summer"), "cooling, no mode or duty": dict(cool=True, season="summer", mode=False, duty=False),
     "cooling, no mode or duty, no hot water": dict(cool=True, season="summer", mode=False, dhw=False), "cooling, no mode, no water sensors": dict(cool=True, season="summer", mode=False, dhw=False, water=False),
     "cooling, valve, no mode or duty": dict(V, cool=True, season="summer", mode=False, duty=False), "summer": dict(V, season="summer"), "mild": dict(V, season="mild"), "tank off while away": dict(V, away=True), "away not recorded": dict(V, away=True, own=False), "first day": dict(V, days=1)}


def row(job):
    name, kw, off = job; made = [plant(s, **kw, off=off) for s in range(10)]; right = [asked(m) for m in made]
    why = collections.Counter(v.why for m in made for v in sc.review(evidence(m)) if v.state == sc.UNCHECKED)
    found = {w: (sum(bool(asked(x)) for x in xs), len(xs)) for w, f in WRONG.items() if (xs := [x for m in made if (x := f(m)) is not None])}
    return name, sum(map(bool, right)), dict(collections.Counter(q for a in right for q in a)), found, sorted(why)


if __name__ == "__main__":
    off = 1.5 if "off" in sys.argv else 0.
    with multiprocessing.Pool(4) as pool:
        rows = list(pool.imap(row, [(n, k, off) for n, k in R.items()]))
    for name, false, which, found, why in rows:
        print(f"| {name} | false {false}/10 {which or ''} | {'; '.join(f'{w} {a}/{b}' for w, (a, b) in found.items())} | {', '.join(why)} |")
    print("right entries questioned:", sum(x[1] for x in rows), "of", 10 * len(rows))
