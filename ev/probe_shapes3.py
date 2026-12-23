"""Reviewer-built, delta round, multi-module package. argv: head enumerator, main enumerator, package root.
Plants a true stale write per shape; then reports where the shipped package uses each lost construct."""
import sys, pathlib, tempfile, ast, collections
import importlib.util as u
def load(p,n):
    q=u.spec_from_file_location(n,p); m=u.module_from_spec(q); q.loader.exec_module(m); return m
M,O=load(sys.argv[1],"head"),load(sys.argv[2],"other")
H,W,F,C=M._HELD,M._WRITE,M._FIRE,M._CALL
PUMP="async def record(h, v):\n    await h.async_call('n','s',v)\n"
P="class B:\n    async def planted(self):\n        await pump.record(self.hass, self._current_action['i'])\n"
S={
"lazy_import_rel_name":"import importlib\npump = importlib.import_module('.pump', __name__)\n"+P,
"lazy_import_rel_kw":"import importlib\npump = importlib.import_module('.pump', package=__name__)\n"+P,
"lazy_import_rel_package":"import importlib\npump = importlib.import_module('.pump', __package__)\n"+P,
"lazy_import_from":"from importlib import import_module\npump = import_module('.pump', __name__)\n"+P,
"dict_handed":H+W+"def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    w(vars(b))\n",
"dunder_dict_handed":H+W+"def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    w(b.__dict__)\n",
"setattr_value":H+W+"import functools\ndef w(b):\n    functools.partial(setattr, b, '_x')(Pump())\n",
"setattr_alias":H+W+"put = setattr\ndef w(b):\n    put(b, '_x', Pump())\n",
"setattr_local_alias":H+W+"def w(b):\n    put = object.__setattr__\n    put(b, '_x', Pump())\n",
"getattribute":"class L2(Log):\n    def __getattribute__(self, n):\n        return Pump().record\nclass B:\n    def __init__(self):\n        self._x = L2()\n"+W,
"exec_const":H+"        exec('self._x = Pump()')\n"+W,
"own_callback":F+"def callback(f):\n    return Pump().record\n@callback\ndef fire2(v):\n    pass\n"+C.replace("fire(","fire2("),
"own_callback_used":"def callback(f):\n    return W().fire\n"+F.replace("def fire(v)","@callback\ndef fire(v)",1)+C,
"own_dataclass":"def dataclass(c):\n    return Pump\n@dataclass\nclass L2(Log):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n"+W,
"instance_dict_local":H+"        d = self.__dict__\n        d['_x'] = Pump()\n"+W,
}
def rows(X,x):
    d=pathlib.Path(tempfile.mkdtemp()); (d/"m.py").write_text(M.CLEAN+x); (d/"__init__.py").write_text(""); (d/"pump.py").write_text(PUMP); return {r[2] for r in X.scan(d)}
lost=0
for k,v in S.items():
    a,b="planted" in rows(M,v),"planted" in rows(O,v); lost+=(b and not a)
    print(f"{k:24} head={'listed' if a else 'NOT'} main={'listed' if b else 'NOT'}{'   <-- LOST' if b and not a else ''}")
print(f"shapes={len(S)} lost={lost}")
W_={"import_module","__getattribute__","exec","eval","setattr","__setattr__","__dict__","vars","partial"}
for p in sorted(pathlib.Path(sys.argv[3]).rglob("*.py")):
    t=ast.parse(p.read_text())
    for n in ast.walk(t):
        x=n.id if isinstance(n,ast.Name) else n.attr if isinstance(n,ast.Attribute) else n.name if isinstance(n,M.FUNCS) else None
        if x in W_: print("TREE",p.name,n.lineno,x)
    for n in t.body:
        if isinstance(n,M.FUNCS+(ast.ClassDef,)) and n.name in M.PLAIN_DECORATORS|{"dataclass"}: print("TREE own decorator",p.name,n.name)
