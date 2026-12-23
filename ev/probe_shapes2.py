"""Reviewer-built, delta round. argv: classes dir, optional other enumerator (its scan on the head's fixture).
Each shape plants one true stale write; want `planted` listed, or the docstring's residue to name it."""
import sys, pathlib, tempfile
import importlib.util as u
def load(p,n):
    q=u.spec_from_file_location(n,p); m=u.module_from_spec(q); q.loader.exec_module(m); return m
M=load(sys.argv[1]+"/n_stale_step_actuation.py","head"); O=load(sys.argv[2],"other")
H,W,F,C=M._HELD,M._WRITE,M._FIRE,M._CALL
S={
"attr_tuple":H+"        self._x, self._y = Pump(), 1\n"+W,
"attr_for":H+"        for self._x in (Pump(),):\n            pass\n"+W,
"attr_walrus_alias":H+"        (me := self)._x = Pump()\n"+W,
"attr_chain":H+"        self._y = self._x = Pump()\n"+W,
"attr_ifexp":"class B:\n    def __init__(self, p):\n        self._x = Pump() if p else Log()\n"+W,
"attr_match_as":H+"    def m(self, t):\n        match t:\n            case Pump() as got:\n                self._x = got\n"+W,
"heir_attr":H+W+"class H(B):\n    def __init__(self):\n        self._x = Pump()\n",
"heir_class_attr":H+W+"class H(B):\n    _x = Pump()\n",
"heir_property":H+W+"class H(B):\n    @property\n    def _x(self):\n        return Pump()\n",
"nested_class_store":"class O:\n    class B:\n        def __init__(self):\n            self._x = Pump()\n        async def planted(self):\n            await self._x.record(self._current_action['i'])\n",
"mixin_attr":"class P0:\n    def __init__(self):\n        self._x = Pump()\nclass B(P0):\n    def off(self):\n        self._x = Log()\n"+W,
"sibling_mixin":"class B:\n    def off(self):\n        self._x = Log()\n"+W+"class P0:\n    def on(self):\n        self._x = Pump()\nclass H(P0, B):\n    pass\n",
"getattr_dunder":"class L2(Log):\n    def __getattribute__(self, n):\n        return Pump().record\nclass B:\n    def __init__(self):\n        self._x = L2()\n"+W,
"getattr_self":"class B:\n    def __getattribute__(self, n):\n        return Pump()\n    def off(self):\n        self._x = Log()\n"+W,
"import_in_fn":F+"class B:\n    async def planted(self):\n        from outside import w as fire\n        await fire(self._current_action)\n",
"import_in_fn_mod":"import logging\nclass B:\n    async def planted(self):\n        import pump as logging\n        await logging.record(self._current_action['i'])\n",
"try_import":"try:\n    import logging\nexcept ImportError:\n    from . import m as logging\nclass B:\n    async def planted(self):\n        await logging.record(self._current_action['i'])\n",
"def_twice":F+"async def fire(v):\n    await v.async_call('n','s',v)\n"+C,
"def_if":F+"if FAST:\n    async def fire(v):\n        await v.async_call('n','s',v)\n"+C,
"method_twice":"class B:\n    def go(self, v):\n        pass\n    async def go(self, v):\n        await self.hass.async_call('n','s',v)\n    async def planted(self):\n        await self.go(self._current_action)\n",
"lambda_param":F+"class B:\n    def planted(self):\n        return (lambda fire: fire(self._current_action))(self.w)\n",
"comp_target":F+"class B:\n    def planted(self):\n        return [fire(self._current_action) for fire in self.ws]\n",
"with_as_name":F+"class B:\n    async def planted(self):\n        with p() as fire:\n            await fire(self._current_action)\n",
"replace_ctor":"import dataclasses\n@dataclass\nclass B:\n    _x: Log\n"+W+"def r(b):\n    return dataclasses.replace(b, _x=Pump())\n",
"super_init":"class B(A):\n    def __init__(self):\n        super().__init__()\n        self._log = Pump()\n    async def planted(self):\n        await self._log.record(self._current_action['i'])\n",
"factory_instance":"class F:\n    def make(self):\n        return Pump()\nclass B:\n    def __init__(self):\n        self._f = F()\n        self._x = self._f.make()\n"+W,
"factory_module":"def mk():\n    return Pump()\nclass B:\n    def __init__(self):\n        self._x = mk()\n"+W,
"factory_two":"class F:\n    @classmethod\n    def make(cls, a):\n        if a:\n            return Log()\n        return Pump()\nclass B:\n    def __init__(self):\n        self._x = F.make(1)\n"+W,
"factory_heir":"class L1(Log):\n    @classmethod\n    def make(cls):\n        return cls()\nclass P1(L1):\n    async def record(self, v):\n        await self.hass.services.async_call('n','s',v)\nclass B:\n    def __init__(self):\n        self._x = P1.make()\n"+W,
"factory_heir_override":"class F:\n    @classmethod\n    def make(cls):\n        return Log()\nclass F2(F):\n    @classmethod\n    def make(cls):\n        return Pump()\nclass B:\n    def __init__(self):\n        self._x = F2.make()\n"+W,
"exec_store":H+"        exec('self._x = Pump()')\n"+W,
"type_params":F+"class B:\n    async def planted[fire](self):\n        await fire(self._current_action)\n",
"inherit_external":"import threading\nclass B(threading.Thread):\n    def __init__(self):\n        self._x = Pump()\n"+W,
"ann_only":"class B:\n    _x: Pump\n    def off(self):\n        self._x = Log()\n"+W,
"slots_setstate":H+"    def __setstate__(self, s):\n        self.__dict__.update(s)\n"+W+"def v(b):\n    b.__setstate__({'_x': Pump()})\n",
"dict_or":H+"        self.__dict__ |= {'_x': Pump()}\n"+W,
"attrgetter_set":H+W+"def w(b):\n    object.__setattr__(b, '_x', Pump())\n",
"partial_setattr":H+W+"import functools\ndef w(b):\n    functools.partial(setattr, b, '_x')(Pump())\n",
"module_dict":F+"import sys\ndef sw(w):\n    sys.modules[__name__].__dict__['fire'] = w.fire\n"+C,
"module_setattr":F+"import sys\ndef sw(w):\n    setattr(sys.modules[__name__], 'fire', w.fire)\n"+C,
"module_attr":F+"import sys\ndef sw(w):\n    sys.modules[__name__].fire = w.fire\n"+C,
"class_getitem_ctor":"class B:\n    def __init__(self):\n        self._x = Log[int]()\n        self._x = Pump[int]()\n"+W,
"init_subclass":"class L2(Log):\n    def __init_subclass__(cls):\n        cls.record = Pump.record\nclass L3(L2):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L3()\n"+W,
"metaclass_inherited":"class M0(Log, metaclass=Swap):\n    pass\nclass L2(M0):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n"+W,
"global_class":"def sw():\n    global Log\n    Log = Pump\nclass B:\n    def __init__(self):\n        self._x = Log()\n"+W,
"attr_del":H+"        del self._x\n    @property\n    def _x(self):\n        return Pump()\n"+W,
}
def rows(X,x):
    d=tempfile.mkdtemp(); (pathlib.Path(d)/"m.py").write_text(M.CLEAN+x); return {r[2] for r in X.scan(d)}
lost=0
for k,v in S.items():
    a,b="planted" in rows(M,v),"planted" in rows(O,v); lost+=(b and not a)
    print(f"{k:22} head={'listed' if a else 'NOT'} other={'listed' if b else 'NOT'}{'   <-- LOST' if b and not a else ''}")
print(f"shapes={len(S)} lost={lost}")
