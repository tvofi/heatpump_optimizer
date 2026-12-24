"""D17 k2 slice A: each user_sensors picker, configured as the setup step stores it, changes
what the coordinator reads/does as strings.json config.step.user_sensors.data_description says.

Metric: per field, 1 if the documented observable carries the configured entity's reading
  (and moves when the reading moves) and does NOT with the field unset (null control); the
  count of fields failing is RESULT failing_fields. Keyed on the coordinator's own published
  state (_current_state / _pump_signals / _learning_frozen / service calls), not on inputs.
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_sensor_effects.py
Expected: RESULT failing_fields=0 (tolerance 0)
Perturb: --perturb swaps inputs.InputReader.read so CONF_OUTDOOR_TEMP_ENTITY reads unavailable;
  the outdoor row must fail (failing_fields=1).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox. Counts only.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, tempfile
from unittest import mock
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp()
from harness import FakeHass, FakeEntry, FakeState  # noqa
from homeassistant.util import dt as dt_util  # noqa
from heatpump_optimizer import const as c, inputs  # noqa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa

ROWS = []
FED = []
_orig_buf = HeatPumpOptimizerCoordinator._async_learn_buffer_cooling
async def _buf(self, v):
    FED.append(v)
    return await _orig_buf(self, v)
HeatPumpOptimizerCoordinator._async_learn_buffer_cooling = _buf
import itertools
_IDS = itertools.count()


def coord(cfg, states):
    hass = FakeHass()
    hass.states.set("sensor.indoor_fixed", FakeState("21.0"))
    for k, v in states.items():
        hass.states.set(k, v)
    # a fresh entry id per coordinator: the stub's Store is one in-memory disk, and a
    # shared id would restore the previous arm's kept slab estimate (slab_keep).
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"a_se_{next(_IDS)}"))
    asyncio.run(co._update_current_state())
    return co


def st(co):
    return co._ctx._current_state


def row(name, on_a, on_b, off, ok_fn):
    ok = ok_fn(on_a, on_b, off)
    ROWS.append((name, ok))
    print(f"RESULT {name}_ok={int(ok)} bool  # set_a={on_a!r} set_b={on_b!r} unset={off!r}")


def num(field, ent, attr_fn, a, b, base=None, extra=None):
    base = dict(base or {})
    extra = dict(extra or {})
    ca = coord({**base, field: ent, **extra}, {ent: FakeState(str(a))})
    cb = coord({**base, field: ent, **extra}, {ent: FakeState(str(b))})
    cn = coord({**base, **extra}, {ent: FakeState(str(a))})
    return attr_fn(ca), attr_fn(cb), attr_fn(cn)


def main():
    I = {c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor_fixed"}
    row("indoor_temp_entity", *num(c.CONF_INDOOR_TEMP_ENTITY, "sensor.in", lambda co: st(co).room_temperature, 22.7, 19.1),
        lambda a, b, n: a == 22.7 and b == 19.1 and n != 22.7)
    row("outdoor_temp_entity", *num(c.CONF_OUTDOOR_TEMP_ENTITY, "sensor.out", lambda co: st(co).outdoor_temperature, -7.3, 4.4, I),
        lambda a, b, n: a == -7.3 and b == 4.4 and n != -7.3)
    row("solar_radiation_entity", *num(c.CONF_SOLAR_RADIATION_ENTITY, "sensor.rad", lambda co: st(co).solar_radiation, 345.0, 12.0, I),
        lambda a, b, n: a == 345.0 and b == 12.0 and n != 345.0)
    row("dhw_temp_entity", *num(c.CONF_DHW_TEMP_ENTITY, "sensor.dhw", lambda co: (st(co).dhw_temperature, co._dhw_probe_temperature()), 47.5, 52.5, I, {c.CONF_DHW_TANK_VOLUME: 180.0}),
        lambda a, b, n: a == (47.5, 47.5) and b == (52.5, 52.5) and n[1] is None)
    row("buffer_tank_temp_entity", *num(c.CONF_BUFFER_TANK_TEMP_ENTITY, "sensor.buf", lambda co: st(co).buffer_tank_temperature, 33.5, 44.5, I, {c.CONF_BUFFER_TANK_VOLUME: 300.0}),
        lambda a, b, n: a == 33.5 and b == 44.5 and n != 33.5)
    two = {**I, c.CONF_TWO_ZONE_ENABLED: True} if hasattr(c, "CONF_TWO_ZONE_ENABLED") else I
    row("lower_floor_temp_entity", *num(c.CONF_LOWER_FLOOR_TEMP_ENTITY, "sensor.low", lambda co: st(co).lower_floor_temperature, 18.25, 23.25, two),
        lambda a, b, n: a == 18.25 and b == 23.25 and n == 21.0)
    # floor return: within 12 K seeds (published floor_return_temperature + slab moves); >12 K is ignored + repair
    fr = lambda co: (co._floor_return_temp, round(st(co).slab_temperature, 3))
    a, b, n = num(c.CONF_FLOOR_RETURN_TEMP_ENTITY, "sensor.fr", fr, 25.0, 28.0, I)
    row("floor_return_temp_entity", a, b, n, lambda a, b, n: a[0] == 25.0 and b[0] == 28.0 and a[1] != b[1] and n[0] is None)
    hi = coord({**I, c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fr"}, {"sensor.fr": FakeState("40.0")})
    lo = coord({**I, c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fr"}, {"sensor.fr": FakeState("25.0")})
    nofr = coord(I, {})
    row("floor_return_above_12K_ignored", round(st(hi).slab_temperature, 3), round(st(lo).slab_temperature, 3), round(st(nofr).slab_temperature, 3),
        lambda h, l, n: h == n and l != n)
    # mode / defrost / online / fault: the pump-signal read
    def sig(field, ent, val_a, val_b, fn, base=I, attrs=None):
        ca = coord({**base, field: ent}, {ent: FakeState(val_a, attributes=attrs)})
        cb = coord({**base, field: ent}, {ent: FakeState(val_b, attributes=attrs)})
        cn = coord(base, {ent: FakeState(val_a, attributes=attrs)})
        return fn(ca), fn(cb), fn(cn)
    mode = lambda co: (bool(co._pump_signals.mode.space_heat), bool(co._pump_signals.mode.dhw), bool(co._pump_signals.mode.cooling))
    row("heat_pump_mode_entity", *sig(c.CONF_HEAT_PUMP_MODE_ENTITY, "select.mode", "Cooling", "Heating", mode,
                                       attrs={"options": ["Cooling", "Heating", "Hot water", "Heating + DHW"]}),
        lambda a, b, n: a[0] is False and b[0] is True and n[0] is True)
    dfr = lambda co: bool(co._pump_signals.defrosting)
    row("heat_pump_defrost_entity", *sig(c.CONF_HEAT_PUMP_DEFROST_ENTITY, "binary_sensor.defrost", "on", "off", dfr),
        lambda a, b, n: a is True and b is False and n is False)
    frz = lambda co: co._learning_frozen(c.CONF_INDOOR_TEMP_ENTITY)
    row("heat_pump_fault_entity", *sig(c.CONF_HEAT_PUMP_FAULT_ENTITY, "binary_sensor.fault", "on", "off", frz),
        lambda a, b, n: a is not None and b is None and n is None)
    row("heat_pump_online_entity", *sig(c.CONF_HEAT_PUMP_ONLINE_ENTITY, "binary_sensor.online", "off", "on", frz),
        lambda a, b, n: a is not None and b is None and n is None)
    # dhw: "lets a manual hot water boost reset the anti-legionella timer" -- a tank reading at
    # disinfection temperature (however reached) stamps the legionella record; none without a probe.
    leg = lambda co: co._legionella.last_cycle is not None
    row("dhw_temp_resets_legionella", *num(c.CONF_DHW_TEMP_ENTITY, "sensor.dhw", leg, 66.0, 40.0, I, {c.CONF_DHW_TANK_VOLUME: 180.0}),
        lambda a, b, n: a is True and b is False and n is False)
    # buffer: "learns how fast the buffer tank loses heat" -- the buffer-cooling learner is fed.
    FED.clear()
    a = (coord({**I, c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf", c.CONF_BUFFER_TANK_VOLUME: 300.0}, {"sensor.buf": FakeState("41.0")}), len(FED))[1]
    n = (coord({**I, c.CONF_BUFFER_TANK_VOLUME: 300.0}, {"sensor.buf": FakeState("41.0")}), len(FED))[1] - a
    row("buffer_tank_feeds_learner", a, a, n, lambda a, b, n: a >= 1 and n == 0)
    print("RESULT failing_fields=%d count" % sum(1 for _, ok in ROWS if not ok))
    print("failing:", [n for n, ok in ROWS if not ok])


_orig_read = inputs.InputReader.read
if "--perturb" in sys.argv:
    def _read(self, key, *a, **k):
        r = _orig_read(self, key, *a, **k)
        if key == c.CONF_OUTDOOR_TEMP_ENTITY:
            return _orig_read(self, "__nope__", *a, **k)
        return r
    inputs.InputReader.read = _read
t0p, t0t = time.process_time(), time.thread_time()
main()
print("RESULT thread_factor=%.3f" % ((time.process_time() - t0p) / max(1e-9, time.thread_time() - t0t)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
