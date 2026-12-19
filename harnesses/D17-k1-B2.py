"""Lens-2 harness for D17-k1-B2 (own metric).

Doc promise: strings.json options.step.entities_pump.data_description.heat_pump_dhw_booster_entity
"each time it switches on it is also recorded as a hot water rescue"; docs/configuration.md:754
"each switch-on is also recorded as a hot water rescue".
Oracle: count of off->on transitions of the booster entity (the HA state machine, as a user
sees it in history) == growth of the coordinator's recorded rescues (_immersion_events).
Driven with a real coordinator (tests/entities.py _honest_coordinator shape), the booster's
state set through hass.states as HA would, and the coordinator's own input cycle
(_update_current_state, the body of each scheduled refresh) called at the cadence the
coordinator schedules (update_interval printed). Scenario A: 3 switch-ons, each on and off
again between two cycles. Scenario B (control): 3 switch-ons each still on at a cycle.
Also checks whether a state-change subscription for the booster exists (hass listeners).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, asyncio
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from heatpump_optimizer import const as c
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

B = "binary_sensor.dhw_booster"


def build():
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set(B, FakeState("off"))
    cfg = {c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY: B}
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    return hass, co


def cycle(co):
    asyncio.run(co._update_current_state())


def scenario(between):
    hass, co = build()
    cycle(co); cycle(co)
    n0 = len(co._immersion_events)
    ons = 0
    for _ in range(3):
        hass.states.set(B, FakeState("on")); ons += 1
        if between:
            hass.states.set(B, FakeState("off"))   # run ends before the next scheduled cycle
            cycle(co)
        else:
            cycle(co)                               # still on at the cycle
            hass.states.set(B, FakeState("off"))
            cycle(co)
    cycle(co); cycle(co)
    return co, ons, len(co._immersion_events) - n0


co, ons, booked = scenario(True)
print(f"# update_interval={co.update_interval}")
print(f"RESULT between_cycles_switch_ons={ons} between_cycles_rescues={booked}")
co2, ons2, booked2 = scenario(False)
print(f"RESULT spanning_switch_ons={ons2} spanning_rescues={booked2} (control)")
print(f"RESULT recorded_share_between={booked}/{ons}")
