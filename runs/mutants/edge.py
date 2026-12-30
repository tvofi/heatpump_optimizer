from heatpump_optimizer import topology as T
o = T.layout_edges
T.layout_edges = lambda *a, **k: o(*a, **{**k, "combi": False})
