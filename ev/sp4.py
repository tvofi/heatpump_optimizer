"""sp4.py TOOL: spellings around the two new rules. want = hub writes the program really makes (or can make)."""
import sys
tool = sys.argv[1]
sys.path[:0] = [tool + "/tests", tool + "/tools/audit"]
import arch_score as A  # noqa: E402
H = A.HUB
EXTRA = '''

def _z_run(fn, cfg):
    return fn(cfg)


def _z_job(fn, args):
    return fn(*args)


def _z_self(fn, cfg, n=1):
    if n:
        return fn(fn, cfg, 0)
    cfg.x = 1


def _z_two(first, second, cfg):
    first(second, cfg)


class _ZRuns:
    def __set__(self, held, value):
        value(held.cfg)


@dataclasses.dataclass
class _ZField:
    cfg: object
    cb: object = dataclasses.field(default=_ZRuns())


@dataclasses.dataclass
class _ZOwn:
    cfg: object
    cb: object

    def _get(self):
        return None

    def _set(self, value):
        value(self.cfg)

    cb = property(_get, _set)


@dataclasses.dataclass
class _ZBase:
    cfg: object

    def __setattr__(self, name, value):
        object.__setattr__(self, name, value)
        if callable(value):
            value(self.cfg)


@dataclasses.dataclass
class _ZChild(_ZBase):
    cb: object = None


@dataclasses.dataclass
class _ZPlain:
    cb: object
    cfg: object = None
'''
OUT = "self.hass.async_add_executor_job"
rows = [
    ("executor runs the writer", 1, f"{OUT}(_bump, {H})"),
    ("executor runs a job with a tuple", 1, f"{OUT}(_z_job, _bump, ({H},))"),
    ("executor runs a job, a lambda", 1, f"{OUT}(_z_job, lambda c: _bump(c), ({H},))"),
    ("job in a job", 1, f"{OUT}(_z_job, _z_run, (_bump, {H}))"),
    ("same forwarder twice, nested", 1, f"{OUT}(_z_job, _z_job, (_bump, ({H},)))"),
    ("callable given behind itself", 1, f"{OUT}(_z_self, _z_self, {H})"),
    ("behind itself, in a tuple", 1, f"{OUT}(_z_job, _z_self, (_z_self, {H}))"),
    ("behind itself, in a list", 1, f"list(map(_z_self, [_z_self], [{H}]))"),
    ("behind itself, by keyword", 1, f"self.hass.run(_z_self, fn=_z_self, cfg={H})"),
    ("a partial of itself", 1, f"self.hass.run(functools.partial(_z_self, _z_self), {H})"),
    ("partial(f, f)(hub)", 1, f"functools.partial(_z_self, _z_self)({H})"),
    ("two callables, crossed", 1, f"self.hass.run(_z_two, _z_run, _bump, {H})"),
    ("a job with no hub", 0, f"{OUT}(_z_job, _bump, (object(),))"),
    ("a reader's job", 0, f"{OUT}(_z_job, _reads, ({H},))"),
    ("descriptor behind field(default=)", 1, f"_ZField({H}, _bump)"),
    ("property assigned", 1, f"_ZOwn({H}, _bump)"),
    ("__setattr__ inherited", 1, f"_ZChild({H}, _bump)"),
    ("a plain dataclass", 0, f"_ZPlain(_bump, {H})"),
]
A_src = getattr(A, "EXTRA", None)
for name, want, prog in rows:
    try:
        got = A._sites(cycle=prog, extra=EXTRA)
    except Exception as e:  # noqa: BLE001
        got = type(e).__name__ + ": " + str(e)[:80]
    print(f"{got}\t{want}\t{'DIFFERS ' if got != want else ''}{name}", flush=True)
