"""Lens-2 harness for D17-k3-11 (independent).

Doc promise: docs/automations.md:149 'heatpump_optimizer_input_stale | a required input has not updated within
its limit; once per input' and the notifications blueprint's 'Input gone stale' notification for that event.
Metric: over one episode on ONE real coordinator + ONE real Notifier, where the outdoor sensor's last stamp is
first 20 min AHEAD of the host clock and the clock then runs forward in 30-min reads (sensor never updates)
for 12 h, count (a) input_stale events fired for the outdoor input, (b) of those, how many render the
blueprint's message (Jinja2 with Home Assistant's round semantics: raises on a non-number without default).
A second episode (null) starts with the stamp 1 min old.
Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k3-11.py
"""
import os, sys, asyncio, logging
from datetime import UTC, datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "custom_components", "tests/hastub")]
sys.path.append(os.path.join(HERE, "..", "..", "jlib"))
logging.disable(logging.WARNING)
import jinja2, yaml
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, notifier
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator


class Ld(yaml.SafeLoader):
    pass


Ld.add_constructor("!input", lambda l, n: l.construct_scalar(n))
bp = yaml.load(open("blueprints/automation/notifications.yaml").read(), Loader=Ld)
tpl = next(o["sequence"][0]["data"]["message"] for s in bp["action"] if isinstance(s, dict)
           for o in s.get("choose", []) if o.get("alias") == "Input gone stale")
_S = object()


def ha_round(value, precision=0, method="common", default=_S):
    try:
        return round(float(value), int(precision)) if precision else int(round(float(value)))
    except (TypeError, ValueError):
        if default is _S:
            raise ValueError("no default")
        return default


env = jinja2.Environment(); env.filters["round"] = ha_round
T0 = datetime(2026, 2, 10, 3, 0, tzinfo=UTC)


def episode(stamp_offset):
    hass = FakeHass()
    stamp = T0 + stamp_offset
    hass.states.set("sensor.in", FakeState("20.8", last_updated=T0 - timedelta(minutes=1)))
    hass.states.set("sensor.out", FakeState("-4.0", last_updated=stamp))
    entry = FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.in", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out"})
    c = HeatPumpOptimizerCoordinator(hass, entry)
    fired = []
    hass.bus.async_fire = lambda e, d: fired.append((e, d))
    n = notifier.Notifier(hass, entry.entry_id, lambda coro: coro.close())
    n._baseline = False
    log = []
    for k in range(25):
        now = T0 + timedelta(minutes=30 * k)
        dt_util.freeze(now)
        hass.states.set("sensor.in", FakeState("20.8", last_updated=now - timedelta(minutes=1)))  # indoor keeps fresh
        asyncio.run(c._update_current_state())
        data = c._build_data_dict()
        before = len(fired)
        n.handle(data)
        for e, d in fired[before:]:
            if e == notifier.EVENT_INPUT_STALE and d.get("input") == const.CONF_OUTDOOR_TEMP_ENTITY:
                try:
                    env.from_string(tpl).render(data=d); ok = 1
                except ValueError:
                    ok = 0
                log.append((k * 30, d.get("age_minutes"), d.get("max_age_minutes"), ok))
    dt_util.freeze(None)
    return log


ahead = episode(timedelta(minutes=20))
fresh = episode(timedelta(minutes=-1))
print("# ahead episode events (t_min, age, limit, rendered):", ahead)
print("# fresh-start episode events:", fresh)
print(f"RESULT ahead_events={len(ahead)} ahead_rendered={sum(x[3] for x in ahead)}")
print(f"RESULT fresh_events={len(fresh)} fresh_rendered={sum(x[3] for x in fresh)}")
