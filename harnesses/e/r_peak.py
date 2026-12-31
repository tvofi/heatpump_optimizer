"""P1: one 0xFFFF reading on the house meter becomes the month's recorded peak. usage: r_peak.py [GLITCH_W=65535]."""
# Run from the repository root with PYTHONPATH=tests/hastub:tests:custom_components (common.py and coordkit.py beside it).
# Exit 1: the fault shows. Control (exit 0): r_peak.py 4500
import sys, asyncio; sys.path[:0]=[__file__.rpartition("/")[0] or "."]
from common import *
from datetime import timedelta
import homeassistant.util.dt as dtm
glitch = sys.argv[1] if len(sys.argv)>1 else "65535"
c = make({"sensor.h":FakeState("4000",unit="W")},{"house_power_entity":"sensor.h","peak_tariff_enabled":True,"peak_tariff_price_per_kw":80.0,"peak_tariff_peaks_averaged":3,"peak_tariff_window_minutes":15})
T=c._capacity_tariff(); start=dtm.now().replace(day=3,hour=8,minute=0,second=0,microsecond=0); real=dtm.now
async def go():
    for i in range(8):
        dtm.now=lambda i=i: start+timedelta(minutes=15*i)
        c.hass.states.set("sensor.h",FakeState(glitch if i==0 else "4000",unit="W"))
        await READ(c); c._track_realised_peak()
try: asyncio.run(go())
finally: dtm.now=real
p=c._peak_tracker
print(f"glitch={glitch} W: peaks={[round(x,2) for x in p.peaks]} billed_kw={p.billed_peak_kw(T):.2f} threshold_kw={p.threshold_kw(T):.2f} capacity_cost={p.billed_peak_kw(T)*80:.0f}")
sys.exit(1 if p.billed_peak_kw(T) > 10 else 0)
