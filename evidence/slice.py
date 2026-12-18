import sys, asyncio, pathlib, importlib
wt = pathlib.Path(sys.argv[1])
sys.path[:0] = [str(wt/"tests"), str(wt/"tests/hastub")]
src = (wt/"tests/entities.py").read_text()
a = src.index("class _A9Hass:")
b = src.index("leak under setup work in flight={_a9_leak_busy}\",", a)
b = src.index("\n)\n", b) + 3
import nightly_ha as _nightly
class R:
    @staticmethod
    def check(name, ok, detail=""):
        print(("ok  " if ok else "FAIL"), name, "|", detail); R.ok = bool(ok)
exec(compile(src[a:b], "slice", "exec"), {"asyncio": asyncio, "_nightly": _nightly, "R": R, "__name__": "slice"})
sys.exit(0 if R.ok else 1)
