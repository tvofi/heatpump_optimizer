"""trace.py TREE TAG GROUPS VARIANTS: part.py's rows, and for each solve where its seconds and evaluations go: one line per space solve (its price
on missed hot water, seconds, and each descent's iterations, evaluations, how it ended and its value), to out/TAG.trace.txt."""
import os
import sys
J = os.path.dirname(os.path.abspath(__file__)) + "/"
TRACE = '''
import time as _tm
_LOG = open(J + "out/" + tag + ".trace.txt", "a")
_say = lambda *a: print(*a, file=_LOG, flush=True)
_NOW = {"price": None, "runs": [], "space": 0, "sec": 0.0, "whole": 0}
_lb, _sp, _own = O._lbfgsb_run, O.HeatPumpOptimizer._solve_space, O.HeatPumpOptimizer._optimize_with_dhw


_sm = O._scoped_minimize


def _sm_t(fun, x0, **k):
    seen_at, n = [], [0]

    def counted(*a):
        n[0] += 1
        return fun(*a)

    def at(intermediate_result):
        seen_at.append((n[0], float(intermediate_result.fun)))
    r = _sm(counted, x0, callback=at, **k)
    r["trail"] = seen_at
    return r


O._scoped_minimize = _sm_t


def _late(r):
    """After how many evaluations the value stood within 1, 0.1, 0.01 and 0.001 of where the descent ended, and every tenth iteration."""
    way = r.get("trail") or []
    end = float(r.fun)
    return [next((n for n, f in way if f - end <= d), int(r.nfev)) for d in (1.0, 0.1, 0.01, 0.001)], [round(f, 3) for _, f in way[::10]]


def _lb_t(*a, **k):
    t = _tm.process_time()
    r = _lb(*a, **k)
    _NOW["runs"].append((int(r.nit), int(r.nfev), str(r.message)[:12].strip(), round(float(r.fun), 3), round(_tm.process_time() - t, 2), *_late(r)))
    return r


def _sp_t(self, *a, **k):
    n, t = len(_NOW["runs"]), _tm.process_time()
    out = _sp(self, *a, **k)
    s = _tm.process_time() - t
    runs = _NOW["runs"][n:]
    _NOW["space"] += 1
    _NOW["sec"] += s
    _say("    space price", _NOW["price"], "s", round(s, 2), "arm", a[8] if len(a) > 8 else "both", "warm", a[1] is not None, "value", round(float(out[2]), 3), out[1][:30], "runs", len(runs), "nit", sum(r[0] for r in runs), "nfev", sum(r[1] for r in runs), )
    for r in runs:
        _say("      descent nit", r[0], "nfev", r[1], r[2], "value", r[3], "s with its neighbours", r[4], "within 1/.1/.01/.001 after", r[5], "way", r[6])
    return out


def _own_t(self, *a, **k):
    _NOW["whole"] += 1
    t = _tm.process_time()
    _say("  whole solve", _NOW["whole"])
    out = _own(self, *a, **k)
    _say("  whole solve", _NOW["whole"], "ends, s", round(_tm.process_time() - t, 2), "value", round(float(out.objective_value), 3))
    return out


O._lbfgsb_run, O.HeatPumpOptimizer._solve_space, O.HeatPumpOptimizer._optimize_with_dhw = _lb_t, _sp_t, _own_t
if hasattr(O, "_at_exo"):
    _at = O._at_exo

    def _at_t(exo, price, *a):
        _NOW["price"] = None if price is None else round(float(price), 4)
        return _at(exo, price, *a)
    O._at_exo = _at_t
_solve_t = solve


def solve(kind, w, v, *a, **k):
    _NOW.update(runs=[], space=0, sec=0.0, whole=0)
    _say("ROW", kind, w if isinstance(w, list) else "", "draw", v, "dear", PART_DEAR, "div", PART_DIV)
    d = _solve_t(kind, w, v, *a, **k)
    _say("ROW ends: s", d["cpu"], "whole solves", _NOW["whole"], "space solves", _NOW["space"], "taking s", round(_NOW["sec"], 2), "descents", len(_NOW["runs"]), "iterations", sum(r[0] for r in _NOW["runs"]), "evaluations", sum(r[1] for r in _NOW["runs"]))
    return d

'''
src = open(J + "part.py").read()
mark = "\ndef put(old, new):"
assert src.count(mark) == 1
src = src.replace(mark, "\nsrc = src.replace('\\ndef group(', TRACE + '\\ndef group(', 1)\n" + mark)
exec(compile(src, J + "part.py", "exec"), {**globals(), "TRACE": TRACE})
