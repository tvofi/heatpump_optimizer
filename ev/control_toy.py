"""The gradient control's context manager, cut out of tests/optimality.py and driven on a small problem."""
import ast
import sys
import types
from contextlib import contextmanager
from unittest import mock

import numpy as np
import scipy
from scipy.optimize import minimize

src = open(sys.argv[1]).read()
fn = next(ast.get_source_segment(src, n) for n in ast.parse(src).body
          if getattr(n, "name", "") == "scipy_fd_control")
N = 96


def load(cap):
    ns = dict(contextmanager=contextmanager, mock=mock, SCIPY_MAXFUN=cap, N=N)
    exec("@contextmanager\n" + fn, ns)
    return ns["scipy_fd_control"]


def obj(x):
    return float(np.sum(100.0 * (x[1:] - x[:-1] ** 2) ** 2 + (1 - x[:-1]) ** 2))


seen = []


def scoped(f, x0, **kw):
    r = minimize(f, x0, **kw)
    seen.append((r.nfev, r.nit, r.message))
    return r


def ms(objective, starts, bounds, batch_objective=None, **kw):
    return [m._scoped_minimize(objective, s, jac=batch_objective, bounds=bounds,
                               method="L-BFGS-B", options={"maxiter": 500}) for s in starts]


m = types.SimpleNamespace(_scoped_minimize=scoped, _multi_start_minimize=ms)
b = [(-2, 2)] * N
s = [np.zeros(N)]
print("numpy", np.__version__, "scipy", scipy.__version__)
m._multi_start_minimize(obj, s, b)
print("no control, scipy default cap:", seen[-1])
for cap in (15000, 100):
    with load(cap)(m) as cut:
        m._multi_start_minimize(obj, s, b, batch_objective=lambda x: 1 / 0)
    print(f"control, SCIPY_MAXFUN={cap}: {seen[-1]} reported cut: {cut}")
print("restored:", m._scoped_minimize is scoped and m._multi_start_minimize is ms)
