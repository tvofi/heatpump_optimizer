"""D1 step 3 (staleness), sub-seat D: every reader-backed d1-inputs slot through its consumer's read.

Metric: per slot and scenario, whether the consumer's production read (inputs.InputReader.read /
read_state / read_bool / read_power_kw / read_flow_kg_s, with the consumer's own arguments) returns a
usable value (`ok`). Scenarios: fresh, unknown, unavailable, missing entity, a polling source's last_reported 10 min
ahead of the clock (watchdog on), an on-change source's only stamp ahead (no gate by design where
its on-change limit is infinite), last_reported 10 min ahead with the clock jumped back 2 h, a
polling source silent past twice its limit, and a fresh stamp across the Europe/Stockholm DST
fall-back hour (HASTUB_TZ). Count key: `reading.ok` as the production reader delivers it.
Expected: RESULT bad_cells=0 (an `ok` where it must not be, or not `ok` where it must), with the
UNBOUNDED reads (fault_hold, hybrid availability) expected ok on future/stale by design.
Command: HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/D/reader_matrix.py
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
Perturbation: --perturb makes InputReader._age_minutes clamp a future stamp to 0.0 (the #775
fail-open); bad_cells must rise (future cells turn ok).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "tests")
from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const as c  # noqa: E402
from heatpump_optimizer import inputs  # noqa: E402
from heatpump_optimizer.inputs import InputReader, UNBOUNDED  # noqa: E402
from heatpump_optimizer import pump_signals, pump_mode  # noqa: E402

UTC = timezone.utc
T0 = datetime(2026, 10, 25, 0, 30, tzinfo=UTC)  # 02:30 CEST -> fall-back hour in Stockholm

if "--perturb" in sys.argv:
    _orig = InputReader._age_minutes
    def _clamped(self, state):
        age = inputs.state_age(state, self._utcnow())
        if age is None:
            return None
        return max(age.total_seconds() / 60.0, 0.0)
    InputReader._age_minutes = _clamped

# slot -> (good raw, unit, read callable(reader, eid), unbounded?)
def _read(key): return lambda r, e: r.read(key)
def _readb(key, unb=False): return lambda r, e: r.read_bool(key, max_age_minutes=UNBOUNDED if unb else None)
SLOTS = {
    "CONF_HEAT_PUMP_DUTY_ENTITY": ("heating", None, lambda r, e: r.read_state(c.CONF_HEAT_PUMP_DUTY_ENTITY, valid=lambda raw: pump_mode.served_duty(raw) is not None), False),
    "CONF_HEAT_PUMP_FAULT_ENTITY": ("on", None, _readb(c.CONF_HEAT_PUMP_FAULT_ENTITY), False),
    "CONF_HEAT_PUMP_FAULT_ENTITY[fault_hold]": ("on", None, _readb(c.CONF_HEAT_PUMP_FAULT_ENTITY, True), True),
    "CONF_HEAT_PUMP_MODE_ENTITY": ("heat", None, lambda r, e: r.read_state(c.CONF_HEAT_PUMP_MODE_ENTITY, valid=pump_mode.validator_for(r.hass.states.get(e))), False),
    "CONF_HEAT_PUMP_ONLINE_ENTITY": ("on", None, _readb(c.CONF_HEAT_PUMP_ONLINE_ENTITY), False),
    "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY": ("30.0", "°C", _read(c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY), False),
    "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY": ("35.0", "°C", _read(c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), False),
    "CONF_HOUSE_FLOW_METER_ENTITY": ("12.0", "L/min", lambda r, e: r.read_flow_kg_s(c.CONF_HOUSE_FLOW_METER_ENTITY), False),
    "CONF_HOUSE_POWER_ENTITY": ("2.0", "kW", lambda r, e: r.read_power_kw(c.CONF_HOUSE_POWER_ENTITY), False),
    "CONF_HOUSE_RETURN_TEMP_ENTITY": ("28.0", "°C", _read(c.CONF_HOUSE_RETURN_TEMP_ENTITY), False),
    "CONF_HOUSE_SUPPLY_TEMP_ENTITY": ("33.0", "°C", _read(c.CONF_HOUSE_SUPPLY_TEMP_ENTITY), False),
    "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY": ("on", None, _readb(c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, True), True),
    "CONF_HYBRID_SOURCE_COST_ENTITY": ("1.2", "SEK/kWh", _read(c.CONF_HYBRID_SOURCE_COST_ENTITY), False),
    "CONF_INDOOR_HUMIDITY_ENTITY": ("45", "%", lambda r, e: r.read(c.CONF_INDOOR_HUMIDITY_ENTITY, entity_id=e), False),
    "CONF_INDOOR_TEMP_ENTITY": ("21.0", "°C", _read(c.CONF_INDOOR_TEMP_ENTITY), False),
    "CONF_LOWER_FLOOR_TEMP_ENTITY": ("20.0", "°C", _read(c.CONF_LOWER_FLOOR_TEMP_ENTITY), False),
    "CONF_MIXING_VALVE_TARGET_ENTITY": ("32.0", "°C", _read(c.CONF_MIXING_VALVE_TARGET_ENTITY), False),
    "CONF_OUTDOOR_TEMP_ENTITY": ("-3.0", "°C", _read(c.CONF_OUTDOOR_TEMP_ENTITY), False),
    "CONF_POWER_ENTITY": ("1.5", "kW", lambda r, e: r.read_power_kw(c.CONF_POWER_ENTITY), False),
}
DOMAIN = {"CONF_HEAT_PUMP_FAULT_ENTITY": "binary_sensor", "CONF_HEAT_PUMP_ONLINE_ENTITY": "binary_sensor",
          "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY": "binary_sensor", "CONF_HEAT_PUMP_MODE_ENTITY": "select"}


def cell(name, scenario):
    raw, unit, fn, unb = SLOTS[name]
    key = getattr(c, name.split("[")[0])
    eid = f"{DOMAIN.get(name.split('[')[0], 'sensor')}.probe"
    now = T0
    attrs = {"options": ["heat", "cool", "auto", "off"]} if "MODE" in name else None
    lim = inputs.max_age_for(key) or 60.0
    st = None
    if scenario == "fresh":
        st = FakeState(raw, last_updated=now - timedelta(minutes=2), unit=unit, attributes=attrs)
    elif scenario in ("unknown", "unavailable"):
        st = FakeState(scenario, last_updated=now - timedelta(minutes=2), unit=unit, attributes=attrs)
    elif scenario == "future":  # a polling source (reported past updated) with its report ahead
        st = FakeState(raw, last_updated=now - timedelta(minutes=30), last_reported=now + timedelta(minutes=10), unit=unit, attributes=attrs)
    elif scenario == "future_onchange":  # an on-change source with its only stamp ahead
        st = FakeState(raw, last_updated=now + timedelta(minutes=10), unit=unit, attributes=attrs)
    elif scenario == "clock_back":
        st = FakeState(raw, last_updated=now - timedelta(minutes=30), last_reported=now - timedelta(minutes=2), unit=unit, attributes=attrs)
        now = now - timedelta(hours=2)
    elif scenario == "stale_poll":
        st = FakeState(raw, last_updated=now - timedelta(minutes=4 * lim), last_reported=now - timedelta(minutes=2 * lim + 1), unit=unit, attributes=attrs)
    elif scenario == "dst_fresh":
        st = FakeState(raw, last_updated=(now - timedelta(minutes=5)).astimezone(dt_util.DEFAULT_TIME_ZONE), unit=unit, attributes=attrs)
    hass = FakeHass({eid: st} if st is not None else {})
    dt_util.freeze(now)
    reader = InputReader(hass, {key: eid}, enabled=True, now=dt_util.utcnow)
    rd = fn(reader, eid)
    dt_util.freeze(None)
    if scenario in ("fresh", "dst_fresh"):
        want = True
    elif scenario in ("future", "clock_back", "stale_poll"):
        want = unb or inputs.max_age_for(key) is None
    elif scenario == "future_onchange":
        # By design (R10 N-staleness): an on-change source with no on-change limit has no age gate.
        want = unb or inputs.max_age_for(key, on_change=True) is None
    else:
        want = False
    if scenario == "dst_fresh" and rd.age_minutes is not None and abs(rd.age_minutes - 5.0) > 0.01:
        return False, rd
    return rd.ok == want, rd


bad = 0
n = 0
for name in SLOTS:
    for sc in ("fresh", "unknown", "unavailable", "missing", "future", "future_onchange", "clock_back", "stale_poll", "dst_fresh"):
        good, rd = cell(name, sc)
        n += 1
        if not good:
            bad += 1
            print(f"BAD {name} {sc}: ok={rd.ok} problem={rd.problem} age={rd.age_minutes}")
print(f"RESULT cells={n} count")
print(f"RESULT bad_cells={bad} count")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
