"""Reviewer's probe: option reads by .get(KEY, DEFAULT), a shape neither M8-D nor option_reparse returns, against EntryConfig."""
import sys
sys.path.insert(0, "custom_components"); sys.path.insert(0, "tests")
import harness  # noqa
from heatpump_optimizer import const as c, thermal_model as tm
from heatpump_optimizer.entry_config import EntryConfig as E
R=[("flow_heat_c",c.CONF_FLOW_HEAT_C,lambda v:tm.configured_flow_heat_c({c.CONF_FLOW_HEAT_C:v})),
("flow_min_lift_k",c.CONF_FLOW_MIN_LIFT_K,lambda v:tm.configured_flow_min_lift_k({c.CONF_FLOW_MIN_LIFT_K:v}))]
n=0
for name,key,f in R:
    for v in (None,0,"","abc","12.5",45.0):
        try: got=f(v)
        except Exception as e: got=type(e).__name__
        want=getattr(E.from_mapping({key:v}),key)
        if got!=want: n+=1; print(f"DIFFERS {name} stored={v!r} reader={got!r} EntryConfig={want!r}")
print(f"RESULT raw_get_differs={n}")
