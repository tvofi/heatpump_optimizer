"""probe.py SCRIPT OUT: which top-level statement leaves which state outside the script changed (deep), and which writes files. Cost of looking."""
import sys, os, json, time, types, random, logging, collections, functools, weakref
sys.path.insert(0, os.path.join(os.getcwd(), "tools/ci")); import blocks as B
root = os.getcwd()
SC = (type(None), bool, int, float, complex, str, bytes)
def deep(o, seen, budget, d=0):
    if isinstance(o, SC): return hash((type(o).__name__, repr(o) if isinstance(o, float) else o))
    if id(o) in seen: return id(o)
    seen.add(id(o)); budget[0] += 1
    if d > 40: budget[1] += 1; return id(o)
    k = type(o)
    if isinstance(o, types.ModuleType): return id(o)
    if isinstance(o, functools._lru_cache_wrapper): return hash((id(o), o.cache_info().currsize))
    if isinstance(o, types.FunctionType):
        c = o.__closure__ or ()
        cells = []
        for x in c:
            try: cells.append(deep(x.cell_contents, seen, budget, d+1))
            except ValueError: cells.append(0)
        return hash((id(o), id(o.__code__), tuple(cells), deep(o.__defaults__, seen, budget, d+1), deep(o.__dict__, seen, budget, d+1)))
    try:
        if k.__module__ == "numpy" and hasattr(o, "tobytes"): return hash(o.tobytes()) if o.dtype != object else id(o)
        if isinstance(o, (dict, weakref.WeakKeyDictionary, weakref.WeakValueDictionary, types.MappingProxyType)):
            return hash((k.__name__, tuple((deep(a, seen, budget, d+1), deep(b, seen, budget, d+1)) for a, b in list(o.items()))))
        if isinstance(o, (list, tuple, collections.deque)): return hash((id(k), tuple(deep(x, seen, budget, d+1) for x in list(o))))
        if isinstance(o, (set, frozenset, weakref.WeakSet)): return hash((id(o), len(o), sum(deep(x, seen, budget, d+1) for x in list(o)) if len(o) < 500 else 0))
        if isinstance(o, type):
            if not (getattr(sys.modules.get(o.__module__), "__file__", "") or "").startswith(root): return id(o)
            return hash((id(o), tuple((a, deep(b, seen, budget, d+1)) for a, b in list(vars(o).items()) if a not in ("__dict__", "__weakref__", "__doc__", "_abc_impl"))))
        i = getattr(o, "__dict__", None)
        if isinstance(i, dict): return hash((id(o), tuple((a, deep(b, seen, budget, d+1)) for a, b in list(i.items()))))
    except Exception: budget[1] += 1
    return id(o)
def look():
    s, b, walked = {}, [0, 0], set()
    for n, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None) or ""
        if m is None or n == "__main__" or n == "blocks" or not f.startswith(root): continue
        for k, v in list(vars(m).items()):
            if k.startswith("__") or isinstance(v, types.ModuleType): continue
            s[f"{n}|{k}"] = deep(v, walked, b)
    for k, v in os.environ.items(): s["env|" + k] = v
    s["cwd"] = os.getcwd(); s["path"] = tuple(sys.path); s["random"] = hash(random.getstate())
    if "numpy" in sys.modules: 
        import numpy; s["npseed"] = hash(numpy.random.get_state()[1].tobytes()); s["nperr"] = repr(numpy.geterr())
    s["loglevels"] = hash(tuple(sorted((n, l.level, l.disabled, len(l.handlers), l.propagate) for n, l in logging.root.manager.loggerDict.items() if isinstance(l, logging.Logger)))); s["rootlog"] = (logging.root.level, len(logging.root.handlers), logging.root.manager.disable)
    for mod in B.STDLIB_PATCHED:
        for k, v in list(vars(sys.modules[mod]).items()) if mod in sys.modules else (): s[f"std|{mod}|{k}"] = id(v)
    return s, b
S = B.Script(sys.argv[1]); R = B.Runner(S); files = []; on = [False]
def hook(e, a):
    if on[0] and e in ("open", "os.mkdir", "os.rename", "os.remove", "os.rmdir", "os.link", "os.symlink", "shutil.rmtree", "subprocess.Popen", "socket.connect", "os.chdir"):
        if e != "open" or (isinstance(a[1], str) and set(a[1]) & set("wax+")) or (a[1] is None and a[2] & (os.O_WRONLY | os.O_RDWR)): files.append((e, str(a[0])[:80]))
sys.addaudithook(hook)
state, left, cost, hist = {}, [], 0.0, []
log = open(sys.argv[2] + "l", "w"); state, _ = look()
import gc
out, hint = sys.argv[2], json.load(open(sys.argv[3]))["seconds"]
SLOW = 0.05
rec, k, of = json.load(open(sys.argv[3])), *map(int, sys.argv[4].split("/"))
keep, mine = B.Links(S, rec).lanes(of)[k - 1]; order = sorted(keep); mine = set(mine)
def before(i):
    global state
    if hint[i] >= SLOW and S.block[i] in mine: gc.collect(); state, _ = look()
    files.clear(); on[0] = True
def after(i):
    on[0] = False
    if hint[i] < SLOW or S.block[i] not in mine: return
    gc.collect(); now, b = look()
    ch = [[k, str(state.get(k, "-"))[:24], str(now.get(k, "-"))[:24]] for k in state.keys() | now.keys() if state.get(k, "-") != now.get(k, "-")]
    print(json.dumps([i, S.block[i], S.nodes[i].lineno, ch, sorted(set(files)), R.seconds[i]]), file=log, flush=True)
R.run(order, before, after)
json.dump({"seconds": R.seconds, "rc": R.rc}, open(out, "w"))
