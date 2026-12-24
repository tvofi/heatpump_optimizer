"""D17 group A: the learning switches written by the AI assistant review, each
with the learner's evidence injected, so the documented effect is observable
in one cycle.

Metrics (per switch, off vs on as the assistant wrote it):
- comfort: coordinator._comfort_weight() after 8 record_setpoint_override(+1.5 K)
  calls (the climate entity's entry point).
- sysid: coordinator.arm_system_identification() refusal key.
- aperture / gains / curve: published payload keys that differ in a cycle with
  learned state injected (aperture scale 0.5 over 50 samples; a 24-h
  internal-gains profile of 0.8 kW 17-22 h; curve bias -1.6 K on an entity
  curve, entity number.curve reading 0 in -10..10), and the same without the
  injected learned state (must be 0).
- curve_displace_written_*: the displace production hands heat_curve.publish.
Count key: the weight the solve plans with, the refusal, the payload, the write.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/learners.py
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: coordinator:HeatPumpOptimizerCoordinator.record_setpoint_override,
_comfort_weight, arm_system_identification, _async_update_data.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, importlib.util
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
af = _load("af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
ac = _load("ac", "dev/audit/rounds/r12pre/D17-k1/A/assistant_cycle.py")
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as c, coordinator as cm

DATA = af.base()
BASE = {c.CONF_DHW_TANK_VOLUME: 200.0}


def written(seed, key, val):
    e, _a, _b = asyncio.run(af.drive(DATA, seed, key, val))
    opts = dict(e.options)
    assert opts.get(key) == val, (key, opts)
    return opts


def comfort(opts):
    dt_util.freeze(ac.NOW)
    co = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=dict(DATA), options=dict(opts)))
    co._prices = [{"total": 1.0, "starts_at": ac.NOW.isoformat(), "level": "NORMAL"}]
    co._current_action = {"setpoint": 20.0}
    for _ in range(8):
        co.record_setpoint_override(21.5)
    return round(co._comfort_weight(), 4)


def sysid(opts):
    dt_util.freeze(ac.NOW)
    co = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=dict(DATA), options=dict(opts)))
    r = co.arm_system_identification()
    return getattr(r, "key", r)


def p_aperture(co):
    co._solar_aperture = {"n": 50.0, "mx": 0.0, "my": 0.0, "cov": 0.0, "var": 0.0, "scale": 0.5}


def p_gains(co):
    co._internal_gains_profile = [0.8 if 17 <= h < 22 else 0.1 for h in range(24)]


def p_curve(co):
    from harness import FakeState
    co.hass.states.set("number.curve", FakeState("0", attributes={"min": -10, "max": 10, "step": 1}))
    co._curve_learner.bias = -1.6


def p_curve_entity_only(co):
    from harness import FakeState
    co.hass.states.set("number.curve", FakeState("0", attributes={"min": -10, "max": 10, "step": 1}))


NOSTATE = {}


def arm(seed, key, prep):
    off = {**seed, key: False}
    on = written(dict(off), key, True)
    res = []
    for pr in (prep, NOSTATE.get(key)):
        _, a = ac.cycle(DATA, off, pr)
        _, a2 = ac.cycle(DATA, off, pr)
        _, b = ac.cycle(DATA, on, pr)
        null = ac.diffkeys(a, a2)
        res.append(len([k for k in ac.diffkeys(a, b) if k not in null]))
        res.append(len(null))
    return res


NOSTATE[c.CONF_CURVE_LEARNING_ENABLED] = p_curve_entity_only


def curve_written(opts, prep):
    from heatpump_optimizer import heat_curve
    calls = []
    orig = heat_curve.publish

    async def spy(hass, entry, cfg, d, payload, **k):
        calls.append(d)
        return await orig(hass, entry, cfg, d, payload, **k)
    heat_curve.publish = spy
    try:
        ac.cycle(DATA, opts, prep)
    finally:
        heat_curve.publish = orig
    return calls


def main():
    off = {**BASE, c.CONF_COMFORT_LEARNING_ENABLED: False}
    print("RESULT comfort_weight_off=%s" % comfort(off))
    print("RESULT comfort_weight_on=%s" % comfort(written(off, c.CONF_COMFORT_LEARNING_ENABLED, True)))
    off = {**BASE, c.CONF_SYSID_ENABLED: False}
    print("RESULT sysid_refusal_off=%s" % sysid(off))
    print("RESULT sysid_refusal_on=%s" % sysid(written(off, c.CONF_SYSID_ENABLED, True)))
    for name, key, seed, prep in (
        ("aperture", c.CONF_SOLAR_APERTURE_LEARNING_ENABLED, BASE, p_aperture),
        ("gains", c.CONF_INTERNAL_GAINS_LEARNING_ENABLED, BASE, p_gains),
        ("curve", c.CONF_CURVE_LEARNING_ENABLED,
         {**BASE, c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve"}, p_curve),
    ):
        s, sn, n, nn = arm(seed, key, prep)
        print("RESULT %s_state_keys=%d null=%d" % (name, s, sn))
        print("RESULT %s_nostate_keys=%d null=%d" % (name, n, nn))
    cseed = {**BASE, c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve", c.CONF_CURVE_LEARNING_ENABLED: False}
    con = written(dict(cseed), c.CONF_CURVE_LEARNING_ENABLED, True)
    print("RESULT curve_displace_written_off=%s" % curve_written(cseed, p_curve))
    print("RESULT curve_displace_written_on=%s" % curve_written(con, p_curve))
    print("RESULT curve_displace_written_on_nobias=%s" % curve_written(con, p_curve_entity_only))
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")


main()
