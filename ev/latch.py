# reviewer's probe: one WARNING per spell for a refused entity row, across repeated pull_prices calls with one owner
import sys,asyncio,logging
sys.path[:0]=["tests","custom_components"]
import harness
from types import SimpleNamespace as N
from heatpump_optimizer import price_model as pm, const as c
class O: pass
lv=[]
class H(logging.Handler):
    def emit(s,r): lv.append(r.levelname)
l=logging.getLogger("heatpump_optimizer.log_latch"); l.addHandler(H()); l.setLevel(20)
o=O(); cfg={c.CONF_PRICE_SOURCE:c.PRICE_SOURCE_ENTITY,c.CONF_PRICE_ENTITY:"sensor.p",c.CONF_PRICE_VAT:1.25,c.CONF_PRICE_SURCHARGE:0.1}
def pull(v,cur): return asyncio.run(pm.pull_prices(None,cfg,N(state="1",attributes={"raw_today":[{"start":"2026-12-20T00:00:00+00:00","value":1.0},{"start":"2026-12-20T01:00:00+00:00","value":v}]}),cur,owner=o))
r=[pull(v,"SEK") for v in (5000.,5000.,1.,5000.)]; vnd=pull(5000.,"VND")
print(lv, r[0], vnd)
ok=lv[:3]==["WARNING","INFO","WARNING"] and len(r[0][1])==1 and abs(r[0][1][0]["total"]-1.35)<1e-9 and len(vnd[1])==2
print("ok" if ok else "FAIL"); sys.exit(not ok)
