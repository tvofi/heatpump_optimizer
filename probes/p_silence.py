"""Live sensors that stand still, and a dead one that used to rest: what the reader says of them. Arg: the tree."""
import os, sys, logging
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
repo = sys.argv[1]
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from datetime import timedelta
from harness import FakeHass, FakeState
from heatpump_optimizer import const as c, inputs
from plants import _R9F13_NOW as NOW

UNIT = {c.CONF_POWER_ENTITY: "W", c.CONF_COMPRESSOR_FREQ_SENSOR: "Hz", c.CONF_COMPRESSOR_FREQ_ENTITY: "Hz",
        c.CONF_COP_ENTITY: None, c.CONF_FLOW_METER_ENTITY: "L/min", c.CONF_THERMAL_POWER_ENTITY: "kW",
        c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "°C", c.CONF_ROOM_SOURCE_A_POWER_ENTITY: "W"}


def walk(key, trace, hours, read_min=5):
    """trace(minute) -> value string; the source reports only when it changes. [(minute, ok, problem, limit, shown)]."""
    clock = [NOW]
    hass = FakeHass({})
    eid = "number.x" if key == c.CONF_COMPRESSOR_FREQ_ENTITY else "sensor.x"
    out, last = [], None
    for m in range(0, int(hours * 60) + 1):
        v = trace(m)
        clock[0] = NOW + timedelta(minutes=m)
        if v is not None and v != last:
            hass.states.set(eid, FakeState(v, unit=UNIT[key], last_updated=clock[0], last_reported=clock[0]))
            last = v
        if m % read_min == 0:
            r = inputs.InputReader(hass, {key: eid}, now=lambda: clock[0])
            got = r.read(key)
            out.append((m, got.ok, got.problem, got.max_age_minutes, r.health.stale_keys))
    return out


def report(name, out, from_min):
    bad = [x for x in out if x[0] >= from_min and not x[1]]
    shown = [x for x in bad if x[4]]
    first = (bad[0][0] - from_min) / 60 if bad else None
    lim = [x[3] for x in out if x[0] >= from_min][0]
    print(f"{name}: limit {lim} min; refused {len(bad) * 5 / 60:.1f} h, named as a problem {len(shown) * 5 / 60:.1f} h; first after {first} h")


D = 1440
# A. A dead pump meter. By day it changes every ten minutes, 1.9-2.5 kW; each night it stands at 0 W for `rest` hours; it dies at noon of day 4.
for rest in (0, 2, 8, 12):
    end = 3 * D + 12 * 60 + 5

    def meter(m, rest=rest, end=end):
        if m >= end:
            return None
        h = (m % D) / 60
        return "0" if h < rest else str(1900 + (m // 10) * 7 % 600)
    out = walk(c.CONF_POWER_ENTITY, meter, end / 60 + 24 * 8, 30)
    dead = [x for x in out if x[0] >= end]
    last_ok = max((x[0] for x in dead if x[1]), default=None)
    print(f"DEAD pump meter, {rest:2d} h a night at 0 W before it died running: its last figure is taken as the draw for "
          f"{None if last_ok is None else round((last_ok - end) / 60, 1)} h (limit {dead[0][3]} min)")


# B. Live sensors that hold one value while the pump runs steadily or rests, after a day and a half of change.
def then(first, hold):
    return lambda m: first(m) if m < 36 * 60 else hold


vary = lambda lo, step, span: (lambda m: str(lo + (m // 10) * step % span))
START = 36 * 60
report("LIVE frequency sensor, modulating 36 h, then 12 h at the lowest speed, 30 Hz",
       walk(c.CONF_COMPRESSOR_FREQ_SENSOR, then(vary(45, 7, 25), "30"), 48), START)
report("LIVE frequency number, written each half hour for 36 h, then the plan rests the pump 12 h",
       walk(c.CONF_COMPRESSOR_FREQ_ENTITY, then(lambda m: str(30 + (m // 30) * 7 % 40), "44"), 48), START)
report("LIVE COP sensor, keeps its last figure while the pump rests 12 h",
       walk(c.CONF_COP_ENTITY, then(lambda m: f"{3.0 + ((m // 10) * 7 % 12) / 10:.1f}", "3.4"), 48), START)
report("LIVE flow meter in whole L/min, 36 h varying, then 12 h at 16",
       walk(c.CONF_FLOW_METER_ENTITY, then(vary(14, 7, 9), "16"), 48), START)
report("LIVE pump meter in steps of 100 W, 36 h modulating, then 12 h at 1.2 kW",
       walk(c.CONF_POWER_ENTITY, then(vary(1900, 100, 600), "1200"), 48), START)
report("LIVE return probe, pump off 12 h",
       walk(c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, then(lambda m: f"{27 + ((m // 10) * 7 % 30) / 10:.1f}", "21.5"), 48), START)
report("LIVE heater's plug, 36 h varying, then 12 h at 1000 W",
       walk(c.CONF_ROOM_SOURCE_A_POWER_ENTITY, then(vary(900, 13, 200), "1000"), 48), START)
