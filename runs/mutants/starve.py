from heatpump_optimizer import zone_physics as Z
o = Z._valved_flows
def f(*a, **k): r = o(*a, **k); return r._replace(emitter_kw=r.emitter_kw * .999)
Z._valved_flows = f
