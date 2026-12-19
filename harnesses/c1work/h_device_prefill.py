# Counts roles whose Resolution.source label names a platform other than the one whose table
# resolved them (device_prefill._table_sources docstring: "role -> the platform whose table resolved it").
# Records: a tuya_heat_pump device proving its signature, plus one tuya_local record whose own
# signature (the outdoor/outlet pair) is NOT met, so tuya_local resolves nothing.
import sys; sys.path.insert(0, sys.path[0])
from load import load
dp = load('device_prefill', sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None)
R = dp.EntityRecord
recs = [R('tuya_heat_pump', 'hp_T4', 'sensor.hp_t4'), R('tuya_heat_pump', 'hp_Tin', 'sensor.hp_tin')]
import os
if not os.environ.get('NULL'):
    recs.append(R('tuya_local', 'uid-sensor_outdoor_temperature', 'sensor.x_outdoor'))
truth = {}
for plat in sorted({r.platform for r in recs}):
    for role in dp.resolve([r for r in recs if r.platform == plat]):
        truth.setdefault(role, plat)
res = dp.resolve_with_fallback(recs)
print(sum(1 for role, plat in res.source.items() if role in truth and truth[role] != plat))
