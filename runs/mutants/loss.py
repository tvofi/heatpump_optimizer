from heatpump_optimizer import zone_physics as Z
o = Z.zone_loss
Z.zone_loss = lambda *a, **k: o(*a, **k) * 1.02
