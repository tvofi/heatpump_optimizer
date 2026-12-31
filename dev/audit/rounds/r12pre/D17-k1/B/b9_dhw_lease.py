"""D17-k1 B9: under Pump duty control = Control, a hot-water-only stretch that the
plan books as "both" steps (a hot-water share long enough to take the whole step)
runs past the documented 90-minute cap while the room is below its planned
temperature.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b9_dhw_lease.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox. ~1.5 min.

Oracle (strings.json options.step.entities_pump.data_description.pump_duty_mode:
"A hot-water-only stretch is capped at 90 minutes (30 below -10 °C outdoors),
unless the room is already at its planned temperature"; the same text says a
step planning both serves "hot water only for the hot-water share of the step
and then heating, a share under 5 minutes going to the other duty"): while the
room reads below the plan, the pump is never held in the hot-water-only mode
for more than 90 min at -3 °C outdoors.
Walk: a real coordinator (_cycle.py): 300 L tank at 15 °C, hot water window
14:00-15:00, room 19.0 °C, outdoor -3 °C; _async_update_data every 30 min,
pump_arbiter.apply every minute between, the mode select acknowledging each write.
Metrics (key: the select_option writes production sends):
  max_dhw_only_min   = longest stretch the select is held in "DHW (Hot Water)", min
  room_below_plan    = 1 when pump_arbiter._below_plan reads the room under the plan
                       91 min after the first hot-water-only write
  planned_both_steps = plan steps 0-5 at the first solve that carry both duties
--perturb: in memory, the lease (pump_arbiter._leased) is applied to the duty the
pass serves (after pump_arbiter._served splits a both step) instead of only to the
plan step's duty: max_dhw_only_min must fall to about 90.
Null control (printed): the same walk with the room at 23 °C, above the plan, where
the text says no cap applies: the stretch is long in both readings.
The arbiter's InputReader fallback clock is pointed at the frozen clock (see
b4_pump_survey.py's note).
"""
import asyncio
import sys
from datetime import timedelta

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import tail  # noqa: E402
from _cycle import NOW, FakeState, build  # noqa: E402

from heatpump_optimizer import inputs as _inp  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402

_inp.InputReader._utcnow = lambda self: self._now() if callable(self._now) else dtu.utcnow()
if "--perturb" in sys.argv:
    import types
    _orig_served = pa._served
    _since = {}

    def _served_leased(coord, inp, duty, now):
        """pump_arbiter._leased's rule, on its own timer, over the served duty."""
        served = _orig_served(coord, inp, duty, now)
        shadow = types.SimpleNamespace(dhw_since=_since.get(id(coord)))
        out = pa._leased(inp, shadow, served, now)
        _since[id(coord)] = shadow.dhw_since
        return out
    pa._served = _served_leased
OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]


def run(indoor, hours=5):
    st = {"select.m": FakeState("Heating", attributes={"options": OPTS}),
          "number.dhw": FakeState("48", attributes={"min": 30, "max": 65}),
          "number.flow": FakeState("40", attributes={"min": 20, "max": 60}),
          "switch.hp": FakeState("on"), "sensor.tank": "15.0"}
    cfg = {"pump_duty_mode": "control", "heat_pump_mode_entity": "select.m", "dhw_setpoint_entity": "number.dhw",
           "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "heat_pump_switch_entity": "switch.hp",
           "dhw_tank_volume": 300.0, "dhw_temp_entity": "sensor.tank", "dhw_windows": "14:00-15:00",
           "dhw_setpoint": 60.0, "dhw_min_temperature": 50.0}
    h, c = build(cfg, st, t_out=-3.0)
    h.states.set("sensor.indoor", FakeState(indoor))
    log, first, below = [], [], {}

    async def echo(call):
        h.states.set(call.data["entity_id"], FakeState(call.data["option"], attributes={"options": OPTS},
                                                       last_updated=dtu.utcnow()))
        log.append((dtu.utcnow(), call.data["option"]))
    h.services.async_register("select", "select_option", echo)

    async def go():
        for m in range(hours * 60):
            now = NOW + timedelta(minutes=m)
            dtu.freeze(now)
            try:
                if m % 30 == 0:
                    await c._async_update_data()
                    if not first:
                        r = c._optimization_result
                        first.extend(int(a > 0.05 and b > 0.05) for a, b in zip(r.power_schedule[:6], r.dhw_power_schedule[:6]))
                else:
                    await pa.apply(c, now)
                starts = [t for t, a in log if a == "DHW (Hot Water)"]
                if starts and now - starts[0] == timedelta(minutes=91):
                    inp = c.arbiter_inputs()
                    below["v"] = int(pa._below_plan(inp, inp.plan, now))
                    below["planned"] = pa._planned_room(inp.plan, now)
                    below["room"] = inp.room_c()
            finally:
                dtu.freeze(None)
    asyncio.run(go())
    end = NOW + timedelta(hours=hours)
    segs = [(a, (t1 - t0).total_seconds() / 60) for (t0, a), (t1, _b) in zip(log, log[1:] + [(end, None)])]
    longest = max([d for a, d in segs if a == "DHW (Hot Water)"] or [0.0])
    print(f"# at minute 91: room {below.get('room')} planned {below.get('planned')}")
    return longest, below.get("v"), sum(first), [(str(t)[11:16], a) for t, a in log]


longest, below, both, writes = run("16.0")
print(f"# mode writes: {writes}")
print(f"RESULT planned_both_steps={both}")
print(f"RESULT room_below_plan={below}")
print(f"RESULT max_dhw_only_min={longest}")
warm, _, _, wwrites = run("23.0")
print(f"# null control, room 23.0: longest hot-water-only stretch {warm} min; writes {wwrites}")
tail()
