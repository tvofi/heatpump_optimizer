"""The names a ledger row's check expression may use: production modules, their source and the German labels.
One check: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s6/checkenv.py '<expression>'"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import atexit, functools, importlib, inspect, json, re, sys
from pathlib import Path
import resource, time
_PID = os.getpid()
@atexit.register
def _epilogue():
    """The contract's closing RESULT lines, once, in the parent process."""
    if os.getpid() != _PID: return
    t = time.thread_time()
    print(f"RESULT thread_factor={time.process_time() / t if t else 1.0:.3f} ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap} count")
sys.path[:0] = ["custom_components", "tests"]
CC = Path("custom_components/heatpump_optimizer")

def M(name):
    """A production module, e.g. M('optimizer')."""
    return importlib.import_module(f"heatpump_optimizer.{name}")

class _Const:
    def __getattr__(self, name): return getattr(M("const"), name)
K = _Const()

@functools.lru_cache(None)
def src(name):
    """A production file's code with comment lines dropped; name relative to the package."""
    text = (CC / name).read_text(encoding="utf-8")
    return "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#")) if name.endswith(".py") else text

def has(name, pattern): return re.search(pattern, src(name), re.S) is not None
def code(obj): return inspect.getsource(obj)

@functools.lru_cache(None)
def _flat(lang):
    out = {}
    def walk(d, p=""):
        for k, v in d.items():
            walk(v, f"{p}{k}/") if isinstance(v, dict) else out.__setitem__(p + k, v)
    walk(json.loads((CC / f"translations/{lang}.json").read_text(encoding="utf-8")))
    return out
def de(key): return _flat("de")[key]
def en(key): return _flat("en")[key]

@functools.lru_cache(None)
def _labels():
    keep = re.compile(r"(/data/|/menu_options/|/options/|/title$|/name$|/state/)")
    return {v for k, v in _flat("de").items() if keep.search(k)}
def label(text):
    """The text is exactly a German field, page, menu, option, entity or service name."""
    return text in _labels()

ENV = dict(M=M, K=K, src=src, has=has, code=code, de=de, en=en, label=label, re=re, json=json, Path=Path, CC=CC)
def run(expr): return bool(eval(expr, dict(ENV)))
if __name__ == "__main__":
    print(run(sys.argv[1]))
