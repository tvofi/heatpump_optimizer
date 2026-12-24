"""D17-k1 B3: a hot water tank booster run that starts and ends between two
coordinator cycles books no hot water rescue.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b3_booster_runs.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.

Oracle (strings.json options.step.entities_pump.data_description.
heat_pump_dhw_booster_entity "each time it switches on it is also recorded as
a hot water rescue"; docs/configuration.md "each switch-on is also recorded as
a hot water rescue"): N booster switch-ons book N rescue events.

Metric: rescues_booked = growth of HeatPumpOptimizerCoordinator._immersion_events
(the list _immersion_dhw_margin reads) over the run, keyed on what production
appended, with NO power entity configured so the meter-driven latch cannot
book any. The cycles are driven at the coordinator's own update_interval
(optimization_interval, default 30 min), each a real _async_update_data.
Scenario: booster off at cycle 0; three runs of 12 min each, each starting
5 min after a cycle and ending before the next; one cycle after each run.
switch_ons=3 by construction.
Control arm (printed as spanning_rescues): one run that is still on at the next
cycle books 1, so the booking path itself works.
--perturb: optimization_interval=5 (a config change; cycles every 5 min) ->
the same three runs are sampled on and rescues_booked moves 0 -> 3.
"""
import sys
from datetime import timedelta

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import tail  # noqa: E402
from _cycle import NOW, FakeState, build, cycles  # noqa: E402

PERTURB = "--perturb" in sys.argv
BOOSTER = "binary_sensor.tank_booster"
CFG = {"dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank",
       "heat_pump_dhw_booster_entity": BOOSTER, "immersion_feedback_enabled": True}
if PERTURB:
    CFG["optimization_interval"] = 5


def state(value, at):
    return FakeState(value, last_updated=at)


def run(spans):
    """spans: list of (on_minute, off_minute or None) relative to NOW."""
    hass, coord = build(CFG, {"sensor.tank": "50.0", BOOSTER: state("off", NOW - timedelta(hours=1))})
    step = coord.update_interval
    horizon = timedelta(minutes=110)
    events = [(on, "on") for on, _ in spans] + [(off, "off") for _, off in spans if off is not None]
    events.sort()
    t, n = timedelta(0), 0
    before = None
    while t <= horizon:
        # the state at t is the last edge at or before t
        current = "off"
        for minute, value in events:
            if timedelta(minutes=minute) <= t:
                current = value
        hass.states.set(BOOSTER, state(current, NOW + t))
        cycles(coord, 1, now=NOW + t)
        if before is None:
            before = len(coord._immersion_events)
        n += 1
        t += step
    return len(coord._immersion_events) - before, n, step


short = [(35, 47), (65, 77), (95, 107)]
booked, n, step = run(short)
print(f"# update_interval={step}; cycles={n}; switch_ons=3, each 12 min, between cycles")
print("RESULT switch_ons=3")
print(f"RESULT rescues_booked={booked}")
spanning, _, _ = run([(35, None)])
print(f"RESULT spanning_rescues={spanning}")
tail()
