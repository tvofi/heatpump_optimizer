"""persist at one tree, load at another: store.py <tree> save|load <file>; load then runs the closed loop from the climbed state."""
import sys,json,asyncio
import rev_loop as R
from heatpump_optimizer import arbiter_record as AR
P,PA=R.P,R.PA
class S:
    def __init__(s,d=None): s.d=d
    async def async_save(s,d): s.d=d
    async def async_load(s): return s.d
    def __getattr__(s,n): return None
held=AR.ArbiterState(); st=S()
if sys.argv[2]=="save":
    held.written["space_setpoint"]=(55.0,P._FB_T0); held.dropped["space_setpoint"]=54.0
    class O:
        def __getattr__(s,n): return None
    try: asyncio.run(AR.persist_record(held,st,O()))
    except Exception as e: print("persist via owner stub failed:",repr(e))
    json.dump(st.d,open(sys.argv[3],"w")); print("saved",st.d)
else:
    d=json.load(open(sys.argv[3])); c=P._FbCoord(unit="flow",feedback=True,ceiling=55.,plan_kw=.5,step=1.)
    asyncio.run(AR.load_record(held,lambda:S(d),c.hass)); print("loaded",held.written,held.dropped,"stop_gap",getattr(held,"stop_gap","-"))
    r=R.loop(sup0=55.0,bias=.4,loss=.06,cap=.4,minutes=180); print("from the climbed state, 3 h:",r)
