"""Reviewer's probes (reviewer-built). argv[1]: directory of n_stale_step_actuation.py. Each shape plants
one true stale write whose call the resolver must join or leave undecided; want +1 over the clean fixture."""
import sys, pathlib, tempfile
sys.path.insert(0, sys.argv[1])
import n_stale_step_actuation as M
if len(sys.argv)>2:
    import importlib.util as u; q=u.spec_from_file_location("h",sys.argv[2]); h=u.module_from_spec(q); q.loader.exec_module(h); M.CLEAN=h.CLEAN  # same fixture at both ends
S={
 # true writes reached through less usual spellings
 "inherited": "class B(A):\n    async def planted(self):\n        await self._pump.record(self._current_action['i'])\n",
 "override_writes": "    def go(self,v):\n        pass\n    def planted(self):\n        self.go(self._current_action)\nclass B(A):\n    async def go(self,v):\n        await self.hass.services.async_call('n','s',v)\n",
 "local_alias": "    async def planted(self):\n        p=self._pump\n        await p.record(self._current_action['i'])\n",
 "attr_union": "    def sw(self):\n        self._log=Pump()\n    async def planted(self):\n        await self._log.record(self._current_action['i'])\n",
 "attr_foreign": "    async def planted(self):\n        await self._log.record(self._current_action['i'])\ndef w(a):\n    a._log=Pump()\n",
 "attr_setattr": "    async def planted(self):\n        await self._log.record(self._current_action['i'])\ndef w(a):\n    setattr(a,'_log',Pump())\n",
 "class_attr": "class B(A):\n    _dev=Pump()\n    def off(self):\n        self._dev=Log()\n    async def planted(self):\n        await self._dev.record(self._current_action['i'])\n",
 "class_alias": "class L2(Log):\n    record=Pump.record\nclass B:\n    def __init__(self):\n        self._x=L2()\n    async def planted(self):\n        await self._x.record(self._current_action['i'])\n",
 "class_twice": "class Dup:\n    async def fire(self,v):\n        await self.hass.services.async_call('n','s',v)\nclass Dup(Dup):\n    pass\nclass B:\n    async def planted(self):\n        self._x=Dup()\n        await self._x.fire(self._current_action)\n",
 "partial_ctor": "class B:\n    def __init__(self,p=None):\n        self._x=p or Log()\n    async def planted(self):\n        await self._x.record(self._current_action['i'])\n",
 "super": "class B(Pump):\n    async def planted(self):\n        await super().record(self._current_action['i'])\n",
 "cls_static": "class B:\n    async def planted(self):\n        await Pump.record(self._pump,self._current_action['i'])\n",
 # a getter the undecided join turns into a writer, then a NEW direct write through it
 "getter_undecided_base": "    def power(self,thing):\n        thing.record(1)\n        return self._current_action['i']\n",
}
S["getter_undecided"]=S["getter_undecided_base"]+"    async def planted(self,thing):\n        await self.hass.services.async_call('n','s',self.power(thing))\n"
P_="    async def planted(self):\n        await self._x.record(self._current_action['i'])\n"
S.update({
 "dataclass_field": "@dataclass\nclass B:\n    _x: Log = None\n    def reset(self):\n        self._x=Log()\n"+P_+"def make():\n    return B(_x=Pump())\n",
 "object_setattr": "class B:\n    def __init__(self):\n        self._x=Log()\n        object.__setattr__(self,'_x',Pump())\n"+P_,
 "dict_update": "class B:\n    def __init__(self):\n        self._x=Log()\n        self.__dict__.update(_x=Pump())\n"+P_,
 "protocol_factory": "class Proto(Protocol):\n    def record(self,v): ...\nclass F:\n    @classmethod\n    def make(cls) -> Proto:\n        return Pump()\nclass B:\n    def __init__(self):\n        self._x=F.make()\n"+P_,
 "global_rebind": "def fire(v):\n    pass\nasync def real(h,v):\n    await h.async_call('n','s',v)\ndef swap():\n    global fire\n    fire=real\nclass B:\n    async def planted(self):\n        fire(self._current_action)\n",
 "match_capture": "import logging\nclass B:\n    async def planted(self,t):\n        match t:\n            case logging:\n                await logging.record(self._current_action['i'])\n",
 "alias_self": "class B:\n    def __init__(self):\n        self._x=Log()\n        me=self\n        me._x=Pump()\n"+P_,
})
def rows(x):
    d=tempfile.mkdtemp(); (pathlib.Path(d)/"m.py").write_text(M.CLEAN+x); return [r[2] for r in M.scan(d)]
print("clean",rows(""))
for k,v in S.items():
    r=rows(v); print(f"{k:22} {'listed' if 'planted' in r else '-- NOT listed'} {r}")
