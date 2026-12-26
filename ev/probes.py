"""probes.py TOOL: my own programs. true = the writes a person reads in the program."""
import sys

tool = sys.argv[1]
sys.path[:0] = [tool + "/tests", tool + "/tools/audit"]
import arch_score as A  # noqa: E402

H = A.HUB
EXTRA = """

def _off(fn, *args):
    return fn(*args)


def _off_kw(fn, **kw):
    return fn(**kw)


def _reads(cfg):
    return cfg.x


def _acc(fn=None, cfg=None):
    if fn is None:
        return _acc(_bump, cfg)
    return fn(cfg)


def _swap(a, b, cfg):
    a(cfg)
    return _swap(b, a, cfg)


def _pick(fns, cfg):
    for f in fns:
        f(cfg)


def _own(fn, cfg):
    fn(cfg)
    cfg.x = 1


def _ret(fn, cfg):
    fn(cfg)
    return cfg


def _dflt(cfg, fn=_bump):
    fn(cfg)


def _g(fn, cfg):
    def inner(c):
        fn(c)
    return inner


class _Box:
    def __init__(self, fn):
        self.fn = fn

    def go(self, cfg):
        self.fn(cfg)


def _obj(box, cfg):
    box.go(cfg)


def _late(fn, cfg):
    cb = lambda c: fn(c)
    _off(cb, cfg)


def _store(out, fn, cfg):
    out.append((fn, cfg))
"""
O = "object()"
CASES = [
    ("partial forwarder", f"functools.partial(_off, _bump)({H})", 1),
    ("partial forwarder, other job", f"functools.partial(_off, _bump)({O}); _off(_reads, {H})", 0),
    ("forwarder of a forwarder", f"_off(_off, _bump, {H})", 1),
    ("forwarder of a forwarder, other job", f"_off(_off, _bump, {O}); _off(_off, _reads, {H})", 0),
    ("star args", f"_off(*[_bump, {H}])", 1),
    ("star args tuple", f"a = (_bump, {H})\n_off(*a)", 1),
    ("keywords", f"_off_kw(_bump, cfg={H})", 1),
    ("recursion that fills the callable in", f"_acc(None, {H})", 1),
    ("two callables that change places", f"_swap(_reads, _bump, {H})", 1),
    ("a list of callables", f"_pick([_reads, _bump], {H})", 1),
    ("a list of callables, other job", f"_pick([_bump], {O}); _pick([_reads], {H})", 0),
    ("the forwarder itself writes", f"_own(_reads, {H})", 1),
    ("the forwarder itself writes, two jobs", f"_own(_reads, {H}); _own(_bump, {O})", 1),
    ("returned through a forwarder", f"c = _ret(_reads, {H})\nc.x = 2", 1),
    ("default callable", f"_dflt({H})", 1),
    ("returned nested def", f"_g(_bump, None)({H})", 1),
    ("returned nested def, two", f"_g(_reads, None)({O}); _g(_bump, None)({H})", 1),
    ("a box of a callable", f"_obj(_Box(_bump), {H})", 1),
    ("a box of a callable, other job", f"_obj(_Box(_bump), {O}); _obj(_Box(_reads), {H})", 0),
    ("lambda inside", f"_late(_bump, {H})", 1),
    ("lambda inside, other first", f"_late(_reads, {O}); _late(_bump, {H})", 1),
    ("bound method", f"_off(_Box(_bump).go, {H})", 1),
    ("conditional callable", f"_off(_reads if self.x else _bump, {H})", 1),
    ("kept in a list, run later", f"out = []\n_store(out, _bump, {H})\nfor f, c in out:\n    f(c)", 1),
]
for name, prog, true in CASES:
    got = A._sites(cycle=prog.replace("; ", "\n"), extra=EXTRA)
    print(f"{got}\t{true}\t{name}", flush=True)
