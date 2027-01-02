"""A house of rooms with hot water: today's whole solve, Pi s. The law is not in it: it prices what a cycle already costs."""
from house import *
import json
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]; mk = golden.make
golden.make = lambda **k: mk(**{**k, "dhw": True})
b = settle(build(K, kind, w)); clk = Clock(); t = time.process_time(); r = b["optimizer"].optimize(inputs=inputs(b)); c = time.process_time() - t
print(json.dumps(dict(K=K, kind=kind, hot_water=True, whole=round(clk.pi(c), 1), status=r.status)))
