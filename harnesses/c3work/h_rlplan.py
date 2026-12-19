import sys, re
c = " ".join(re.sub(r"\n\s*#", " ", open(sys.argv[1]).read()).split())
claim = "no gate reads (`tools/plan/` is INERT" in c
t = open("tests/closure.py").read()
exc = t[t.index("INERT_EXCEPT = ("):]
exc = exc[:exc.index("\n)\n")]
read = [p for p in ("tools/plan/durations.json", "tools/plan/replan.py") if f'"{p}"' in exc]
print(len(read) if claim else 0)
