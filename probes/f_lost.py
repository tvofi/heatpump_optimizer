import os, sys, asyncio, logging; logging.disable(50)
root=sys.argv[1]
for p in ("tests","tests/hastub","custom_components"): sys.path.insert(0,f"{root}/{p}")
from datetime import datetime, timedelta, timezone
from unittest import mock
from heatpump_optimizer import disinfection as dis
T0=datetime(2026,1,15,14,0,tzinfo=timezone.utc)
D=dis.DisinfectionSwitch
with mock.patch.object(D,"entity_id",property(lambda s:"switch.new")):
  for b in (0,1,3):
    s=D.__new__(D); s.owned=["switch.old"]; s.lost=[]; s._readings={}; s._unreadable_since={}; s.hass=None
    got=None
    asyncio.run(s.release(T0))
    for m in range(1,1400):
        asyncio.run(s.release(T0+timedelta(minutes=m)-timedelta(hours=b)))
        if s.lost: got=m; break
    print(f"lost disinfection switch told after {got} min, clock set back {b} h")
