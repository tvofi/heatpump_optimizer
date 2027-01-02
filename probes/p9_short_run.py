"""A compressor run that starts and ends between two cycles, as a recorder holds it (two
rows: the meter rises, the meter falls), replayed as it is and with the timers the
integration arms firing at their time, as in Home Assistant.

    python3 p9_short_run.py replay|timers [runs]
"""
import json, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
import replay
from heatpump_optimizer import coordinator as cm, running_signal
from homeassistant.util import dt as dt_util
arm, runs = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
start = datetime(2026, 1, 15, 11, tzinfo=timezone.utc)
doc["window"] = {"start": start.isoformat(), "end": (start + timedelta(minutes=30 * (runs + 1))).isoformat()}
meter = "sensor.heat_pump_power"
rows = [r for r in doc["states"][meter] if datetime.fromisoformat(r[0]) < start][-1:]
rows = [[rows[0][0], "0.0", {"unit_of_measurement": "kW", "device_class": "power"}, None]]
for n in range(runs):
    on = start + timedelta(minutes=30 * n + 7)
    rows += [[on.isoformat(), "2.0", None, None], [(on + timedelta(minutes=12)).isoformat(), "0.0", None, None]]
doc["states"][meter] = rows
held = []
if arm == "timers":
    def later(hass, delay, action):
        item = [dt_util.utcnow() + timedelta(seconds=delay), action]
        held.append(item)
        return lambda: held.remove(item) if item in held else None
    running_signal.async_call_later = later
    def due(until):
        while (ready := sorted((i for i in held if i[0] <= until), key=lambda i: i[0])):
            held.remove(ready[0]); dt_util.freeze(ready[0][0]); ready[0][1](ready[0][0])
        dt_util.freeze(until)
    real_fire = replay.Loop.fire
    def fire(self, entity_id, old, new):
        due(dt_util.utcnow()); return real_fire(self, entity_id, old, new)
    replay.Loop.fire = fire
seen = {}
real = cm.HeatPumpOptimizerCoordinator._async_update_data
async def tick(self):
    if arm == "timers":
        due(dt_util.utcnow())
    data = await real(self); seen["starts"] = (data.get("insight") or {}).get("compressor_starts"); return data
cm.HeatPumpOptimizerCoordinator._async_update_data = tick
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "f.json"; path.write_text(json.dumps(doc))
    out = replay.run_fixture(path, 30, None)
print(f"RESULT arm={arm} runs_in_the_record={runs} cycles={out['cycles']} starts_counted={seen['starts']} offenders={ {k: v for k, v in out['counts'].items() if v} }")
