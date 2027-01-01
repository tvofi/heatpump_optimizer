"""Every row for shape B on one tree. rows.py <tree> <out.jsonl> <procs> <full|read>"""
import sys, json, re, os, importlib.util, random
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
W = Path("/srv/ci/wt/fix-setpoint"); sys.path[:0] = [str(W / "rv4"), str(W / "rv0/harness")]
def mod(name, path, patch=lambda s: s):
    m = type(sys)(name); m.__file__ = str(path); sys.modules[name] = m; s = patch(path.read_text())
    exec(compile(s, str(path), "exec"), m.__dict__); return m
import attack4 as A
import small5s as S5
AT = mod("attacks_m", W / "rv2/harness/attacks.py")
D3 = mod("days3_m", W / "rv0/harness/days3.py")
P = A.P
if not hasattr(P, "_sc_loop"):
    import ast, math
    P.math = math
    exec(compile(ast.Module([n for n in ast.parse((W / "h/tests/plants.py").read_text()).body if getattr(n, "name", "") in ("_sc_loop",)], []), "l", "exec"), P.__dict__)
I = P._FbCoord.arbiter_inputs
def reading(v):
    def g(s):
        s._current_state.space_start_hysteresis_k = v
        return I(s)
    return g
def f(job):
    kind, k, arg, v = job
    P._FbCoord.arbiter_inputs = I if v == "own" else reading(v)
    try:
        if kind == "s5": r = A.run(**S5.V[k])
        elif kind == "at": r = AT.run(**AT.V[k])
        elif kind == "d3": r = D3.go(*arg); r["top"] = r.pop("hi"); r.pop("writes")
        else:
            x = P._sc_loop(**arg); r = dict(kwh=round(x["kw"] * arg["hours"], 2), top=max(q[3] for q in x["rows"]), starts=x.get("starts"))
    finally: P._FbCoord.arbiter_inputs = I
    return f"{kind}|{k}", {q: r.get(q) for q in ("kwh", "starts", "hour", "top", "low_stop")}
J = []
H = dict(plan=.5, load=8., step=1., sensor=1., stop_k=5., start_k=2., lift=5., hyst=True, low=.5, hours=3., bias=.8)
for v in (None, 1.5, 2., 3., 5.): J.append(("sc", f"house +0.8, 3 h|{v}", H, v))
for st in (.1, .5, 1., 2.):
    for mi in (True, False):
        for rd in (False, True): J.append(("d3", f"#3380|{st}|{'mild' if mi else 'cold'}|{'read' if rd else 'unread'}", ("3380 return 0.5/0.5", st, mi, rd, False), "own"))
for st in (.5, 1.):
    for mi in (True, False):
        for v in (None, 1.5, 2., 3., 5.): J.append(("d3", f"reporting|{st}|{'mild' if mi else 'cold'}|{v}", ("reporting flow 2/5", st, mi, True, False), v))
        for p in ("flow 2/0.5", "flow 2/1"): J.append(("d3", f"{p}|{st}|{'mild' if mi else 'cold'}|read", (p, st, mi, True, False), "own"))
full = sys.argv[4] == "full"
J += [("s5", k, None, "own") for k in S5.V if full or " read " in k]
J += [("at", k, None, "own") for k in AT.V if re.search(r" read( |$)", k) and (not k.startswith("day") or "step2" not in k)]
if __name__ == "__main__":
    print(len(J), flush=True)
    with ProcessPoolExecutor(int(sys.argv[3])) as ex, open(sys.argv[2], "w") as o:
        for j in as_completed([ex.submit(f, x) for x in J]): o.write(json.dumps(j.result()) + "\n"); o.flush()
    print("done", flush=True)
