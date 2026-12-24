import json, sys
a, b = (json.loads(open(f).readline()) for f in sys.argv[1:])
differs = [t[:5] for t in a["trace"]] != [t[:5] for t in b["trace"]]
print(a["set"], a["house"], "STOPPED" if differs else "not stopped", "seconds", a["cpu"], b["cpu"], "objective", a["obj"], b["obj"], "miss", a["miss"], b["miss"], "evaluations", a["evals"], b["evals"])
