"""D17-k1 B8: the shortest heating and hot-water legs under Pump duty control =
Control, over 8 h of a real coordinator with a minute step tick.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b8_mode_legs.py
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox. ~1.5 min.

Oracle (strings.json options.step.entities_pump.data_description.
mode_leg_heat_min_minutes "The pump stays in heating at least this long between
two hot-water runs"; mode_leg_dhw_min_minutes "A hot-water run is at least this
long"; "0 turns this off").
Walk: a real coordinator (_cycle.py), _async_update_data every 30 min and
pump_arbiter.apply every minute between, clock frozen per minute; the mode
select acknowledges each select_option (its state follows the write).
Metrics, from the select_option writes production sends:
  min_heat_between_<h>_<d> = shortest Heating stretch between two hot-water writes, min
  min_dhw_<h>_<d>          = shortest hot-water stretch, min
Arms (heat_min, dhw_min) = (10, 10) -> both >= 10; null control (0, 0) -> shorter
legs appear. The arbiter's InputReader fallback clock is pointed at the frozen
clock (see b4_pump_survey.py's note).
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
OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]


def run(hmin, dmin, hours=8):
    st = {"select.m": FakeState("Heating + DHW", attributes={"options": OPTS}),
          "number.dhw": FakeState("48", attributes={"min": 30, "max": 65}),
          "number.flow": FakeState("40", attributes={"min": 20, "max": 60}),
          "switch.hp": FakeState("on"), "sensor.tank": "40.0"}
    cfg = {"pump_duty_mode": "control", "heat_pump_mode_entity": "select.m", "dhw_setpoint_entity": "number.dhw",
           "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "heat_pump_switch_entity": "switch.hp",
           "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank", "mode_leg_heat_min_minutes": hmin,
           "mode_leg_dhw_min_minutes": dmin, "dhw_windows": "06:00-08:00, 12:00-22:00"}
    h, c = build(cfg, st)
    log = []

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
                else:
                    await pa.apply(c, now)
            finally:
                dtu.freeze(None)
    asyncio.run(go())
    segs = [(a, (t1 - t0).total_seconds() / 60) for (t0, a), (t1, _b) in zip(log, log[1:])]
    heat = [d for i, (a, d) in enumerate(segs) if a == "Heating" and 0 < i < len(segs) - 1
            and segs[i - 1][0].startswith("DHW") and segs[i + 1][0].startswith("DHW")]
    dhw = [d for a, d in segs if a.startswith("DHW")]
    return len(log), (min(heat) if heat else None), (min(dhw) if dhw else None)


for hm, dm in ((10, 10), (0, 0)):
    n, heat, dhw = run(hm, dm)
    print(f"# legs ({hm}, {dm}): {n} mode writes")
    print(f"RESULT min_heat_between_{hm}_{dm}={heat}")
    print(f"RESULT min_dhw_{hm}_{dm}={dhw}")
tail()
