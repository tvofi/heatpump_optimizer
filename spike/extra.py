"""What rows.py does not show: the sensor-offset limit, the life of a finding, the tables' completeness, what each rule adds, and the dropped rule 6.
Usage: as rows.py. The offset scan is first."""
import collections, multiprocessing
from datetime import timedelta
import numpy as np
from heatpump_optimizer import const as C, setup_check as sc
from heatpump_optimizer.setup_check import FITS, QUESTION, UNCHECKED, review, speak
from rows import START, KEY, R, WRONG, asked, evidence, plant, take
ORDER = ("pump pair swapped", "in/out swapped", "house pair swapped")


def scan(job):
    limit, name, off = job; shipped, sc.SENSORS_DIFFER_K = sc.SENSORS_DIFFER_K, limit; made = [plant(s, **R[name], off=off) for s in range(10)]
    found = {w: sum(any(a.startswith("order") for a in asked(x)) for m in made if (x := WRONG[w](m))) for w in ORDER}
    out = limit, name, sum(any(a.startswith("order") for a in asked(m)) for m in made), sum(bool(asked(m)) for m in made), found, [asked(m) for m in made if asked(m)]
    sc.SENSORS_DIFFER_K = shipped
    return out


def fast(made):
    """Rule 6: a tank that warms faster than the pump could: entered highest power, COP 6, entered volume; hours with a heater or a fire left out."""
    config, _ = made; e, hits = evidence(made), []
    if e.kw is None: return False
    for role, litres in (("buffer", config.get(C.CONF_BUFFER_TANK_VOLUME)), ("hot_water", config.get(C.CONF_DHW_TANK_VOLUME))):
        if role in e.c and litres:
            rise = np.diff(e.c[role]) > e.max_kw * 6 * sc.SAMPLE_H / (litres * .001163) + 2 * .5
            hits.append((rise if e.heater is None else rise & ~e.heater[1:]).sum() >= sc.MIN_RUNS)
    return any(hits)


def cases(name):
    out = collections.Counter()
    for s in range(4):
        made = plant(s, **R[name])
        for wrong, f in [("right", lambda m: m), *WRONG.items()]:
            if (x := f(made)) is None: continue
            by = {a.split(":")[0] for a in asked(x)}; out[wrong, "tried"] += 1; out[wrong, "found"] += bool(by); out[wrong, "with rule 6"] += bool(by) or fast(x)
            out[wrong, "rule 6 alone"] += fast(x)
            for rule in sc.RULES: out[wrong, f"only {rule.__name__}"] += by == {rule.__name__}
    return out


class Spy(dict):
    def __init__(self, d, seen): super().__init__(d); self.seen = seen
    def __getitem__(self, k): self.seen.add(k); return super().__getitem__(k)
    def get(self, k, d=None): self.seen.add(k); return super().get(k, d)


def life():
    made = plant(0, pipe="valve", signals=()); right = review(evidence(made)); say = lambda raised, m: speak(raised, review(evidence(m)))
    ids = lambda ask: {v.key for v in ask}
    twin = take("loop_return", "pump_return", True)(made); ask, _ = say((), twin); up = ids(ask); print("same_sensor raised:", [k.rsplit("_", 1)[0] for k in up])
    direct = ({k: v for k, v in twin[0].items() if k not in (C.CONF_MIXING_VALVE_MODE, C.CONF_BUFFER_TANK_VOLUME, KEY["buffer"])}, twin[1])
    a, c = say(up, direct); print("  user answers no tank, no valve: raised", len(a), "cleared", c == up)
    empty = ({k: v for k, v in twin[0].items() if k != KEY["loop_return"]}, twin[1]); a, c = say(up, empty); print("  user empties the slot: raised", len(a), "cleared", c == up)
    a, c = say(up, twin); print("  nothing changed: raised", len(a), "cleared", len(c), "same keys", ids(a) == up)
    half = ({**made[0], C.CONF_HEAT_PUMP_MAX_POWER: made[0][C.CONF_HEAT_PUMP_MAX_POWER] / 2, C.CONF_HEATER_ON_POWER_METER: False}, made[1]); ask, _ = say((), half); up = ids(ask)
    print("power raised:", [k.rsplit("_", 1)[0] for k in up])
    a, c = say(up, ({**half[0], C.CONF_HEAT_PUMP_MAX_POWER: made[0][C.CONF_HEAT_PUMP_MAX_POWER]}, half[1])); print("  user corrects the figure: raised", len(a), "cleared", c == up)
    a, c = say(up, ({**half[0], C.CONF_HEATER_ON_POWER_METER: True}, half[1])); print("  user answers a heater is on the meter (now unchecked): raised", len(a), "cleared", c == up)
    quiet = (half[0], {**half[1], "sensor.power": []}); a, c = say(up, quiet); print("  meter not recorded for a while, same entries: raised", len(a), "cleared", len(c))
    a, c = say(up, ({**half[0], C.CONF_DHW_WINDOWS: "06:00-08:00"}, half[1])); print("  an entry no rule reads changes: same keys", ids(a) == up)
    cold = take("hot_water", "outdoor")(plant(0, pipe="valve", form="one daily")); ask, _ = say((), cold); up = ids(ask); print("tank_level raised:", [k.rsplit("_", 1)[0] for k in up])
    a, c = say(up, ({**cold[0], C.CONF_DHW_WINDOWS: "18:00-20:00"}, cold[1])); print("  user changes the hot-water windows: raised afresh", len(a), "old id cleared", {k for k in up if k.startswith("tank_level")} <= c)
    old = [plant(s, pipe="valve", form="weekend", minimum=50., tank_loss=2., draws=False) for s in range(10)]; new = [({**m[0], C.CONF_DHW_WINDOWS: "06:00-22:00"}, m[1]) for m in old]
    hit = lambda since: sum(any(v.rule == "tank_level" and v.state == QUESTION for v in review(evidence(m, since))) for m in new)
    print("weekend window changed to daily just now, right tank sensor: questioned", hit(START + timedelta(days=10)), "of 10; without the entry's change time", hit(None))
    for s in range(20):
        lost = take("loop_return", "pump_supply")(plant(s, pipe="valve"))
        if len(asked(lost)) > 1: break
    print("one misplaced sensor, two rules, house", s, asked(lost), "-> repairs", sorted(k.rsplit("_", 1)[0] for k in ids(say((), lost)[0])))


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        rows = pool.map(scan, [(k, n, 1.5) for k in (0., 1., 1.5, 2., 2.5, 3.) for n in ("valve, floor", "valve, radiators", "buffer, floor", "direct, floor", "summer", "mild")])
        every = [n for n in R]; full = sum(pool.map(cases, every), collections.Counter()); offs = {o: pool.map(scan, [(sc.SENSORS_DIFFER_K, n, o) for n in every]) for o in (.5, 1., 1.5)}
    print("sensors off by up to 1.5 °C each, six rows of ten houses; limit: right entries `order` questions; wrong ones it finds, of 60")
    for k in (0., 1., 1.5, 2., 2.5, 3.):
        some = [r for r in rows if r[0] == k]; print(f"  {k} K: {sum(r[2] for r in some)}; {({w: sum(r[4][w] for r in some) for w in ORDER})}")
    for o, got in offs.items():
        print(f"all {len(every)} rows, sensors off by up to {o} °C, limit as shipped: right entries questioned", sum(r[3] for r in got), "of", 10 * len(every), {r[1]: r[5] for r in got if r[3]} or "")
    print("\nall rows, four houses each")
    for w in ("right", *WRONG): print(f"  {w}: " + ", ".join(f"{k} {full[w, k]}" for k in ("tried", "found", "with rule 6", "rule 6 alone", *(f"only {r.__name__}" for r in sc.RULES)) if full[w, k] or k in ("tried", "found", "rule 6 alone")))
    print("\nlife of a finding"); life()
    gaps = set()
    for name in R:
        e = evidence(plant(0, **R[name]))
        for rule, (roles, entered) in sc.RULES.items():
            seen, read, declared = set(), set(), set()
            class E:
                def __init__(self, log): self.__dict__["log"] = log
                def __getattr__(self, k): self.log.add(k); v = getattr(e, k); return Spy(v, seen) if k in ("c", "entity") else v
            named = {r for v in rule(E(read)) for r in v.roles}; entered(E(declared))
            gaps |= {(rule.__name__, k) for k in read - declared - {"c", "entity", "kw", "hot_water", "cooling", "heater", "tank_kept", "loss_scale"}}
            gaps |= {(rule.__name__, k) for v in rule(e) for k in seen - set(roles) - named}
    print("\nentries a rule reads and does not declare:", sorted(gaps) or "none")
