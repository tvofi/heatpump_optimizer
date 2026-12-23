"""D1 step 3 census over this sub-seat's InputReader-routed and bypass-read inputs.

Metric: per input, the delivered value/flag under six states -- live,
``unavailable``, ``unknown``, last_reported 2 h AHEAD of the clock (future),
a polling source silent past its limit (dead), and unavailable-then-live
inside one interval (returning, second read) -- counted as "fabricated" when a
non-live state delivers a usable value (``ok`` or a non-None delivered value).
Bypass readers (inputs:read_temperature_delta_k, inputs:setpoint_and_unit,
coordinator:_dhw_inlet_c, coordinator:_entity_price, away:interpret_presence,
freq_control:resolve_reading) are driven with the same states.
Clock: frozen (homeassistant.util.dt.freeze) at 2026-03-29 01:30 UTC, the EU
spring-forward instant, and re-run at 2026-10-25 00:30 UTC (fall-back); all
ages are UTC differences.
Key: the value the production read delivers (``reading.ok``/``value``/``flag``, or the helper's return).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/C/input_census.py
Expected: fabricated=0 for every InputReader key in both DST clocks; bypass
readers: hysteresis/setpoint/away future+dead deliver (no age gate, by design:
settings/presence), grid fee and frequency deliver on future/dead (findings
C1/C2 cover the consequences), dhw_inlet refuses future and dead.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared linux sandbox.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, tempfile
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="d1k2c_"))
_t0p, _t0t = time.process_time(), time.thread_time()

from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, inputs, away, coordinator as cm, freq_control  # noqa: E402

# key -> (live state, unit, kind)
READER = {
    "CONF_BUFFER_ROOM_TEMP_ENTITY": ("15.0", "°C", "num"),
    "CONF_BUFFER_TANK_TEMP_ENTITY": ("40.0", "°C", "num"),
    "CONF_COP_ENTITY": ("3.2", None, "num"),
    "CONF_DHW_TEMP_ENTITY": ("50.0", "°C", "num"),
    "CONF_ENERGY_ENTITY": ("1234.5", "kWh", "num"),
    "CONF_EXTERNAL_HEAT_ENTITY": ("80.0", "°C", "num"),
    "CONF_FLOOR_RETURN_TEMP_ENTITY": ("28.0", "°C", "num"),
    "CONF_FLOW_METER_ENTITY": ("12.0", "L/min", "flow"),
    "CONF_HEAT_ENERGY_ENTITY": ("4321.0", "kWh", "num"),
    "CONF_HEAT_PUMP_DEFROST_ENTITY": ("on", None, "bool"),
    "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY": ("on", None, "bool"),
    "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY": ("on", None, "bool"),
    "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY": ("on", None, "bool"),
}


def states(now, live, unit):
    H = timedelta(hours=1)
    mk = lambda s, **kw: FakeState(s, unit=unit, **kw)
    return {
        "live": mk(live, last_updated=now - timedelta(minutes=1)),
        "unavailable": mk("unavailable", last_updated=now),
        "unknown": mk("unknown", last_updated=now),
        "future": mk(live, last_updated=now - H, last_reported=now + 2 * H),
        "dead": mk(live, last_updated=now - 30 * H, last_reported=now - 29 * H),
    }


def reader_read(hass, key, kind, now):
    r = inputs.InputReader(hass, {key: "sensor.x"}, now=lambda: now)
    if kind == "bool":
        x = r.read_bool(key)
        return x.ok and x.flag is not None
    if kind == "flow":
        x = r.read_flow_kg_s(key)
    else:
        x = r.read(key)
    return x.ok and x.value is not None


def census(now):
    dt_util.freeze(now)
    fabricated = {}
    for name, (live, unit, kind) in READER.items():
        key = getattr(const, name)
        bad = []
        for label, st in states(now, live, unit).items():
            hass = FakeHass()
            hass.states.set("sensor.x", st)
            got = reader_read(hass, key, kind, now)
            if (label == "live") != got:
                bad.append(label)
        # returning inside one interval: unavailable, then live
        hass = FakeHass()
        hass.states.set("sensor.x", states(now, live, unit)["unavailable"])
        first = reader_read(hass, key, kind, now)
        hass.states.set("sensor.x", states(now, live, unit)["live"])
        second = reader_read(hass, key, kind, now)
        if first or not second:
            bad.append("returning")
        fabricated[name] = bad
    return fabricated


def bypass(now):
    dt_util.freeze(now)
    out = {}
    probes = {
        "CONF_DHW_HYSTERESIS_ENTITY": (lambda h: inputs.read_temperature_delta_k(h, "sensor.x"), "5", "K"),
        "CONF_DHW_SETPOINT_ENTITY": (lambda h: inputs.setpoint_and_unit(h, "sensor.x"), "50", "°C"),
        "CONF_DHW_INLET_ENTITY": (lambda h: cm._dhw_inlet_c(h, "sensor.x"), "8", "°C"),
        "CONF_GRID_FEE_ENTITY": (lambda h: cm._entity_price(h, "sensor.x"), "0.40", "SEK/kWh"),
        "CONF_AWAY_PRESENCE_ENTITY": (lambda h: away.interpret_presence(h.states.get("sensor.x").state, "person.x"), "not_home", None),
        "CONF_COMPRESSOR_FREQ_SENSOR": (lambda h: freq_control.resolve_reading(None, "sensor.x", h.states.get, 20, 90)[0], "45", "Hz"),
    }
    for name, (fn, live, unit) in probes.items():
        delivered = []
        for label, st in states(now, live, unit).items():
            hass = FakeHass()
            hass.states.set("sensor.x", st)
            v = fn(hass)
            if v is not None and label != "live":
                delivered.append(label)
        out[name] = delivered
    return out


for tag, now in (("spring", datetime(2026, 3, 29, 1, 30, tzinfo=timezone.utc)),
                 ("fall", datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc))):
    fab = census(now)
    total = sum(len(v) for v in fab.values())
    print(f"RESULT reader_fabricated_{tag}={total} cells of {len(READER) * 6}")
    for k, v in fab.items():
        if v:
            print(f"  {tag} {k}: {v}")
    for k, v in bypass(now).items():
        print(f"RESULT bypass_{tag}_{k}={len(v)} non-live states delivered {v}")
dt_util.freeze(None)
pc, tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
except Exception:
    sw = "na"
print(f"RESULT swapins={sw}")
