"""A house meter that reports only on change: how long a dead one is believed, and when a live one is refused. Arg: the tree."""
import logging, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
repo = sys.argv[1]
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from datetime import timedelta
from harness import FakeHass, FakeState
from heatpump_optimizer import const as c, inputs
from plants import _R9F13_NOW as NOW

KEY, D = c.CONF_HOUSE_POWER_ENTITY, 1440


def walk(trace, hours, unit="W", every=30, scale=1.0, restart_at=None):
    clock, hass, out, last = [NOW], FakeHass({}), [], None
    for m in range(0, int(hours * 60) + 1, 5):
        clock[0] = NOW + timedelta(minutes=m)
        if restart_at is not None and m == restart_at:
            hass, last = FakeHass({}), None  # Home Assistant restarted: nothing remembered, and every state is new
            hass.states.set("sensor.x", FakeState(trace(m) or dead_value[0], unit=unit, last_updated=clock[0], last_reported=clock[0]))
            last = trace(m)
        v = trace(m)
        if v is not None and v != last:
            hass.states.set("sensor.x", FakeState(v, unit=unit, last_updated=clock[0], last_reported=clock[0]))
            last = v
            dead_value[0] = v
        if m % every == 0:
            r = inputs.InputReader(hass, {KEY: "sensor.x"}, now=lambda: clock[0], scale=scale)
            got = r.read_state_power_kw(KEY, sign="positive") if False else r.read_power_kw(KEY)
            out.append((m, got.ok, got.max_age_minutes, bool(r.health.stale_keys)))
    return out


dead_value = ["0"]


def believed(name, rest_h, last, end_h=84, days=8, **kw):
    def trace(m):
        if m >= end_h * 60:
            return None
        if m >= end_h * 60 - 5:
            return last
        h = m % D / 60
        return "60" if h < rest_h else str(400 + (m // 5) * 37 % 3000)
    out = [x for x in walk(trace, end_h + 24 * days, **kw) if x[0] >= end_h * 60]
    ok = [x[0] for x in out if x[1]]
    named = [x for x in out if x[3]]
    print(f"DEAD {name}: believed {round((max(ok) - end_h * 60) / 60 + 0.5, 1) if ok else 0} h, limit {out[0][2]} min, named for {len(named) / 2} h of {len(out) / 2}")


believed("house meter at 6.4 kW, never at rest", 0, "6400")
believed("house meter at 6.4 kW, 8 h a night under 0.1 kW", 8, "6400")
believed("house meter at 6.4 kW, 12 h a night under 0.1 kW", 12, "6400")
believed("house meter at 6.4 kW, age scale 0.5", 8, "6400", scale=0.5)
believed("house meter at 6.4 kW, Home Assistant restarted 2 h after it died (its state restored)", 8, "6400", restart_at=86 * 60)


def live(name, trace, hours, start_h, **kw):
    out = [x for x in walk(trace, hours, **kw) if x[0] >= start_h * 60]
    bad = [x for x in out if not x[1]]
    print(f"LIVE {name}: refused {len(bad) / 2} h of {len(out) / 2}, named {sum(x[3] for x in bad) / 2} h, limit {out[0][2]} min, first {None if not bad else bad[0][0] / 60 - start_h} h")


busy = lambda m: str(400 + (m // 5) * 37 % 3000)
live("meter in 1 W steps, away for a week at 180-240 W", lambda m: busy(m) if m < 2 * D else str(180 + (m // 20) * 7 % 60), 24 * 9, 48)
live("meter in 0.1 kW steps, away for a week, a fridge every 40 min", lambda m: str(0.1 * ((m // 5) * 7 % 30)) [:3] if m < 2 * D else ("0.3" if m // 20 % 2 else "0.2"), 24 * 9, 48, unit="kW")
live("meter in 1 kW steps, away for a week at 1 kW shown", lambda m: str((m // 30) * 3 % 7) if m < 2 * D else "1", 24 * 9, 48, unit="kW")
live("net meter held at 0 by a battery for a week", lambda m: busy(m) if m < 2 * D else ("20" if m // 60 % 2 else "0"), 24 * 9, 48)
live("net meter exporting a steady 3 kW for 9 h", lambda m: busy(m) if m < 2 * D else ("-3000" if 8 <= m % D / 60 < 17 else busy(m)), 24 * 5, 48)
