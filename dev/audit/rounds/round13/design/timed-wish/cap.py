"""The space power of a boost beside hot water that the overlay stops (a block, or the pump's mode): the cap must count only what runs.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/design/timed-wish/cap.py   (prototype only)
"""
import sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests", "custom_components"]
from heatpump_optimizer import boost  # noqa: E402

T = datetime(2026, 1, 14, 12, tzinfo=timezone.utc)
for name, press, no_duty in (("planned hot water", (), (False, False)), ("hot water blocked", (("dhw", True),), (False, False)),
                             ("the pump makes no hot water", (), (False, True)), ("hot water boosted", (("dhw", False),), (False, False))):
    held = boost.BoostState(); held.set("space", True, T, duration=timedelta(hours=2))
    for channel, block in press: held.set(channel, True, T, block=block, duration=timedelta(hours=2))
    action = {"power": 2.0, "dhw_power": 4.0, "dhw_heating_active": True, "heat_pump_on": True, "mode": "normal"}
    boost.overlay(action, held, boost.BoostOverlay(5.0, 23.0, 8.0, no_duty=no_duty))
    print(f"RESULT {name}: space {action['power']:.1f} + hot water {action['dhw_power']:.1f} of 5.0 kW")
