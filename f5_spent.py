"""One press of the button, then a breezy night and a calm one: is the experiment still there for the calm night?"""
import nights as N
from datetime import timedelta
import numpy as np
for tag, tree in (("base", N.B), ("head", N.H)):
    S = tree["sysid"]; r = []
    real = S.SystemIdentification
    kept = []
    class Kept(real):
        def __init__(self, *a, **k): super().__init__(*a, **k); kept.append(self)
    S.SystemIdentification = Kept
    for wind in (3.0, 5.0):
        got = N.night(tree, told_kw={}, sky=lambda h: (wind, 0.0)); x = kept[-1]
        print(tag, "first night at", wind, "m/s:", N.line("", got)[:330]); print("    full reason:", x.result.reason)
        p = N.plant(tree); hp = S.HousePlant.of_params(p)
        cmds = [x.step(now=N.T0 + timedelta(days=1, minutes=15 * i), room_temp=21.0, outdoor_temp=0.0, price=0.5, price_horizon=np.linspace(.5, 2, 96), learner_samples=0,
                       max_power_kw=p.max_electrical_power, cop=3.0, plan_power_kw=1.0, house=hp) for i in range(8)]
        print("    the calm night after it: phase", x.phase, "active", x.active, "commands", set(cmds), flush=True)
    S.SystemIdentification = real
