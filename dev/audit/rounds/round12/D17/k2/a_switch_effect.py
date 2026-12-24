"""D17 k2 slice A: user_sensors.heat_pump_switch_entity -- "A switch used to turn the heat pump
off during expensive hours" (strings.json config.step.user_sensors.data_description).

Metric: service calls the coordinator's _apply_action issues to the configured switch when the
  live action says heat_pump_on False (an expensive step) and True; null control: no switch
  configured -> 0 calls. Keyed on hass.services.calls (the write that happens).
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_switch_effect.py
Expected: RESULT off_calls_turn_off=1, on_calls_turn_on=1, unset_calls=0, fault15_turn_off=0,
  fault5_turn_off=1, mode_entity_writes=0 (tolerance 0)
Perturb: --perturb makes the coordinator's EntryConfig report no switch (heat_pump_switch_entity
  None via mock.patch on pump_arbiter.write_supply no-op) -> off_calls_turn_off=0.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox. Counts only.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, tempfile, itertools
from datetime import timedelta
from unittest import mock
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp()
from harness import FakeHass, FakeEntry, FakeState  # noqa
from homeassistant.util import dt as dt_util  # noqa
from heatpump_optimizer import const as c, pump_arbiter  # noqa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa
_IDS = itertools.count()


def run(cfg, on, sw_state, fault_age_min=None, mode_entity=False):
    hass = FakeHass()
    if fault_age_min is not None:
        hass.states.set("binary_sensor.fault", FakeState("on", last_updated=dt_util.utcnow() - timedelta(minutes=fault_age_min)))
        cfg = {**cfg, c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.fault"}
    if mode_entity:
        hass.states.set("select.mode", FakeState("Heating + DHW", attributes={"options": ["Cooling", "Heating", "Hot water", "Heating + DHW"]}))
        cfg = {**cfg, c.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"}
    hass.states.set("sensor.in", FakeState("21.0"))
    hass.states.set("sensor.out", FakeState("8.0"))  # above the frost-hold threshold (frost_hold.py)
    hass.states.set("switch.hp", FakeState(sw_state, last_updated=dt_util.utcnow() - timedelta(hours=2)))
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data={c.CONF_INDOOR_TEMP_ENTITY: "sensor.in", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", **cfg}, entry_id=f"a_sw_{next(_IDS)}"))
    asyncio.run(co._update_current_state())
    co._mode = c.MODE_AUTO
    co._plan_is_stale = lambda: False
    co._current_action = {"heat_pump_on": on, "power": 2.0 if on else 0.0, "mode": "heat" if on else "off"}
    asyncio.run(co._apply_action())
    if mode_entity:
        return [x for x in hass.services.calls if "select.mode" in str(x)]
    return [x for x in hass.services.calls if "switch.hp" in str(x)]


def main():
    sw = {c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}
    off = run(sw, False, "on")
    on = run(sw, True, "off")
    none = run({}, False, "on")
    print("calls off:", off, "on:", on, "unset:", none)
    print("RESULT off_calls_turn_off=%d count" % sum(1 for x in off if "turn_off" in str(x)))
    print("RESULT on_calls_turn_on=%d count" % sum(1 for x in on if "turn_on" in str(x)))
    print("RESULT unset_calls=%d count" % len(none))
    # Fault hold (default on): a fault on for 15 min suspends the OFF; one on for 5 min does not.
    f15 = run(sw, False, "on", fault_age_min=15)
    f5 = run(sw, False, "on", fault_age_min=5)
    print("RESULT fault15_turn_off=%d count" % sum(1 for x in f15 if "turn_off" in str(x)))
    print("RESULT fault5_turn_off=%d count" % sum(1 for x in f5 if "turn_off" in str(x)))
    # Mode entity: "Read only, unless Pump duty control is set to Control" (default not Control).
    m_off = run(sw, False, "on", mode_entity=True)
    m_on = run(sw, True, "off", mode_entity=True)
    print("RESULT mode_entity_writes=%d count" % (len(m_off) + len(m_on)))


if "--perturb" in sys.argv:
    async def _noop(*a, **k):
        return None
    pump_arbiter.write_supply = _noop
t0p, t0t = time.process_time(), time.thread_time()
main()
print("RESULT thread_factor=%.3f" % ((time.process_time() - t0p) / max(1e-9, time.thread_time() - t0t)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
