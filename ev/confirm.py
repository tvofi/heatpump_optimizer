"""Reviewer-built. argv: head enumerator, main enumerator, package. (1) the lazy import planted in __init__.py, where the
anchor is the package and the import really resolves; (2) heir-stored attribute on the union_heirs mutant; (3) a repair sketch."""
import sys,pathlib,tempfile
src=open(sys.argv[1]).read()
def mod(s):
    g={"__name__":"m","__file__":sys.argv[1]}; exec(compile(s,"m","exec"),g); return g
def one(s,old,new): assert s.count(old)==1,(s.count(old),old); return s.replace(old,new)
HEAD,MAIN=mod(src),mod(open(sys.argv[2]).read())
PUMP="async def record(h, v):\n    await h.async_call('n','s',v)\n"
P="class B:\n    async def planted(self):\n        await pump.record(self.hass, self._current_action['i'])\n"
def pk(g,init,m="",pump=PUMP):
    d=pathlib.Path(tempfile.mkdtemp()); (d/"__init__.py").write_text(init); (d/"m.py").write_text(m); (d/"pump.py").write_text(pump)
    return "listed" if "planted" in {r[2] for r in g["scan"](d)} else "NOT"
sk=one(src,"self.root.name not in str(a.value))","self.root.name not in str(a.value) and not str(a.value).startswith('.'))")
sk=one(sk,"        if name in self.open or any(","        if any('__getattribute__' in self.classes[c]['methods'] for c in lines):\n            return None\n        if name in self.open or any(")
sk=one(sk,"            into = _stored_into(unit)\n            if into:\n","            into = _stored_into(unit)\n            if into:\n                handed = {_name(c.func) for c in ast.walk(unit) if isinstance(c, ast.Call) and any(_stored_into(a) for a in c.args)}\n                self.open |= _strings([r['node'] for h in handed for r in self.by_name.get(h, ())])\n")
SK=mod(sk)
H,W=HEAD["_HELD"],HEAD["_WRITE"]; C=HEAD["CLEAN"]
I="import importlib\npump = importlib.import_module('.pump', __name__)\n"+P
D=C+H+W+"def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    w(vars(b))\n"
G=C+"class L2(Log):\n    def __getattribute__(self, n):\n        return Pump().record\nclass B:\n    def __init__(self):\n        self._x = L2()\n"+W
for n,a in (("lazy_import_in_init",(I,)),("dict_handed",("",D)),("getattribute",("",G))):
    print(f"{n:20} head={pk(HEAD,*a)} main={pk(MAIN,*a)} sketch={pk(SK,*a)}")
X=C+H+W+"class K(B):\n    def __init__(self):\n        self._x = Pump()\n"
MU=mod(one(src,"for c in {c for k in (key, *self.heirs(key)) for c in self.family(k)}:","for c in self.family(key):"))
print("heir_attr head",pk(HEAD,"",X),"union_heirs mutant",pk(MU,"",X))
print("sketch tree seams",len(SK["scan"](sys.argv[3])),"clean",len(SK["scan"](SK["fixture"]())),"shapes rc",SK["shapes"]())
import importlib
d=pathlib.Path(tempfile.mkdtemp()); (d/"pk1").mkdir(); (d/"pk1/__init__.py").write_text(I); (d/"pk1/pump.py").write_text(PUMP); sys.path.insert(0,str(d)); import pk1
print("runtime: pump is", pk1.pump.__name__)
