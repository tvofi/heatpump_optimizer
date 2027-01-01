"""S019: a restart on an install whose arbiter record was saved by the running release (store version 1, as on every install today)."""
import asyncio, json
from datetime import datetime, timezone
from custom_components.heatpump_optimizer import arbiter_record as ar
from homeassistant.helpers import storage
from harness import FakeHass
key = "heatpump_optimizer_e1_pump_duty"
at = datetime(2026, 11, 1, tzinfo=timezone.utc).isoformat()
storage._DISK[key] = json.dumps({"written": {"mode": ["heat", at], "space_setpoint": [35.0, at], "silent": [True, at]},
                                 "dropped": {}, "night_before": {"silent": False, "start_hour": 22}, "log": []})
storage._VERSIONS[key] = 1
hass = FakeHass()
held = ar.ArbiterState()
try:
    asyncio.run(ar.load_record(held, lambda: ar.store_of(hass, "e1"), hass))
except Exception as e:
    print("raised", type(e).__name__, e)
print("written", sorted(held.written)); print("night_before", held.night_before)
