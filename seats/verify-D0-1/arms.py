"""Challenger arms of the verifier's harnesses: in-memory patches, each keeping production's own starts."""
import contextlib
from functools import partial
from unittest import mock
import numpy as np
import v2common as v
om = v.om
REAL, SMOOTH, BATCH = om._multi_start_minimize, om.peak_cost_smooth, om.peak_cost_batch


def _descend(width, keep, opt, scope, starts, dhw, descent):
    bounds, obj, batch, _ = scope
    pair = om._descent_pair(opt, obj, batch, descent)

    def move(cands, maxiter):
        opt._breach_width_k = width
        try:
            m = [np.asarray(om._lbfgsb_run(*pair, c, bounds, (dhw,), maxiter).x, float) for c in cands]
        finally:
            opt._breach_width_k = 0.0
        m = sorted(m, key=lambda x: pair[0](x, dhw))[:2]
        return [*m, *cands] if keep else m
    return REAL(pair[0], starts, bounds, args=(dhw,), maxiter=300, batch_objective=pair[1],
                free_batch=partial(pair[1], held=False), move_starts=move)


def cont(width=None, keep=True):
    """Continuation on the hot-water path; width 0 = the same extra descents on the sharp corner (control)."""
    return lambda: mock.patch.object(om, "_descend", partial(_descend, om._CONTINUATION_WIDTH_K if width is None else width, keep))


def cap(n):
    return lambda: mock.patch.object(om, "_RESOLVED_CANDIDATES", n)


def seam(extra):
    busy = [0]

    def run(obj, cands, bounds, *a, **k):
        if busy[0]:
            return REAL(obj, cands, bounds, *a, **k)
        busy[0] = 1
        try:
            return REAL(obj, [*cands, *extra(cands, bounds)], bounds, *a, **k)
        finally:
            busy[0] = 0
    return lambda: mock.patch.object(om, "_multi_start_minimize", run)


def more_starts(price):
    """The verifier's own six: price-ranked at 0.1, 0.5, 0.8, 1.3x the guess energy, level, and the cheapest half."""
    def extra(cands, bounds):
        lo, hi = np.array(bounds, float).T
        e, pr = float(np.sum(cands[0])), np.asarray(price, float)[:len(lo)]
        out = []
        for f in (.1, .5, .8, 1.3):
            x, left = np.zeros(len(lo)), e * f
            for i in np.argsort(pr, kind="stable"):
                x[i] = min(hi[i], max(left, 0)); left -= x[i]
            out.append(x)
        out += [np.full(len(lo), e / len(lo)), np.where(pr <= np.median(pr), 2 * e / len(lo), 0)]
        return [np.clip(x, lo, hi) for x in out]
    return seam(extra)


def hinge(smooth, polish):
    """Tariff arms: descend on the softened threshold and/or re-polish on the exact objective; the exact score picks."""
    @contextlib.contextmanager
    def arm():
        def run(obj, cands, bounds, args=(), maxiter=300, batch_objective=None, **k):
            best = REAL(obj, cands, bounds, args=args, maxiter=maxiter, batch_objective=batch_objective, **k)
            ends = [best]
            if smooth:
                w = om.DESCENT_HINGE_KW
                with mock.patch.object(om, "peak_cost_smooth", lambda a, b, c, h=None: SMOOTH(a, b, c, w)), \
                     mock.patch.object(om, "peak_cost_batch", lambda a, b, c, h=None: BATCH(a, b, c, w)):
                    ends.append(REAL(obj, cands, bounds, args=args, maxiter=maxiter, batch_objective=batch_objective, **k))
            if polish:
                lo, hi = np.array(bounds, float).T
                for e in list(ends):
                    for eps, ftol in ((1e-4, 1e-6), (1e-3, 1e-6), (1e-4, 1e-9)):
                        o = dict(maxiter=600, ftol=ftol, maxfun=40000)
                        x0 = np.clip(np.asarray(e.x, float), lo, hi)
                        if batch_objective is not None and om._bounds_supported_by_batch(bounds):
                            ends.append(om._scoped_minimize(om._fused_value_and_gradient(batch_objective, bounds, eps), x0, args=args,
                                                            jac=True, method="L-BFGS-B", bounds=bounds, options=o))
                        else:
                            ends.append(om._scoped_minimize(obj, x0, args=args, method="L-BFGS-B", bounds=bounds, options={**o, "eps": eps}))
            vals = [float(obj(np.asarray(e.x, float), *args)) for e in ends]
            j = int(np.argmin(vals))
            if j:
                best.x, best.fun = np.asarray(ends[j].x, float), vals[j]
            return best
        with mock.patch.object(om, "_multi_start_minimize", run):
            yield
    return arm


def clipped():
    def run(obj, cands, bounds, *a, **k):
        lo, hi = np.array(bounds, float).T
        return REAL(obj, [np.clip(np.asarray(c, float), lo, hi) for c in cands], bounds, *a, **k)
    return mock.patch.object(om, "_multi_start_minimize", run)
