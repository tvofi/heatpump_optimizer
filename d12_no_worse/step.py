"""step.py TREE LABEL FORM OUT ROWSFILE K/N: every row at four price draws on TREE, one json line each with the whole plan.
FORM none: the tree as it is. For measuring only, two ways to hand the exchange's descent the same sum:
own: counted in units of its own step's price of missed hot water; full: in units of the full price;
served (alone or with a +): the hot water's draw read at the temperature it is asked for at, where the walk before is colder."""
import json, os, sys
tree, label, form, out, rowf, part = sys.argv[1:7]
J = os.path.dirname(os.path.abspath(__file__)) + "/"
out, rowf = os.path.abspath(out), os.path.abspath(rowf)
k0, n0 = map(int, part.split("/"))
src = open(J + "solve.py").read().split('\nif what == "rows":')[0]
sys.argv = ["solve.py", "run", tree, rowf, "/dev/null"]
sys.path.insert(0, J)
g = {"__file__": J + "solve.py", "__name__": "x"}
exec(compile(src, J + "solve.py", "exec"), g)
O, np = g["O"], g["np"]
real = getattr(O, "_at_exo", None)


def at(exo, price, req, scalar, batch):
    a, b = real(exo, price, req, scalar, batch)
    if exo is None or price is None:
        return a, b
    k = float(price) or 1.0
    if "full" in form:
        k = max(k, FULL[0])
    return (lambda *x, **y: a(*x, **y) / k), (lambda *x, **y: b(*x, **y) / k)


FULL = [1.0]
if real and ("own" in form or "full" in form):
    price_of = O.shortfall_price

    def shortfall_price(prices):
        FULL[0] = float(price_of(prices))
        return FULL[0]

    O.shortfall_price, O._at_exo = shortfall_price, at
if "served" in form:
    walk, series = O._joint_walk, O.combi_dhw_net_series

    def _joint_flux(opt, h, draw_rates, space, dhw):
        t = np.array(walk(opt, h, draw_rates, space, dhw)[5], dtype=float)
        need = np.asarray(opt._dhw_requirement, dtype=float)
        t[1:] = np.maximum(t[1:], need[:len(t) - 1])
        return series(opt.model, t, dhw, draw_rates, h.outdoor_temps, h.humidity, dt_hours=h.dt, level_kw=space + dhw)

    O._joint_flux = _joint_flux
jobs = [(r, v) for r in json.load(open(rowf)) for v in range(4)]
with open(out, "a") as f:
    for i, (r, v) in enumerate(jobs):
        if i % n0 != k0:
            continue
        try:
            d = g["solve"](r[0], r[2], v)
        except Exception as e:  # a tree that cannot solve a row says so
            d = {"status": f"failed {type(e).__name__}: {e}"[:200]}
        print(json.dumps({"label": label, "form": form, "row": r[1], "variant": v, **d}), file=f, flush=True)
