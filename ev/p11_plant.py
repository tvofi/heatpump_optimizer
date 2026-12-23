"""P11 counter: the diff's own kind of move, with nothing improved. plant.py <src> <outdir>"""
import pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
src, out = map(pathlib.Path, sys.argv[1:3]); out.mkdir(exist_ok=True)
P="custom_components/heatpump_optimizer/"; C=P+"coordinator.py"; A=P+"arbiter_record.py"
tail="            await held.run_tail(self._async_step_tail)\n"; fld="    step_pending: bool = False\n"; meth="    async def run_tail("
F={"head":[], "assignment_back":[(C,tail,"            held.step_pending = await self._async_step_tail()\n")],
 "false_record_inline":[(A,fld,fld+"    applied: bool = False\n"),(C,tail,"            held.applied = True\n"+tail)],
 "false_record_in_method":[(A,fld,fld+"    applied: bool = False\n"),(A,meth,"    def note_applied(self) -> None:\n        self.applied = True\n\n"+meth),(C,tail,"            held.note_applied()\n"+tail)]}
def run(n):
    d=out/("p_"+n); shutil.copytree(src,d,symlinks=True,ignore=shutil.ignore_patterns("__pycache__","node_modules"))
    for f,o,w in F[n]:
        p=d/f; s=p.read_text(); assert s.count(o)==1,(n,o); p.write_text(s.replace(o,w))
    r=subprocess.run([sys.executable,"tools/audit/classes/ratchet.py","--class","P11"],cwd=d,capture_output=True,text=True)
    shutil.rmtree(d); return n+": "+" | ".join(l for l in (r.stdout+r.stderr).splitlines() if "RESULT" in l)
with ThreadPoolExecutor(2) as e:
    for l in e.map(run,F): print(l,flush=True)
