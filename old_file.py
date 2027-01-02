import sys
W = sys.path[0]
sys.argv = [sys.argv[0], W + "/ans3"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(W + "/mk.py").read().split("a = q(")[0])
from heatpump_optimizer import day_record as dr
from heatpump_optimizer.zone_answers import _slug
r = ring(q("2027-01-11T00:00"), q("2027-01-13T23:45"))
doc = dr.stored(r)
held = lambda x: sum(v != dr.NONE for v in x.cells["lap"])
full = dr.loaded(doc)
old = {**doc, "columns": {k: v for k, v in doc["columns"].items() if k not in ("sun",)}}
was = dr.loaded(old)
print("columns in the file:", sorted(doc["columns"]))
print("quarters loaded, whole file:", held(full), "| a file without the sun column:", held(was), "last", full.last, was.last)
print("zone id of a label:", _slug("Annas rum", set()))
