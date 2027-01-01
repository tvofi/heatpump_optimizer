"""Answers of two expensive, deterministic production calls, kept from a clean run (audit round 13, D3 twin).

The calls are sysid._simulate_slab_path and HeatPumpOptimizer.optimize. `D3MEMO_MODE=record`: the real call runs,
and its answer is filed under the sha1 of its pickled arguments (the optimizer itself included) with every line of
the package it executed. `use`: an answer is given back only when all of this holds, and the real call runs else:
  the arguments pickle to the same bytes; the mutated statement is none of the lines the answer's run executed, and
  sits inside a function that no import runs; every module and class the call can use holds the very objects it held
  when it was loaded (no test has patched one); the package on disk is the baseline's but for the mutant;
  the call wrote no log record, changed none of its arguments, and changed of the optimizer only whole attributes
  and of its model only `_` ones (scratch and keyed caches), which are put back with the answer, as is the solve's
  meter. Caches (lru_cache, the `_` attributes of a model and of its parameters) are emptied before a recorded call
  and left out of the key: the lines that fill them count as the call's own.
Loaded by a .pth of the venvs that have it; without D3MEMO in the environment it does nothing.
"""
import functools, hashlib, importlib.machinery, io, logging, operator, os, pickle, sys, threading, types

DIR = os.environ.get("D3MEMO")
MODE = os.environ.get("D3MEMO_MODE", "use")
PKG = "custom_components/heatpump_optimizer/"
TARGETS = {"sysid": ("_simulate_slab_path",), "optimizer": ("HeatPumpOptimizer.optimize",)}
STATS = {}
MUT = None              # (file, first line, last line), () for "never answer", None for no mutant
_sets, _off, _snap, _depth, _caches = {}, [], {}, threading.local(), []
_open, _dumps, _loads, _sha = open, pickle.dumps, pickle.loads, hashlib.sha1
LAZY = ("__annotations", "__annotate", "__warningregistry__", "__static_attributes__", "__firstlineno__", "__conditional", "__slotnames__")


def note(k):
    STATS[k] = STATS.get(k, 0) + 1


def set_mutant(file, first, last, inside):
    """This process and the ones it starts run the mutant of `file`."""
    global MUT
    MUT = (file, first, last) if inside else ()
    os.environ["D3MEMO_MUT"] = f"{file}:{first}:{last}" if inside else "off"


def _rel(path):
    k = path.rfind(PKG) if path else -1
    return path[k:] if k >= 0 else None


def _digests(d):
    out = {}
    for root, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x != "__pycache__"]
        for f in fs:
            if f.endswith(".py"):
                p = os.path.join(root, f)
                with _open(p, "rb") as h:
                    out[_rel(p)] = _sha(h.read()).hexdigest()
    return out


def _values(m):
    """What a module holds, and what each class made in it holds."""
    out = [v for k, v in list(vars(m).items()) if not k.startswith(LAZY)]
    for c in list(out):
        if isinstance(c, type) and c.__module__ == m.__name__:
            out += [v for k, v in list(vars(c).items()) if not k.startswith(LAZY)]
    return out


def _modules(files):
    return [m for n, m in list(sys.modules.items()) if "heatpump_optimizer" in n
            and (r := _rel(getattr(m, "__file__", None))) and (files is None or r in files)]


def _unpatched(files):
    for m in _modules(files):
        now = _values(m)
        then = _snap.get(id(m))
        if then is None:
            if getattr(getattr(m, "__spec__", None), "_initializing", False):
                return False
            _snap[id(m)] = now
        elif len(then) != len(now) or not all(map(operator.is_, then, now)):
            if os.environ.get("D3MEMO_SAY"):
                old = set(map(id, then))
                k = "patched " + m.__name__ + " " + repr([type(v).__name__ + " " + repr(v)[:60] for v in now if id(v) not in old])[:200]
                note(k)
            return False
    return True


def _meta():
    with _open(DIR + "/meta", "rb") as f:
        return _loads(f.read())


def _path(key):
    return f"{DIR}/{key[:2]}/{key}"


def _work():
    return next((m for n, m in list(sys.modules.items()) if n.endswith("heatpump_optimizer.work")), None)


def _bare(x):
    """A model or its parameters without the `_` attributes, a tuple of both kinds of field for the key."""
    return (type(x).__qualname__, {k: _bare(v) if k == "params" else v for k, v in vars(x).items() if k[:1] != "_"})


def _kinds(x):
    return type(x).__name__ in ("ThermalModel", "ThermalParameters")


def _plain(args):
    """The arguments for the key: a model's and its parameters' caches left out."""
    return [_bare(a) if _kinds(a) else a for a in args]


def _owner(o):
    return [(k, _bare(v) if _kinds(v) else v) for k, v in vars(o).items()]


def _key(name, args, kwargs):
    rest = (_owner(args[0]), args[1:]) if "." in name else _plain(args)
    return _sha(name.encode() + b"\0" + _dumps((rest, kwargs), 5)).hexdigest()


def _empty(x):
    """Empty the caches of a model or of its parameters, as a new one has them."""
    if type(x).__name__ == "ThermalModel":
        new = vars(type(x)(x.params))
        for k in [k for k in vars(x) if k[:1] == "_"]:
            if k in new:
                vars(x)[k] = new[k]
            else:
                del vars(x)[k]
        x = x.params
    for k in [k for k in vars(x) if k[:1] == "_" and k.endswith("_cache")]:
        del vars(x)[k]


def _live(args, kwargs):
    """The objects an answer refers to rather than holds: a name for each, from either run's arguments."""
    o = args[0]
    out = {"self": o, "inputs": kwargs.get("inputs")}
    for k, v in vars(o).items():
        if _kinds(v):
            out[k] = v
            if hasattr(v, "params"):
                out[k + ".params"] = v.params
    return out


class _Out(pickle.Pickler):
    def __init__(self, f, live):
        super().__init__(f, 5)
        self.names = {id(v): k for k, v in live.items() if v is not None}

    def persistent_id(self, o):
        return self.names.get(id(o))


class _In(pickle.Unpickler):
    def __init__(self, f, live):
        super().__init__(f)
        self.live = live

    def persistent_load(self, k):
        return self.live[k]


def _touches(ref):
    """Whether the mutated statement is one of the lines set `ref` names."""
    if ref not in _sets:
        with _open(f"{DIR}/sets/{ref}", "rb") as f:
            _sets[ref] = _loads(f.read())
    lines = _sets[ref].get(MUT[0], ())
    return any(n in lines for n in range(MUT[1], MUT[2] + 1))


def use(name, mod, real, files):
    method = "." in name

    @functools.wraps(real)
    def call(*args, **kwargs):
        if MUT == () or _off:
            note(name + " off")
            return real(*args, **kwargs)
        log = getattr(mod, "_LOGGER", None)
        if log is not None and log.isEnabledFor(10) or not _unpatched(files):
            note(name + " patched")
            return real(*args, **kwargs)
        try:
            with _open(_path(_key(name, args, kwargs)), "rb") as f:
                ref, body = _loads(f.read())
        except Exception:
            note(name + " miss")
            return real(*args, **kwargs)
        if MUT and _touches(ref):
            note(name + " mutant inside")
            return real(*args, **kwargs)
        note(name + " hit")
        if not method:
            return _loads(body)
        live = _live(args, kwargs)
        result, state, scratch, meter = _In(io.BytesIO(body), live).load()
        for k, v in state.items():
            object.__setattr__(args[0], k, v)
        for k, new in scratch.items():
            vars(live[k]).update(new)
        if meter is not None and (w := _work()):
            w._CURRENT.set(meter)
        return result
    return call


def record(name, mod, real):
    method = "." in name
    mon = sys.monitoring
    lines, names = {}, {}

    def line(code, n):
        f = code.co_filename
        r = names.get(f)
        if r is None:
            r = names[f] = _rel(f) or ""
        if r:
            lines.setdefault(r, set()).add(n)
        return mon.DISABLE

    @functools.wraps(real)
    def call(*args, **kwargs):
        log = getattr(mod, "_LOGGER", None)
        if getattr(_depth, "n", 0) or mon.get_tool(4) or log is not None and log.isEnabledFor(10) \
                or not _unpatched(None) or kwargs.get("inputs", mod) is not mod and kwargs["inputs"].start_time is None:
            note(name + " not recorded")
            return real(*args, **kwargs)
        try:
            key = _key(name, args, kwargs)
            before = {k: _dumps(v, 5) for k, v in _owner(args[0])} if method else {}
            given = _dumps((args[1:], kwargs), 5)
        except Exception:
            note(name + " does not pickle")
            return real(*args, **kwargs)
        if not _caches:
            for m in _modules(None):
                _caches.extend(v for v in list(vars(m).values()) if hasattr(v, "cache_clear"))
        for c in _caches:
            c.cache_clear()
        try:
            for a in (vars(args[0]).values() if method else args):
                if _kinds(a):
                    _empty(a)
        except Exception:
            note(name + " has a model of its own kind")
            return real(*args, **kwargs)
        logged = []
        handle = logging.Logger.handle
        logging.Logger.handle = lambda self, rec: (logged.append(rec), handle(self, rec))[1]
        lines.clear()
        _depth.n = 1
        mon.use_tool_id(4, "d3memo")
        mon.register_callback(4, mon.events.LINE, line)
        mon.restart_events()
        mon.set_events(4, mon.events.LINE)
        try:
            result = real(*args, **kwargs)
        finally:
            mon.set_events(4, 0)
            mon.free_tool_id(4)
            _depth.n = 0
            logging.Logger.handle = handle
        try:
            if logged or _dumps((args[1:], kwargs), 5) != given:
                note(name + " changes its surroundings")
                return result
            if method:
                state = {k: vars(args[0])[k] for k, v in _owner(args[0]) if before.get(k) != _dumps(v, 5)}
                if set(before) - set(vars(args[0])) or any(k[:1] != "_" for k in state):
                    note(name + " changes " + " ".join(sorted(k for k in state if k[:1] != "_")))
                    return result
                live, w = _live(args, kwargs), _work()
                scratch = {k: {a: b for a, b in vars(v).items() if a[:1] == "_"} for k, v in live.items()
                           if k not in ("self", "inputs")}
                f = io.BytesIO()
                _Out(f, live).dump((result, state, scratch, w._CURRENT.get() if w else None))
                body = f.getvalue()
            else:
                body = _dumps(result, 5)
            sets = _dumps({k: frozenset(v) for k, v in sorted(lines.items())}, 5)
            ref = _sha(repr(sorted((k, sorted(v)) for k, v in lines.items())).encode()).hexdigest()[:16]
            for p, b in ((f"{DIR}/sets/{ref}", sets), (_path(key), _dumps((ref, body), 5))):
                if not os.path.exists(p):
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    t = f"{p}.{os.getpid()}"
                    with _open(t, "wb") as f:
                        f.write(b)
                    os.replace(t, p)
            note(name + " recorded")
        except Exception as e:
            note(f"{name} answer does not pickle: {type(e).__name__}")
        return result
    return call


def _wrap(module):
    stem = module.__name__.rsplit(".", 1)[-1]
    here = os.path.dirname(module.__file__)
    if _rel(module.__file__) != PKG + stem + ".py":
        return
    meta = _meta()
    if _digests(here) != meta["digests"]:
        d = _digests(here)
        odd = {k for k in d.keys() | meta["digests"].keys() if d.get(k) != meta["digests"].get(k)}
        if not MUT or odd != {MUT[0]}:
            _off.append(1)
    for name in TARGETS[stem]:
        owner = module
        *cls, attr = name.split(".")
        for c in cls:
            owner = getattr(owner, c)
        real = vars(owner)[attr]
        setattr(owner, attr, record(name, module, real) if MODE == "record" else use(name, module, real, meta["files"]))


class _Finder:
    @staticmethod
    def find_spec(name, path=None, target=None):
        head, _, stem = name.rpartition(".")
        if stem not in TARGETS or not head.endswith("heatpump_optimizer"):
            return None
        spec = importlib.machinery.PathFinder.find_spec(name, path)
        if spec is None or spec.loader is None:
            return spec
        run = spec.loader.exec_module

        def exec_module(module):
            run(module)
            _wrap(module)
        spec.loader.exec_module = exec_module
        return spec


def prepare(tree):
    """The clean package's digests; the files the recorded answers used are added by `close`."""
    os.makedirs(DIR + "/sets", exist_ok=True)
    _write_meta(dict(digests=_digests(os.path.join(tree, PKG)), files=None))


def close():
    files = set()
    for f in os.listdir(DIR + "/sets"):
        with _open(f"{DIR}/sets/{f}", "rb") as h:
            files |= set(_loads(h.read()))
    _write_meta(dict(_meta(), files=files))


def _write_meta(m):
    with _open(DIR + "/meta.new", "wb") as f:
        f.write(_dumps(m, 5))
    os.replace(DIR + "/meta.new", DIR + "/meta")


if DIR:
    m = os.environ.get("D3MEMO_MUT")
    if m:
        a = m.rsplit(":", 2)
        MUT = () if m == "off" else (a[0], int(a[1]), int(a[2]))
    sys.meta_path.insert(0, _Finder)
