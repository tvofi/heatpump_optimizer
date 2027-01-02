"""Two words of one class in a row at the pump's duty slot between two reads: every word is heard, is the interval still a gap?

cwd: a tree. The group's own rig (fixer_harness.py beside this file), N half hours, a duty sensor that says "heating" at every read. In
every THIRD half hour (or every one) it speaks the arm's words on the arm's minutes. Draw and heat stay the rig's own means: the true
scale is 1, every interval is space heat alone.
METRIC: folds of the house loss, folds of the metered COP, what the meter says of the interval. NULL CONTROL: the sensor never changes.
usage: twowords.py [N] [every]
"""
import os
import sys
import types
from collections import Counter
from datetime import timedelta

sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import fixer_harness as fh  # noqa: E402
from harness import FakeState  # noqa: E402
from homeassistant.util import dt as dt_mod  # noqa: E402

from heatpump_optimizer import heat_energy as he  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
EVERY = int(sys.argv[2]) if len(sys.argv) > 2 else 3
METER = {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}
ARMS = {
    "never changes (control)": [],
    "defrost, then heating": [(8, "defrost"), (14, "heating")],
    "idle, then heating": [(8, "idle"), (20, "heating")],
    "defrost, idle, heating": [(8, "defrost"), (14, "idle"), (20, "heating")],
    "idle, defrost, heating": [(8, "idle"), (14, "defrost"), (20, "heating")],
    "idle, standby, heating": [(8, "idle"), (14, "standby"), (20, "heating")],
    "space heating, heating": [(8, "space heating"), (14, "heating")],
    "unavailable, heating": [(8, "unavailable"), (9, "heating")],
}


class Rig(fh.Rig):
    word, since = "heating", fh.START - timedelta(hours=3)

    def put(self, at):
        super().put(at)
        state = FakeState(self.word, last_updated=at)
        state.last_changed = self.since
        self.co.hass.states.set("sensor.duty", state)

    def say(self, text, at):
        was = self.co.hass.states.get("sensor.duty")
        self.word, self.since = text, at
        dt_mod.freeze(at)
        self.put(at)
        event = types.SimpleNamespace(data={"entity_id": "sensor.duty", "old_state": was, "new_state": self.co.hass.states.get("sensor.duty")})
        for entities, action in list(getattr(self.co.hass, "state_listeners", ())):
            if "sensor.duty" in entities:
                action(event)


def one(house, arm):
    rig, by = Rig(**{**house, "heat_pump_duty_entity": "sensor.duty"}), Counter()
    for i in range(N):
        rig.cycle()
        a = he.meter_of(rig.co).attribution(rig.co._commanded_split())
        by[getattr(a, "by", "seen" if a.observed else "plan")] += 1
        if i % EVERY == 1 % EVERY:
            for minute, text in ARMS[arm]:
                rig.say(text, rig.t + timedelta(minutes=minute))
        rig.interval(None)
    rig.cycle()
    return f"{fh.shown(rig.co._learned)}; intervals {dict(sorted(by.items()))}"


if __name__ == "__main__":
    for name, house in (("one zone", {}), ("heat meter", METER)):
        for arm in ARMS:
            print(f"{name:10} {arm:24}: {one(house, arm)}", flush=True)
