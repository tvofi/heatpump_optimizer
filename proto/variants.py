"""The start-trim variants, each a patch over a585cd63b7 (dispatch topic des-4859-start-trim).

head        the code as it is: the ceiling law priced in every descent.
trim:K      each start loses the draw whose heat a ceiling K kelvin lower refuses (one extra row per start).
drop        a start that any heat is refused from is not descended, unless every start is.
leak:S      the descents' batch refuses only 1-S of the excess; scores and the shipped plan keep the law. No second run.
free        leak:1 plus the check: a descent that ends where law and free value differ runs once more, under the law.
free-half   leak:0.5 with the same check.
latch       leak:1 until a descent and its polish end where law and free value differ; that start is then
            descended again under the law, and so is every later one of the same multi-start.
latch-all   latch, the two-zone continuation's own descent included (one more scalar walk per continuation).
"""
import numpy as np

note, leak, lower, seen = {}, [0.0], [0.0], []


def reset():
    note.clear()


def report():
    return dict(note)


def _count(key, by=1):
    note[key] = note.get(key, 0) + by


def same(law_value, x, memo):
    """The scalar walk under the law and the free descent's own value at ``x`` (its memo's) agree to the bit: the plan
    holds nothing the walk refuses. Not ``res.fun``: scipy's is another point's after a failed line search."""
    hit = memo.get(np.asarray(x, dtype=float).tobytes())
    _count("memo_miss", int(hit is None))
    return hit is not None and float(hit[0]) == law_value


def install(name, om, stress):
    import heatpump_optimizer.thermal_model as tm
    if name == "main":
        return
    law, limits = tm.direct_excess_kw, tm.direct_limits

    def excess(*a):
        over = law(*a)
        return over * (1.0 - leak[0]) if leak[0] else over

    def lowered(p, dt):
        ua, ceiling, sure = limits(p, dt)
        return ua, ceiling - lower[0], sure
    tm.direct_excess_kw, tm.direct_limits = excess, lowered
    kind, _, arg = name.partition(":")
    if kind == "head":
        return
    if kind in ("trim", "drop"):
        kernel = stress.SolverWork._batch_wrapped

        def capture(self, *a, **k):
            out = kernel(self, *a, **k)
            if seen and seen[-1] is None:
                w, power = k["weather"], np.asarray(k["power_matrix"])
                hum = w.humidity if w.humidity is not None else [None] * power.shape[1]
                cop = np.array([self.compute_cop(t, humidity=h) for t, h in zip(w.outdoor_temps, hum)])
                heat = tm.delivered_heat_kw(self.params, cop, power)
                seen[-1] = np.where(heat > 0, out["refused"] / np.where(heat > 0, heat, 1.0), 0.0)[0]
            return out
        stress.SolverWork._batch_wrapped = staticmethod(capture)
    plain = om._lbfgsb_run
    multi, restart = om._multi_start_minimize, om._lbfgsb_restart
    laws = {}

    state = {}

    def freed(batch_objective):
        def leaky(rows, *b, **kw):
            leak[0] = 1.0 if kind in ("free", "latch", "latch-all") else 0.5 if kind == "free-half" else float(arg)
            try:
                return batch_objective(rows, *b, **kw)
            finally:
                leak[0] = 0.0
        return leaky

    def run(objective, batch_objective, x0, bounds, args, maxiter, memo=None):
        if state.get("moving"):
            memo = {}
            res = plain(objective, freed(batch_objective), x0, bounds, args, maxiter, memo)
            if same(float(objective(res.x, *args)), res.x, memo):
                return res
            _count("latched"); state.update(held=True, memo={})
            memo = {}   # never the free half-price values
        if id(batch_objective) in laws:
            state["x0"] = np.array(x0, float)
            if state.get("held"):
                return plain(objective, laws[id(batch_objective)], x0, bounds, args, maxiter, state["memo"])
        return plain(objective, batch_objective, x0, bounds, args, maxiter, memo)

    def latched(best, objective, bounds, args, maxiter, batch_objective, memo=None):
        start = state["x0"]
        res = restart(best, objective, bounds, args, maxiter, batch_objective, memo)
        if state.get("held") or same(float(objective(res.x, *args)), res.x, memo):
            return res
        _count("latched"); state.update(held=True, memo={})
        first = om._lbfgsb_run(objective, batch_objective, start, bounds, args, maxiter)
        return restart(first, objective, bounds, args, maxiter, batch_objective)

    def multi_start(objective, candidates, bounds, args=(), maxiter=300, batch_objective=None, **k):
        if kind in ("trim", "drop"):
            kept = []
            for x in candidates:
                seen.append(None); lower[0] = float(arg or 0.0)
                batch_objective(np.asarray(x, float)[None, :], *args)
                lower[0] = 0.0
                share = seen.pop()
                if not share.any():
                    kept.append(x)
                    continue
                _count("starts_over")
                if kind == "trim":
                    lo = np.array([b[0] for b in bounds])
                    kept.append(np.maximum(x * (1.0 - share), lo))
            return multi(objective, kept or candidates, bounds, args, maxiter, batch_objective, **k)

        leaky = freed(batch_objective)
        laws[id(leaky)] = batch_objective
        state.clear()
        move = k.get("move_starts")
        if kind == "latch-all" and move:
            def moving(cands, budget):
                state["moving"] = True
                try:
                    return move(cands, budget)
                finally:
                    state["moving"] = False
            k["move_starts"] = moving
        return multi(objective, candidates, bounds, args, maxiter, leaky, **k)

    def checked(best, objective, bounds, args, maxiter, batch_objective, memo=None):
        res = restart(best, objective, bounds, args, maxiter, batch_objective, memo)
        score = float(objective(res.x, *args))
        if kind not in ("free", "free-half") or score == float(res.fun):
            return res
        _count("second_runs")
        held = om._lbfgsb_run(objective, laws[id(batch_objective)], np.asarray(res.x, float), bounds, args, maxiter, {})
        return held if float(objective(held.x, *args)) < score else res
    om._multi_start_minimize, om._lbfgsb_restart = multi_start, checked
    if kind in ("latch", "latch-all"):
        om._lbfgsb_run, om._lbfgsb_restart = run, latched
