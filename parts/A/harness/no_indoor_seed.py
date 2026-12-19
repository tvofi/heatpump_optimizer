"""D6 README 'Minimal working setup': "Without one [indoor sensor] ... every plan starts from an assumed 21 °C".

Run from a worktree root:  PYTHONPATH=tests/hastub python3 <this>
Key: coordinator.house_level -- the value _update_current_state writes to ThermalState.room_temperature,
i.e. where the next solve starts -- with NO indoor sensor configured (entity_id None, not ok), no room list,
held value 21.0 (the constructor default), and a previous plan whose room trajectory reads 19.3 at now.
RESULT start_c is what the plan starts from; deviates_from_21=1 means the README claim is false.
"""
import sys, datetime as dt, types
sys.path.insert(0, "custom_components")
from heatpump_optimizer import coordinator as co
from heatpump_optimizer.inputs import InputReading
now = dt.datetime(2026, 1, 15, 12, 10, tzinfo=dt.timezone.utc)
steps = [now.replace(minute=0) + dt.timedelta(minutes=15 * i) for i in range(96)]
prev = types.SimpleNamespace(timestamps=steps, room_temp_trajectory=[19.3] * 96, upper_temp_trajectory=[19.3] * 96)
no_sensor = InputReading(key="indoor_temp_entity", entity_id=None)
first = co.house_level(no_sensor, (), None, False, now, 21.0)
later = co.house_level(no_sensor, (), prev, False, now, 21.0)
readme = open("README.md", encoding="utf-8").read()
claim = int("every plan starts from an assumed 21 °C" in readme)
print(f"first_plan_start_c={first}")
print(f"RESULT start_c={later} deviates_from_21={int(abs(later - 21.0) > 1e-9)} readme_claims={claim}")
