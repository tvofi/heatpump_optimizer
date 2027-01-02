import sys, io, contextlib, json
W = sys.path[0]; sys.argv = [sys.argv[0], W + "/ans3"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(W + "/mk.py").read().split("a = q(")[0])
from heatpump_optimizer.day_record import Ring
json.dump({"2027-01-13": lb.day_of(Ring(), date(2027, 1, 13), two_zone=False, hot_water=True, every=2)}, open(W + "/ans3/unread.json", "w"))
