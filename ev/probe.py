import sys, os
sys.path[:0] = [os.path.abspath("tests/hastub"), os.path.abspath("tests")]
import harness  # noqa: F401  (same import path entities.py uses)
import numpy as _np
from heatpump_optimizer import entity as _entity_base
fails = []
def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else f" [{detail}]")); ok or fails.append(name)

class _FloatSub(float):
    pass


class _StrSub(str):
    pass


class _DictSub(dict):
    pass


class _ListSub(list):
    pass


_scrub_domain = [
    (1.5, 1.5, float), (float("inf"), None, type(None)), (float("-inf"), None, type(None)),
    (float("nan"), None, type(None)), (_FloatSub("inf"), None, type(None)),
    (_FloatSub(2.5), 2.5, _FloatSub), (_np.float64(_np.inf), None, type(None)),
    (_np.float64(2.0), 2.0, float), (_np.bool_(True), True, bool), (True, True, bool),
    (3, 3, int), ("x", "x", str), (_StrSub("y"), "y", _StrSub), (None, None, type(None)),
    ((1.5, float("nan")), (1.5, None), tuple),
    (_DictSub(k=float("inf")), {"k": None}, dict), (_ListSub([float("nan")]), [None], list),
    ({"a": [1, {"b": float("inf")}]}, {"a": [1, {"b": None}]}, dict),
]
_scrub_wrong = [
    repr(given)
    for given, want, kind in _scrub_domain
    if not (_entity_base._finite(given) == want and type(_entity_base._finite(given)) is kind)
]
check(
    "the finite scrub maps each exact type and a subclass of it as the isinstance chain does",
    not _scrub_wrong,
    ", ".join(_scrub_wrong),
)
_scrub_isinstance: list[int] = [0]


def _count_isinstance(frame, event, arg):
    if event == "c_call" and arg is isinstance:
        _scrub_isinstance[0] += 1


sys.setprofile(_count_isinstance)
try:
    _entity_base._finite({"a": [1.5, 2, "x", None, True, {"b": float("inf")}]})
finally:
    sys.setprofile(None)
check(
    "the finite scrub reaches no isinstance for plain floats, ints, strings, None, dicts and lists",
    _scrub_isinstance[0] == 0,
    f"{_scrub_isinstance[0]} isinstance call(s)",
)
f = _entity_base._finite
check("P: np.bool_ -> bool", type(f(_np.bool_(True))) is bool)
check("P: np.float64(1.5) -> float", type(f(_np.float64(1.5))) is float)
check("P: np.float32 -> float", type(f(_np.float32(21.0))) is float)
a = f(_np.array([[1.5, _np.inf], [_np.nan, 2.0]]))
check("P: ndarray -> nested list, non-finite None", a == [[1.5, None], [None, 2.0]] and type(a) is list and type(a[0]) is list, repr(a))
check("P: dict w/ numpy leaf", type(f({"x": _np.float64(2.0)})["x"]) is float)
check("P: tuple w/ nan", f((1.0, float("nan"))) == (1.0, None))
print("PROBE", "FAIL" if fails else "PASS", len(fails))
sys.exit(1 if fails else 0)
