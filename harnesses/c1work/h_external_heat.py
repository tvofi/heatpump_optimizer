# external_heat's module docstring: "activation needs several consecutive confirmations, while
# release is quicker". Drives ExternalHeatDetector (default config, enabled) with an idle pump:
# a DHW tank rising 5 K/h until it activates, then flat until it releases. Prints 1 when release
# takes at least as many observations as activation (the docstring's ordering does not hold),
# else 0. NULL=1 prints 1 when activation takes fewer than 2 observations ("several"), else 0.
import os, sys; sys.path.insert(0, sys.path[0])
from datetime import datetime, timedelta, timezone
from load import load
m = load('external_heat', sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None)
d = m.ExternalHeatDetector(m.ExternalHeatConfig(enabled=True))
t, temp, k = datetime(2026, 1, 1, tzinfo=timezone.utc), 40.0, 0
d.update(m.ExternalHeatObservation(now=t, dhw_temp=temp))
while not d.state.active and k < 50:
    t += timedelta(minutes=30); temp += 2.5; k += 1
    d.update(m.ExternalHeatObservation(now=t, dhw_temp=temp))
on = k; k = 0
while d.state.active and k < 50:
    t += timedelta(minutes=30); k += 1
    d.update(m.ExternalHeatObservation(now=t, dhw_temp=temp))
off = k
print(int(on < 2) if os.environ.get('NULL') else int(off >= on))
