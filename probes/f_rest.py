"""Other one-sided limits in the touched modules, minutes until each lets go, the clock set back `b` hours one minute after its stamp."""
import os, sys
root=sys.argv[1]
for p in ("tests","tests/hastub","custom_components"): sys.path.insert(0,f"{root}/{p}")
import asyncio, logging; logging.disable(50)
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock
from heatpump_optimizer import pump_arbiter as arb, disinfection as dis, coordinator as cm
from homeassistant.util import dt as dt_util
T0=datetime(2026,1,15,14,0,tzinfo=timezone.utc)
def first(fn,b):
    for m in range(1,1400):
        if fn(T0+timedelta(minutes=m)-timedelta(hours=b)): return m
def lease(b):
    held=arb.ArbiterState(); inp=NS(state=NS(outdoor_temperature=0.0),mode="auto",action={},plan=None)
    with mock.patch.object(arb,"_below_plan",lambda *a:True):
        arb._leased(inp,held,"dhw",T0); return first(lambda n: arb._leased(inp,held,"dhw",n) is None,b)
def lost(b):
    s=dis.DisinfectionSwitch.__new__(dis.DisinfectionSwitch); s.owned=["switch.old"]; s.lost=[]; s._readings={}; s._unreadable_since={}; s.entity_id="switch.new"; s.hass=None
    def go(n): asyncio.run(s.release(n)); return bool(s.lost)
    go(T0); return first(go,b)
def freq(b):
    sent=[]; c=NS(_freq_last_write=T0)
    return first(lambda n: cm.utc_elapsed_seconds(n,c._freq_last_write)>=cm.FREQ_WRITE_MIN_INTERVAL_S,b)
for n,f in (("hot-water-only stretch, room under plan, ends after",lease),("lost disinfection switch told after",lost),("compressor frequency written again after (the line's own test)",freq)):
    try: print(n,{b:f(b) for b in (0,1,3)})
    except Exception as e: print(n,repr(e))
