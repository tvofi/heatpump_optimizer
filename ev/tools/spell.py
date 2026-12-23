"""Reviewer's probe: spellings the counters' docstrings claim, and close neighbours, one arm each."""
import sys, ast, pathlib
R=pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/"tests")); import structure as st
D=st.PACKAGE_DIR; head=hasattr(st,"live_census")
def arm(g,n,f):
    try: v=f()
    except Exception as e: v=f"ERR {type(e).__name__}: {e}"
    print(f"{g:10} {n:58} {v}")
P={"A","B"}
def c(src):
    t=ast.parse(src); return sorted(st.const_names_read(t,P) if head else st.const_names_read(t))
for n,s in {"from .const import A":"from .const import A\n","from . import const; const.A":"from . import const\nX=const.A\n",
 "import ...const as c":"import custom_components.heatpump_optimizer.const as c\nX=c.A\n",
 "import ...const (unaliased)":"import custom_components.heatpump_optimizer.const\nX=custom_components.heatpump_optimizer.const.A\n",
 "star":"from .const import *\nX=A\n","import package as h; h.const.A":"import custom_components.heatpump_optimizer as h\nX=h.const.A\n",
 "from custom_components import hpo; hpo.const.A":"from custom_components import heatpump_optimizer as h\nX=h.const.A\n",
 "import_module('.const').A":"import importlib\nc=importlib.import_module('.const',__package__)\nX=c.A\n",
 "getattr(const,'A')":"from . import const\nX=getattr(const,'A')\n"}.items(): arm("const",n,lambda:c(s))
C="class HeatPumpOptimizerCoordinator:\n    def w(self, d):\n        %s\n"
def w(b):
    p=st.Package([(D/"coordinator.py",ast.parse(C%b))]); return sorted(st.coordinator_writers(st.CoordinatorRoles(p)))
for b in ["self._a = 1","setattr(self,'_a',1)","object.__setattr__(self,'_a',1)","self.__setattr__('_a',1)","super().__setattr__('_a',1)","self.__dict__['_a'] = 1","vars(self)['_a'] = 1","self.__dict__.update(_a=1)","self.__dict__.update(dict(_a=1))","self.__dict__.update([('_a',1)])","self.__dict__ |= {'_a': 1}","vars(self).setdefault('_a',1)","self.__dict__.__setitem__('_a',1)","setattr(self,'_a',1) if d else None","self._a, self._b = 1, 2","self._a += 1","for self._a in d: pass","with d as self._a: pass"]: arm("writers",b,lambda:w(b))
def tl(s): return sorted(st.top_level_names(ast.parse(s)))
for n,s in {"unpack":"A,B=1,2\n","starred":"A,*B=1,2\n","if/else":"if x:\n A=1\nelse:\n B=1\n","TYPE_CHECKING else":"if TYPE_CHECKING:\n Z=1\nelse:\n A=1\n","try":"try:\n A=1\nexcept E:\n B=1\n","walrus":"f(A:=1)\n","for target":"for A in x:\n pass\n","assign in for body":"for i in x:\n A=1\n","assign in while body":"while x:\n A=1\n","def in for body":"for i in x:\n def A(): pass\n","match body":"match x:\n case 1:\n  A=1\n","with body":"with x:\n A=1\n"}.items(): arm("toplevel",n,lambda:tl(s))
if head:
  def nd(body):
    t=[(D/"sensor.py",ast.parse(body))]; p=st.Package(t); r=st.live_census(t,p,st.ReceiverTypes(p),ha_loaded=frozenset({"sensor"})); return "dead_sym=%s dead_nested=%s dead_cc=%s dead_m=%s"%([x[2] for x in r[0]],[x[2] for x in r[4]],[x[2] for x in r[3]],[x[2] for x in r[1]])
  for n,s in {"called nested":"def async_setup_entry():\n def n(): pass\n n()\n","uncalled nested":"def async_setup_entry():\n def n(): pass\n",
   "decorated nested (registration)":"def async_setup_entry(reg):\n @reg.add\n def n(): pass\n","nested passed as callback":"def async_setup_entry(h):\n def n(): pass\n h(n)\n",
   "param shadows top-level":"def used(): pass\ndef async_setup_entry(used):\n return used\n","ext import same member":"import numpy as np\nclass T:\n def clip(self): pass\ndef async_setup_entry():\n T(); return np.clip(1)\n",
   "same-name nested in two branches":"def async_setup_entry(x):\n if x:\n  def n(): return 1\n else:\n  def n(): return 2\n return n()\n",
   "nonlocal":"def async_setup_entry():\n v=0\n def n():\n  nonlocal v\n  v=1\n n(); return v\n",
   "nested class method uses closure fn":"def async_setup_entry():\n def h(): return 1\n class K:\n  def __call__(self): return h()\n return K()\n",
   "nested fn in lambda body":"def async_setup_entry():\n def h(): return 1\n return lambda: h()\n",
   "class const read by own class body":"class K:\n _A=1\n _B=_A+1\n def __init__(self): self.x=self._B\ndef async_setup_entry(): return K()\n",
   "const read via type(self)":"class K:\n _A=1\n def __init__(self): self.x=type(self)._A\ndef async_setup_entry(): return K()\n"}.items(): arm("census",n,lambda:nd(s))
