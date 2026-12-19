"""Dump config_flow._OPTION_FIELDS: key, default, number-selector min/max/step/unit."""
import sys, json
sys.path.insert(0, '.')
from custom_components.heatpump_optimizer import config_flow as cf
rows = {}
for r in cf._OPTION_FIELDS:
    cfg = getattr(r.widget, 'config', {}) or {}
    rows[r.key] = dict(default=str(r.default)[:60], min=cfg.get('min'), max=cfg.get('max'), step=cfg.get('step'), unit=cfg.get('unit_of_measurement'), widget=type(r.widget).__name__,
                       options=[o if isinstance(o, str) else o.get('value') for o in (cfg.get('options') or [])] if isinstance(cfg.get('options'), list) else None)
json.dump(rows, open(sys.argv[1], 'w'), indent=0, default=str)
q = sys.argv[2:] 
for k in q: print(k, rows.get(k))
print('rows', len(rows))
