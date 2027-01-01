"""How long the replay half's rows take for one sensor, base and head, by rows a week."""
import sys, time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from heatpump_optimizer import debugger, replay_doc
T0 = datetime(2026, 12, 20, tzinfo=timezone.utc)
def st(v, at, rep=None): return NS(state=v, last_updated=at, last_reported=rep or at, attributes={"unit_of_measurement": "W"})
def run(seconds, days=7, back=10):
    win0 = T0; end = T0 + timedelta(days=days)
    n = int(days*86400/seconds); nb = int(back*86400/seconds)
    rows = [st(str(i), win0 + timedelta(seconds=seconds*i)) for i in range(n)]
    rep = [(win0 - timedelta(days=back) + timedelta(seconds=seconds*i),)*2 for i in range(nb+n)]
    t=time.process_time()
    if hasattr(debugger, "Recorded"):
        out = debugger.Recorded({"s": rows}, {"s": rep}, {}).records("s", win0)
    else:
        out = [debugger._record(s) for s in debugger._since(rows, win0)]
    return n, nb+n, time.process_time()-t, len(out)
for s in map(float, sys.argv[1:]):
    n, m, took, k = run(s)
    print(f"RESULT every={s:g}s rows_week={n} reported={m} cpu_s={took:.2f}", flush=True)
