"""Which mutable objects an off-loop job shares with the coordinator. Imported by h2; not a harness."""
import dataclasses, types, collections, enum, datetime as _dt
import numpy as np

LEAF = (str, bytes, int, float, complex, bool, type(None), enum.Enum, _dt.datetime, _dt.date, _dt.timedelta, _dt.tzinfo,
        type, types.ModuleType, types.FunctionType, types.BuiltinFunctionType, types.MethodType, np.generic, range, frozenset)


def children(o):
    if isinstance(o, dict) or isinstance(o, types.MappingProxyType):
        return [(f"[{k!r}]", v) for k, v in o.items()]
    if isinstance(o, (list, tuple, set, collections.deque)):
        return [(f"[{i}]", v) for i, v in enumerate(o)]
    out = [(f".{k}", v) for k, v in getattr(o, "__dict__", {}).items()]
    for klass in type(o).__mro__:
        for s in getattr(klass, "__slots__", ()) or ():
            if isinstance(s, str) and s not in ("__dict__", "__weakref__") and hasattr(o, s):
                out.append((f".{s}", getattr(o, s)))
    return out


def mutable(o):
    if isinstance(o, np.ndarray):
        return o.flags.writeable
    if isinstance(o, (tuple, types.MappingProxyType)):
        return False
    p = getattr(type(o), "__dataclass_params__", None)
    return not (p and p.frozen)


def reach(root, skip=(), limit=400_000):
    """{id: (path, object)} of the mutable objects under `root`, breadth first; the objects are kept alive."""
    seen, todo, out = {id(root)}, collections.deque([("", root)]), {}
    hold = [root]
    while todo and len(seen) < limit:
        path, o = todo.popleft()
        for name, v in children(o):
            if isinstance(v, LEAF) or id(v) in seen or isinstance(v, skip):
                continue
            if type(v).__module__.split(".")[0] in ("asyncio", "_asyncio", "concurrent", "threading", "_thread", "weakref", "logging", "rig", "harness", "contextvars", "functools"):
                continue
            seen.add(id(v)); hold.append(v)
            if mutable(v):
                out[id(v)] = (path + name, v)
            if not isinstance(v, np.ndarray):
                todo.append((path + name, v))
    return out, hold
