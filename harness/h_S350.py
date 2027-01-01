"""Room report with warnings routed to the log, as Home Assistant does (logging.captureWarnings(True) in its bootstrap):
rows in which no room reports a calling share."""
import json, logging, sys, warnings
logging.basicConfig(stream=sys.stdout,format="LOG %(levelname)s %(name)s %(message)s"); logging.captureWarnings(True)
warnings.formatwarning=lambda m,c,f,l,line=None:f"{f.rsplit('/',1)[-1]}:{l} {c.__name__}: {m}"
from custom_components.heatpump_optimizer import room_history as rh
n=200
h=rh.History([i*30 for i in range(n)],{"climate.a":{"t":[2000+i%7 for i in range(n)],"call":[10000*(i//5%2) for i in range(n)]},"sensor.b":{"t":[2000]*n,"call":[None]*n}},
  {"outdoor":[i%50 for i in range(n)],"return":[None]*n,"power":[150+i%3 for i in range(n)],"space":[10000]*n})
h.rooms["climate.a"]["call"][:20]=[None]*20 # no room reports a calling share in the first 20 rows
print(json.dumps(rh.identifiability_report(h)))
