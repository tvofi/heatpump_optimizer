"""extra3.py TOOL: programs around the third round's rules. read, true, name."""
import sys

tool = sys.argv[1]
sys.path[:0] = [tool + "/tests", tool + "/tools/audit"]
import arch_score as A  # noqa: E402

H = A.HUB
EXTRA = """

def _run2(fn, cfg):
    return fn(cfg)


def _reads(cfg):
    return cfg.x


def _zz2(a, b, cfg):
    a(cfg)
    b(cfg)


def _pick(fns, cfg):
    for f in fns:
        f(cfg)


@dataclasses.dataclass
class _P:
    cb: object = None
    cfg: object = None


@dataclasses.dataclass
class _Child(_P):
    more: int = 0


@dataclasses.dataclass(frozen=True, slots=True)
class _Frozen:
    cb: object = None
    cfg: object = None


@dataclasses.dataclass
class _SetAttr:
    cb: object = None
    cfg: object = None

    def __setattr__(self, k, v):
        object.__setattr__(self, k, v)
        if k == "cfg" and self.cb:
            self.cb(v)


@dataclasses.dataclass
class _Called:
    cb: object = None

    def __call__(self, cfg):
        self.cb(cfg)


def _zzn(fn):
    def inner(g, c):
        g(c)
    return functools.partial(inner, fn)


def _wrap(p, cfg):
    p(cfg)
"""
O = "object()"
P = "functools.partial"
CASES = [
    ("dataclass then its field called", f"b = _P(_bump, {H})\nb.cb(b.cfg)", 1),
    ("inherited dataclass only keeps", f"_Child(_bump, {H})", 0),
    ("inherited dataclass then called", f"b = _Child(_bump, {H})\nb.cb(b.cfg)", 1),
    ("frozen dataclass then called", f"b = _Frozen(_bump, {H})\nb.cb(b.cfg)", 1),
    ("dataclass whose __setattr__ calls", f"_SetAttr(_bump, {H})", 1),
    ("dataclass that is callable", f"_Called(_bump)({H})", 1),
    ("partial of a callable dataclass", f"{P}(_Called(_bump), {H})()", 1),
    ("partial(callable dataclass) called with the hub", f"{P}(_Called(_bump))({H})", 1),
    ("dataclass in a list, run later", f"for b in [_P(_bump, {H})]:\n    b.cb(b.cfg)", 1),
    ("callable dataclass handed to the executor", f"await self.hass.async_add_executor_job(_Called(_bump), {H})", 1),
    ("partial with starred operands", f"{P}(*[_run2, _bump])({H})", 1),
    ("partial with starred rest", f"{P}(_run2, *[_bump])({H})", 1),
    ("partial with double star", f"{P}(_run2, **dict(fn=_bump))(cfg={H})", 1),
    ("partial of a nested def", f"_zzn(_bump)({H})", 1),
    ("partial through a forwarder", f"_wrap({P}(_run2, _bump), {H})", 1),
    ("partial through two forwarders", f"_run2({P}(_run2, {P}(_run2, _bump)), {H})", 1),
    ("partial in a dict", f"d = dict(a={P}(_run2, _bump))\nd['a']({H})", 1),
    ("partial in a list", f"for p in [{P}(_run2, _bump)]:\n    p({H})", 1),
    ("partial of a lambda", f"{P}(lambda f, c: f(c), _bump)({H})", 1),
    ("partial of a partial, three steps", f"a = {P}(_zz2, _reads)\nb = {P}(a, _bump)\nb({H})", 1),
    ("two callables in two parameters", f"_zz2(_reads, _bump, {H})", 1),
    ("two partials of one function, one with a reader", f"{P}(_run2, _bump)({O})\n{P}(_run2, _reads)({H})", 0),
    ("partial and direct call, other job", f"{P}(_run2, _bump)({O})\n_run2(_reads, {H})", 0),
    ("a partial of a reader over the hub", f"{P}(_run2, _reads)({H})", 0),
    ("list of a reader and a writer", f"_pick([_reads, _bump], {H})", 1),
]
for name, prog, true in [c for c in CASES if "_zz" in c[1]]:
    try:
        got = A._sites(cycle=prog, extra=EXTRA)
    except Exception as e:  # noqa: BLE001
        got = type(e).__name__ + ": " + str(e)[:80]
    print(f"{got}\t{true}\t{'DIFFERS ' if got != true else ''}{name}", flush=True)
