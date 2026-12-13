import sys, tempfile, json
from pathlib import Path
wt = Path(sys.argv[1]); sys.path.insert(0, str(wt/"tools/audit/seat"))
import merge_train as m
calls = []
def onto(tip, head):
    calls.append((tip, head))
    if tip != "M":          # the world read memoised main+head pairs; a tip pair is new
        raise RuntimeError("merge-tree M+1 2: rc 128 fatal: (simulated)")
    return (tip + "+" + head, [])
world = {"main": "M", "heads": {1: "1", 2: "2"}, "keys": {1: (0, 0, 0, 0), 2: (0, 0, 0, 0)}, "onto": onto}
box = []
t = m.Train("o/r", Path("."), None, "", (), 1, run=lambda *a, **k: (1, ""), log=box.append,
            critical=lambda it: False, outside=lambda it: False, hotfix=lambda it: False, blast=lambda e: world)
with tempfile.TemporaryDirectory() as sd:
    t.state, t._seen, batches = Path(sd), {}, [[{"pr": 99}]]
    for n in (1, 2):
        m.spool_append(t.state, {"pr": n, "branch": f"b{n}"})
    try:
        r = t.queue_take(batches, 1)
        print("RETURNED", r, batches)
    except Exception as e:
        print("RAISED out of queue_take:", type(e).__name__, e)
        print("spool left:", (t.state / m.QUEUE_SPOOL).exists(), "batches:", batches, "seen:", t._seen)
print("log:", box)
