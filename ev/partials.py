"""partials.py TOOL: a forwarder bound in one step and called in another. Each program makes one hub write."""
import sys

tool = sys.argv[1]
sys.path[:0] = [tool + "/tests", tool + "/tools/audit"]
import arch_score as A  # noqa: E402

H = A.HUB
EXTRA = """

def _run2(fn, cfg):
    return fn(cfg)


def _run2r(cfg, fn):
    return fn(cfg)


def _off(fn, *args):
    return fn(*args)


class _Box:
    def __init__(self, fn):
        self.fn = fn

    def go(self, cfg):
        self.fn(cfg)


def _made(fn):
    return functools.partial(_run2, fn)
"""
for name, prog in [
    ("control: the direct call", f"_bump({H})"),
    ("control: partial of the writer", f"functools.partial(_bump, {H})()"),
    ("control: the forwarder in one step", f"_run2(_bump, {H})"),
    ("control: partial binds both", f"functools.partial(_run2, _bump, {H})()"),
    ("the callable bound, then the hub", f"functools.partial(_run2, _bump)({H})"),
    ("the hub bound, then the callable", f"functools.partial(_run2r, {H})(_bump)"),
    ("the callable bound by keyword", f"functools.partial(_run2r, fn=_bump)({H})"),
    ("through *args", f"functools.partial(_off, _bump)({H})"),
    ("bound in one line, called in the next", f"run = functools.partial(_run2, _bump)\nrun({H})"),
    ("the partial handed to the executor", f"await self.hass.async_add_executor_job(functools.partial(_run2, _bump), {H})"),
    ("the partial returned by a helper", f"_made(_bump)({H})"),
    ("the partial kept on an object", f"_Box(functools.partial(_run2, _bump)).go({H})"),
]:
    print(f"{A._sites(cycle=prog, extra=EXTRA)}\t{name}", flush=True)
