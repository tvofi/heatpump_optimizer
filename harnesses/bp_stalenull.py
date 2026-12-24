"""bp_stalenull -- notifications blueprint, Input gone stale: a stale input with no age.

Metric: per arm, 1 if the notifications blueprint's "Input gone stale" message
renders (Home Assistant's round filter, which raises on a non-number without a
default) for the heatpump_optimizer_input_stale event the real Notifier fires
from a real coordinator's input read, else 0 (render error: no notification).
Count key: whether the blueprint's template renders on the event data production fires.
Oracle: blueprint input notify_input_stale -- "When a required sensor has not
updated for longer than its limit." docs/automations.md event table: input_stale
fires "once per input" with age_minutes, max_age_minutes.
Arms: old -- indoor sensor last reported 8 h ago (limit 360 min) (null control: renders);
      ahead -- indoor sensor's last_reported stamp 10 min ahead of the host clock,
      which inputs.py flags "stale" (#775) with age_minutes None.
Command:  PYTHONPATH=tests/hastub python3 <path>/bp_stalenull.py [--perturb]
Expected: baseline RESULT events_ahead=1 rendered_ahead=0 rendered_old=1;
          --perturb (the blueprint's age renders through round(0, default='?'),
          Home Assistant's own default argument) rendered_ahead=1.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit box.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._update_current_state /
  _build_data_dict, heatpump_optimizer.inputs (age gate, details), heatpump_optimizer.notifier:Notifier.handle.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, subprocess, sys, tempfile
from datetime import UTC, datetime, timedelta

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
TMP = tempfile.mkdtemp(prefix="bp_stalenull_")


def _jinja():
    try:
        import jinja2  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target",
                        os.path.join(TMP, "lib"), "jinja2"], check=True)
        sys.path.insert(0, os.path.join(TMP, "lib"))
    import jinja2
    return jinja2


import yaml  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, inputs, notifier  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PERTURB = "--perturb" in sys.argv
NOW = datetime(2026, 1, 15, 6, tzinfo=UTC)


class _L(yaml.SafeLoader):
    pass


_L.add_constructor("!input", lambda l, n: l.construct_scalar(n))
BP = yaml.load(open("blueprints/automation/notifications.yaml").read(), Loader=_L)
MSG = next(o["sequence"][0]["data"]["message"] for st in BP["action"] if "choose" in st
           for o in st["choose"] if o.get("alias") == "Input gone stale")
J = _jinja()


_NO = object()


def _round(value, precision=0, method="common", default=_NO):  # HA's forgiving_round
    try:
        v = round(float(value), int(precision))
        return int(v) if int(precision) == 0 else v
    except (TypeError, ValueError):
        if default is not _NO:
            return default
        raise ValueError(f"round got invalid input {value!r} but no default was specified")


ENV = J.Environment()
ENV.filters["round"] = _round


def arm(stamp):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=stamp))
    hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=NOW - timedelta(minutes=1)))
    entry = FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
                            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"})
    c = HeatPumpOptimizerCoordinator(hass, entry)
    dt_util.freeze(NOW)
    try:
        asyncio.run(c._update_current_state())
        data = c._build_data_dict()
    finally:
        dt_util.freeze(None)
    fired = []
    hass.bus.async_fire = lambda ev, d: fired.append((ev, d))
    n = notifier.Notifier(hass, entry.entry_id, lambda coro: coro.close())
    n.handle(data)
    evs = [d for e, d in fired if e == notifier.EVENT_INPUT_STALE and d.get("input") == const.CONF_INDOOR_TEMP_ENTITY]
    ok = 0
    for d in evs:
        try:
            print("   message:", " ".join(ENV.from_string(MSG).render(data=d).split()))
            ok += 1
        except ValueError as err:
            print("   render error:", err)
    return evs, ok


if PERTURB:
    # The blueprint-side fix: the age renders with a default, as HA's round takes one.
    assert "data.age_minutes | round(0)" in MSG
    MSG = MSG.replace("data.age_minutes | round(0)", "data.age_minutes | round(0, default='?')")
print("arm old (8 h, over the 6 h limit):")
ev_old, ok_old = arm(NOW - timedelta(hours=8))
print("   events:", ev_old)
print("arm ahead (+10 min):")
ev_ahead, ok_ahead = arm(NOW + timedelta(minutes=10))
print("   events:", ev_ahead)
print(f"RESULT events_old={len(ev_old)}")
print(f"RESULT rendered_old={ok_old}")
print(f"RESULT events_ahead={len(ev_ahead)}")
print(f"RESULT rendered_ahead={ok_ahead}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
