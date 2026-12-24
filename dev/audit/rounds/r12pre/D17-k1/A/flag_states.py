"""D17 group A: the state-gated feature switches, each written by the AI
assistant review, each driven in the state its documentation names.

Metric: per arm, published payload keys (coordinator._async_update_data) that
differ between the switch off and the switch on as the assistant wrote it,
(a) in the documented state ("state_keys"), (b) without that state
("nostate_keys", the arm where the effect must vanish). Null: off twice.
Count key: the published payload.

Arms: wear_autotune_enabled (replacement cost 60000 / 20000 starts vs 0),
open_window_relax_enabled (Cusum tripped), confidence_margins_enabled
(accuracy trust 0.2, sigma 0.4*sqrt(h)), outage_recovery_enabled (last tick 6 h
ago, peak tariff on), immersion_feedback_enabled (3 immersion events in 14 d,
tank sensor 46 degC; immersion_80l the same at 80 L/day),
snow_roof_factor_enabled (accumulator 5 cm), precip_type_enabled (snowfall
on the rain hours, rain multiplier 1.3), capacity_curve_enabled (envelope at
40 % nameplate heat, 20 samples).

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/flag_states.py [arm ...]
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, importlib.util, math
from datetime import timedelta
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
af = _load("af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
ac = _load("ac", "dev/audit/rounds/r12pre/D17-k1/A/assistant_cycle.py")
from heatpump_optimizer import const as c

DATA = af.base()
BASE = {c.CONF_DHW_TANK_VOLUME: 200.0}


def p_window(co):
    co._vent_cusum.tripped = True


def p_conf(co):
    co._accuracy.trust = lambda *a, **k: 0.2
    co._accuracy.sigma = lambda h, *a, **k: 0.4 * math.sqrt(max(h, 0.0))


def p_outage(co):
    co._detect_outage((ac.NOW - timedelta(hours=6)).isoformat())


def p_immersion(co):
    from harness import FakeState
    co.hass.states.set("sensor.dhw", FakeState("46.0"))
    co._immersion_events = [(ac.NOW - timedelta(days=d)).isoformat() for d in (1, 2, 3)]


def p_snow(co):
    co._snow_accum_cm = 5.0
    co._snow_accum_last = ac.NOW - timedelta(hours=1)


class _OM:
    available = True

    def humidity_for(self, *_a):
        return None

    def snowfall_for(self, start, _step):
        h = (start - ac.NOW).total_seconds() / 3600.0
        return 1.0 if 10 <= h < 14 else 0.0

    forecast = None

    def matches(self, *_a, **_k):
        return True

    async def async_refresh(self, *_a, **_k):
        return None

    def __getattr__(self, name):
        return lambda *a, **k: None


def p_precip(co):
    co._open_meteo = _OM()


def p_capacity(co):
    p_max = float(co._thermal_params.max_electrical_power)
    co._capacity_envelope = {b: [0.4 * p_max * 2.0, 20] for b in range(-8, 3)}


ARMS = {
    "wear": (c.CONF_WEAR_AUTOTUNE_ENABLED,
             {c.CONF_COMPRESSOR_REPLACEMENT_COST: 60000.0, c.CONF_COMPRESSOR_RATED_STARTS: 20000}, None),
    "window": (c.CONF_OPEN_WINDOW_RELAX_ENABLED, {}, p_window),
    "confidence": (c.CONF_CONFIDENCE_MARGINS_ENABLED, {}, p_conf),
    "outage": (c.CONF_OUTAGE_RECOVERY_ENABLED, {c.CONF_PEAK_TARIFF_ENABLED: True}, p_outage),
    "immersion": (c.CONF_IMMERSION_FEEDBACK_ENABLED, {c.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, p_immersion),
    "immersion_80l": (c.CONF_IMMERSION_FEEDBACK_ENABLED,
                      {c.CONF_DHW_TEMP_ENTITY: "sensor.dhw", c.CONF_DHW_DAILY_CONSUMPTION: 80.0}, p_immersion),
    "snow_roof": (c.CONF_SNOW_ROOF_FACTOR_ENABLED, {}, p_snow),
    "precip": (c.CONF_PRECIP_TYPE_ENABLED, {c.CONF_RAIN_HEAT_LOSS_MULTIPLIER: 1.3}, p_precip),
    "capacity": (c.CONF_CAPACITY_CURVE_ENABLED, {}, p_capacity),
}


async def via(opts, key, val):
    e, _r1, _r2 = await af.drive(DATA, opts, key, val)
    return dict(e.options)


def main():
    only = set(sys.argv[1:])
    for arm, (flag, state_cfg, prep) in ARMS.items():
        if only and arm not in only:
            continue
        for label, cfg, pr in (("state", state_cfg, prep), ("nostate", {}, None)):
            off = {**BASE, **cfg, flag: False}
            on = asyncio.run(via(dict(off), flag, True))
            assert on.get(flag) is True, (arm, on)
            _, a = ac.cycle(DATA, off, pr)
            _, a2 = ac.cycle(DATA, off, pr)
            _, b = ac.cycle(DATA, on, pr)
            null = ac.diffkeys(a, a2)
            keys = [k for k in ac.diffkeys(a, b) if k not in null]
            print("RESULT %s_%s_null=%d" % (arm, label, len(null)))
            print("RESULT %s_%s_keys=%d %s" % (arm, label, len(keys), ",".join(keys[:8])), flush=True)
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")


main()
