import sys, os, json, logging, functools, weakref, types
sys.path.insert(0, "tools/ci"); import blocks as B
S = B.Script("tests/features_actuation.py"); R = B.Runner(S)
import heatpump_optimizer, pkgutil, importlib
for m in pkgutil.walk_packages(heatpump_optimizer.__path__, "heatpump_optimizer."):
    try: importlib.import_module(m.name)
    except Exception as e: print("not imported", m.name, type(e).__name__)
R.run([i for i, b in enumerate(S.block) if b is None and i not in S.tail])
out = {}
for n, m in list(sys.modules.items()):
    if m is None or not (getattr(m, "__file__", None) or "").startswith(os.getcwd()): continue
    for k, v in vars(m).items():
        soft = "weak" if isinstance(v, (weakref.WeakKeyDictionary, weakref.WeakSet, weakref.WeakValueDictionary)) else "logger" if isinstance(v, logging.Logger) else "cache" if isinstance(v, functools._lru_cache_wrapper) else "function" if isinstance(v, types.FunctionType) else None
        if soft: out[f"{n}|{k}"] = soft
json.dump(out, open(os.path.expanduser("work/types.json"), "w")); print(len(out), "soft names")
