"""Option rows marked suggest=True (the assistant's catalog) that are comfort or hot-water temperatures."""
import sys; sys.path.insert(0, '.')
from custom_components.heatpump_optimizer import config_flow as cf
keys = [r.key for r in cf._OPTION_FIELDS if getattr(r, 'suggest', False)]
temp = [k for k in keys if any(t in k for t in ('comfort_temp', 'target_temp', 'min_temp', 'max_temp', 'dhw_setpoint', 'dhw_min_temp', 'legionella_temp'))]
print(f'RESULT suggest_keys={len(keys)} temperature_keys={len(temp)} {temp}')
