"""Single-line PRODUCTION mutations, each run through the real tests/structure.py CLI on a hard-linked copy of the tree without macOS sidecars.
Metric: the rows whose printed value moves, and whether the ratchet passes.
Run: python3 $HOME/verify-D7-1/v_mutants.py <clean copy of the tree> <scratch dir> <name>...   (no name: list)"""
import ast, os, re, subprocess, sys, shutil
from pathlib import Path
B,W,names=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3:]
K="custom_components/heatpump_optimizer/"
def sub(a,b,n=1):
    def f(s):
        assert s.count(a)==n,(a,s.count(a)); return s.replace(a,b)
    return f
def respell(s):
    s2,n=re.subn(r'_view\("(_pipeline[\w.]+)"\)',r'property(lambda s: s.\1)',s); assert n==5; return s2
def inplace(s):
    C=next(c for c in ast.parse(s).body if isinstance(c,ast.ClassDef) and c.name=="HeatPumpOptimizerCoordinator"); w={}
    for f in C.body:
        if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)):
            for n in ast.walk(f):
                if isinstance(n,ast.Attribute) and isinstance(n.ctx,ast.Store) and ast.unparse(n.value)=="self": w.setdefault(n.attr,set()).add(f.name)
    one=sorted(k for k,v in w.items() if len(v)==1 and v=={"__init__"})[0]
    L=s.split("\n"); st=[n for n in ast.walk(C) if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=="self._external_heat.config"][0]
    print("in-place second writer of",one); L[st.end_lineno-1]+=f"; self.{one}[0] = 0"; return "\n".join(L)
M={"null":("coordinator.py",lambda s:s+"# nothing\n" if 0 else s),
"s1-01":("coordinator.py",lambda s:re.sub(r'getattr\(coord, "(_\w+)", None\)',r'cls._read(coord, "\1")',s)),
"s1-02":("dhw_planner.py",sub("    def initial_state(self) -> ThermalState: ...\n","    def initial_state(self) -> ThermalState: ...\n    @property\n    def params(self) -> object: ...\n")),
"s1-03":("optimizer.py",sub("    store_flux: np.ndarray | None = None\n","    store_flux: np.ndarray | None = None; zz_a: float = 0.0; zz_b: float = 0.0\n")),
"s1-04":("whatif.py",sub("h.initial_state, h.dt, h.comfort_targets)\n    paid","h.initial_state, h.dt, h.comfort_targets); planner and planner._dhw_shortfall\n    paid")),
"s1-72":("coordinator.py",sub("            return attrgetter(path)(coord)\n","            coord._zz_planted = 1; return attrgetter(path)(coord)\n")),
"s1-72-control":("coordinator.py",sub("        summaries: dict[str, Any] = {}\n        for name, read in cls","        summaries: dict[str, Any] = {}; coord._zz_planted = 1\n        for name, read in cls")),
"s1-73":("coordinator.py",respell),
"s1-75":("coordinator.py",inplace)}
if not names: print(*M); sys.exit()
def rows(d):
    r=subprocess.run([sys.executable,"tests/structure.py"],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True); o=r.stdout+r.stderr
    return r.returncode,{m[1]:m[2] for m in re.finditer(r"^\s+(?:ok|FAIL)\s+(\w+) (\d+) ",o,re.M)},o
ref=B.parent/"base.rows"
for n in names:
    d=W/n; shutil.rmtree(d,ignore_errors=True); subprocess.run(["cp","-al",str(B),str(d)],check=True)
    f,ch=M[n]; p=d/(K+f); s=p.read_text(); t=ch(s); assert n=="null" or t!=s; p.unlink(); p.write_text(t); ast.parse(t)
    rc,a,o=rows(d); (W/f"{n}.log").write_text(o)
    base={m[1]:m[2] for m in re.finditer(r"^\s+(?:ok|FAIL)\s+(\w+) (\d+) ",(B.parent/"base.log").read_text(),re.M)}
    print(f"RESULT mutant_{n}_rc={rc} code | moved: { {k:(base.get(k),v) for k,v in a.items() if base.get(k)!=v} } | rows {len(a)}/{len(base)}",flush=True)
    for l in o.splitlines():
        if "FAIL" in l or "Error" in l: print("    ",l[:240])
    shutil.rmtree(d)
