p="d3memo.py"; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a)
    s=s.replace(a,b)
rep('''the call wrote no log record, changed none of its arguments, and changed of the optimizer only whole attributes,
  which are put back with the answer, as is the solve's meter.
''','''the call wrote no log record, changed none of its arguments, and changed of the optimizer only whole attributes
  and of its model only `_` ones (scratch and keyed caches), which are put back with the answer, as is the solve's
  meter. Caches (lru_cache, the `_` attributes of a model and of its parameters) are emptied before a recorded call
  and left out of the key: the lines that fill them count as the call's own.
''')
rep('''import functools, hashlib, importlib.machinery, logging, operator''','''import functools, hashlib, importlib.machinery, io, logging, operator''')
rep('''                a, b = set(map(id, then)), [v for v in now if id(v) not in set(map(id, then))]
                STATS.setdefault("patched", []).append((m.__name__, repr(b)[:200]))
''','''                old = set(map(id, then))
                k = "patched " + m.__name__ + " " + repr([type(v).__name__ + " " + repr(v)[:60] for v in now if id(v) not in old])[:200]
                note(k)
''')
rep('''def _key(name, args, kwargs):
    return _sha(name.encode() + b"\\0" + _dumps((args, kwargs), 5)).hexdigest()
''','''def _bare(x):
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
    return _sha(name.encode() + b"\\0" + _dumps((rest, kwargs), 5)).hexdigest()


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
''')
rep('''        result, state, meter = _loads(body)
        if method:
            for k, v in state.items():
                object.__setattr__(args[0], k, v)
''','''        if not method:
            return _loads(body)
        live = _live(args, kwargs)
        result, state, scratch, meter = _In(io.BytesIO(body), live).load()
        if True:
            for k, v in state.items():
                object.__setattr__(args[0], k, v)
            for k, new in scratch.items():
                vars(live[k]).update(new)
''')
rep('''            before = {k: _dumps(v, 5) for k, v in vars(args[0]).items()} if method else {}
''','''            before = {k: _dumps(v, 5) for k, v in _owner(args[0])} if method else {}
''')
rep('''        for c in _caches:
            c.cache_clear()
''','''        for c in _caches:
            c.cache_clear()
        for a in (vars(args[0]).values() if method else args):
            if _kinds(a):
                _empty(a)
''')
rep('''            state, meter = {}, None
            if method:
                state = {k: v for k, v in vars(args[0]).items() if before.get(k) != _dumps(v, 5)}
                if set(before) - set(vars(args[0])) or {"model", "config", "params"} & set(state):
                    note(name + " changes its model")
                    return result
                w = _work()
                meter = w._CURRENT.get() if w else None
            body = _dumps((result, state, meter), 5)
''','''            if method:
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
''')
open(p,"w").write(s)
