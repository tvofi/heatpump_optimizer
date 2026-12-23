"""Reviewer-built, round 3 delta. argv: head enumerator, main enumerator. New siblings of the round-2 shapes;
each plants one true stale write. LOST: main's bare-name rule lists it and the head does not."""
import importlib.util as u, pathlib, sys, tempfile


def load(p, n):
    q = u.spec_from_file_location(n, p); m = u.module_from_spec(q); q.loader.exec_module(m); return m


M, O = load(sys.argv[1], "head"), load(sys.argv[2], "other")
H, W, F, C = M._HELD, M._WRITE, M._FIRE, M._CALL
PUMP = "async def record(h, v):\n    await h.async_call('n','s',v)\n"
L2 = "class B:\n    def __init__(self):\n        self._x = L2()\n" + W
S = {
    "dict_handed_method": H + W + "class P:\n    def w(self, d):\n        d['_x'] = Pump()\n    def v(self, b):\n        self.w(vars(b))\n",
    "dict_handed_async": H + W + "async def w(d):\n    d['_x'] = Pump()\nasync def v(b):\n    await w(b.__dict__)\n",
    "dict_handed_star": H + W + "def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    w(*[vars(b)])\n",
    "dict_handed_ior": H + W + "def w(d):\n    d |= {'_x': Pump()}\ndef v(b):\n    w(vars(b))\n",
    "dict_handed_other_module": H + W + "from . import deco\ndef v(b):\n    deco.w(vars(b))\n",
    "dict_handed_lambda": H + W + "w = lambda d: d.update(_x=Pump())\ndef v(b):\n    w(vars(b))\n",
    "dict_handed_walrus": H + W + "def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    if (d := vars(b)):\n        w(d)\n",
    "dict_handed_with": H + W + "def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    with ctx(vars(b)) as d:\n        w(d)\n",
    "dict_property": H + W + "class P:\n    def __init__(self, b):\n        self.b = b\n    @property\n    def d(self):\n        return vars(self.b)\ndef v(b):\n    P(b).d['_x'] = Pump()\n",
    "getattr_fallback": "class B:\n    def __getattr__(self, n):\n        return Pump()\n    def off(self):\n        self._x = Log()\n" + W,
    "getattribute_mixin": "class Mix:\n    def __getattribute__(self, n):\n        return Pump().record\nclass L2(Mix, Log):\n    pass\n" + L2,
    "getattribute_if": "class L2(Log):\n    if True:\n        def __getattribute__(self, n):\n            return Pump().record\n" + L2,
    "getattribute_setattr": "class L2(Log):\n    pass\nsetattr(L2, '__getattribute__', pick)\n" + L2,
    "init_subclass_swap": "class L0:\n    def __init_subclass__(cls):\n        cls.record = Pump.record\nclass L2(Log, L0):\n    pass\n" + L2,
    "own_callback_nested": F.replace("def fire(v)", "@callback\ndef fire(v)", 1) + "def install():\n    global callback\n    def callback(f):\n        return W().fire\n" + C,
    "own_callback_star": "from .deco import *\n" + F.replace("def fire(v)", "@callback\ndef fire(v)", 1) + C,
    "own_callback_alias": "from .deco import swap as callback\n" + F.replace("def fire(v)", "@callback\ndef fire(v)", 1) + C,
    "own_dataclass_call": "from .deco import swap as dataclass\n@dataclass(frozen=True)\nclass L2(Log):\n    pass\n" + L2,
    "lazy_import_getattr": "import sys\npump = sys.modules[__name__ + '.pump']\nclass B:\n    async def planted(self):\n        await pump.record(self.hass, self._current_action['i'])\n",
    "lazy_import_from": "from importlib import import_module\npump = import_module('.pump', __name__)\nclass B:\n    async def planted(self):\n        await pump.record(self.hass, self._current_action['i'])\n",
    "logger_method_patched": "import logging\nL = logging.getLogger(__name__)\nL.record = Pump().record\nclass B:\n    async def planted(self):\n        await L.record(self._current_action['i'])\n",
    "attr_ann_union": "class B:\n    def __init__(self, p):\n        self._x: Log | Pump = Log()\n    def on(self, p):\n        self._x = p\n" + W,
}
DECO = "def swap(c):\n    return Pump\ndef callback(f):\n    return W().fire\ndef w(d):\n    d['_x'] = Pump()\n"


def listed(X, x):
    d = pathlib.Path(tempfile.mkdtemp())
    for n, t in (("m", M.CLEAN + x), ("__init__", ""), ("pump", PUMP), ("deco", DECO)):
        (d / f"{n}.py").write_text(t)
    return "planted" in {r[2] for r in X.scan(d)}


lost = 0
for k, v in S.items():
    a, b = listed(M, v), listed(O, v); lost += b and not a
    print(f"{k:26} head={'listed' if a else 'NOT'} main={'listed' if b else 'NOT'}{'   <-- LOST' if b and not a else ''}")
print(f"clean fixture: head {len(M.scan(M.fixture()))}")
print(f"shapes={len(S)} lost={lost}")
