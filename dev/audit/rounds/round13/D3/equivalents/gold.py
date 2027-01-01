"""gold.py: one digest line per golden scenario of this tree (solver, coordinator and config-flow captures)."""
import sys,json,hashlib,time
sys.path[:0]=["tests","custom_components"]
import golden as g
def dig(x): return hashlib.md5(json.dumps(x,sort_keys=True,default=str).encode()).hexdigest()[:12]
def line(n,f):
    try: d=dig(f())
    except Exception as e: d="ERR "+type(e).__name__
    print(n,d,flush=True)
for n,s in g.SCENARIOS.items(): line(n,lambda: g.capture(n,s))
for n,c in g.coordinator_scenarios().items(): line("coord:"+n,lambda: g.capture_coordinator(c))
