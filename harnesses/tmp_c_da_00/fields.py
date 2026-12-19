"""Dump every options-flow field row: step, key, default, selector config (custom_components.heatpump_optimizer.config_flow:_OPTION_FIELDS)."""
import json, sys
sys.path.insert(0, ".")
from custom_components.heatpump_optimizer import config_flow as cf
out = {}
for r in cf._OPTION_FIELDS:
    w = r.widget
    cfg = getattr(w, "config", None)
    try: cfg = json.loads(json.dumps(dict(cfg), default=str)) if cfg is not None else repr(w)[:80]
    except Exception: cfg = repr(cfg)[:200]
    d = r.default
    try: json.dumps(d); dd = d
    except Exception: dd = repr(d)[:80]
    out.setdefault(r.key, []).append({"step": r.step, "default": dd, "cfg": cfg, "group": r.group})
json.dump(out, open(sys.argv[1], "w"), indent=0, default=str)
print(len(out))
