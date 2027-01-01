"""D6-s10 part 2: sentences part 1 left undecided that a twin's probe or a new drive decides."""
import importlib.util
from pathlib import Path
import probelib
from probelib import check
HERE = Path(__file__).resolve().parent
F = "translations/fi.json#"


def load(name):
    """A sibling's module and the checks it registers, taken back out of the list."""
    n = len(probelib.CHECKS)
    sp = importlib.util.spec_from_file_location("p2_" + name, HERE / f"{name}.py"); m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m); got = probelib.CHECKS[n:]; del probelib.CHECKS[n:]
    return m, got


#: unit decided here -> (probe file, the twin with the same sentence, words of its fact)
TWINS = {"94a95e63b0.1": ("s6", "raw_today and raw_tomorrow"), "65edde0710.1": ("s0", "crawl space adds loss"),
         "65edde0710.2": ("s0", "crawl space adds loss"), "65edde0710.3": ("s0", "crawl space adds loss"),
         "116bcde5a4.1": ("s0", "light store 0.02"), "116bcde5a4.2": ("s0", "light store 0.02"),
         "a1113f65fe.2": ("s0", "0.25 kW/C at 20 K"), "bdf8403a95.1": ("s4", "a sensor with today's prices"),
         "dc9ad64b31": ("s8", "radiators are given a sub-hour"), "67000caba6": ("s8", "a defrost interval is not booked"),
         "0909460595": ("s9", "the package's alarm entity"), "b04985386f": ("s9", "the default cold-water inlet"),
         "4946c7bed0": ("s10", "with precipitation type on")}
MODS = {n: load(n) for n in sorted({v[0] for v in TWINS.values()} | {"s10"})}
for unit, (name, words) in TWINS.items():
    hit = [c for c in MODS[name][1] if c[1].startswith(words)]
    assert hit, (unit, words)
    check(F + unit, hit[0][1], hit[0][3], kind=hit[0][2])

S = MODS["s10"][0]


def empty_day():
    runs, found = S.band(((S.C.CONF_DAY_START_HOUR, 22), (S.C.CONF_DAY_END_HOUR, 6)))
    return "day_window_empty" in found and all(ok and not out for ok, out, _n in runs)


check(F + "3515a42317.1", "an empty heating day: the plan runs and stays inside the band", empty_day)
check(F + "2fe734b95b", "19 writes a day are 6935 a year, 20 are 7300, against the 7000 the same text states; the form accepts 20",
      lambda: 19 * 365 <= 7000 < 20 * 365 and S.C.HEAT_CURVE_PERSISTENT_WRITES_PER_DAY_RANGE[1] >= 20)


def cycle_steps(draw_kw, heat_kw):
    """Quarter-hours until the modelled tank reaches the disinfection temperature, from 45 degC."""
    p = S.TP(S.PR.house()); m = S.TM.ThermalModel(p); t, n = 45.0, 0
    while t < p.dhw_legionella_temp and n < 400:
        t = m.simulate_dhw_step(t, heat_kw, 12.0, 0.25, draw_power=draw_kw); n += 1
    return n


def shorter_cycle():
    base, less, element = cycle_steps(1.0, 3.0), cycle_steps(0.2, 3.0), cycle_steps(1.0, 6.0)
    return base < 400 and less < base and element < base


check(F + "972b15913e", "in the tank model a smaller draw, and 3 kW of extra heat, each reach the disinfection temperature sooner", shorter_cycle)
