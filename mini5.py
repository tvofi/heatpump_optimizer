import os,sys,shutil,subprocess,tempfile,ast
from concurrent.futures import ThreadPoolExecutor
src=open(os.environ["HOME"]+"/h/mut2.py").read(); exec(src[:src.index("want=")])
t=ast.parse(open(f"{T}/tests/guard_pins.py").read()); lines=open(f"{T}/tests/guard_pins.py").read().splitlines()
fn=[n.name for n in t.body if isinstance(n,ast.FunctionDef) and not n.args.args and n.name!="main" and any(k in "\n".join(lines[n.lineno-1:n.end_lineno]) for k in("quarter_zones","zone_draws_kw","_valve_draw_circuits","valve_hold_temperature","valve_charge_demand","zl.carried","_drawing_circuits"))]
print(fn)
R5=f'''
import sys; sys.path[:0]=["tests/hastub","tests","custom_components"]
import guard_pins as g
bad=[]
for n in {fn!r}:
    try: bad+=[n+": "+k for k,v in getattr(g,n)().items() if not v]
    except Exception as e: bad.append(n+" raises "+type(e).__name__+str(e)[:80])
print(len(bad),[b[:150] for b in bad[:3]])
'''
def go(m):
    d=tempfile.mkdtemp(dir=H+"/h"); [shutil.copytree(f"{T}/{x}",f"{d}/{x}",ignore=shutil.ignore_patterns("mutation_ledger","__pycache__")) for x in("custom_components","tests")]
    q=f"{d}/{P}{m[1]}"; s=open(q).read(); assert m[2] is None or s.count(m[2])==1,m; open(q,"w").write(s if m[2] is None else s.replace(m[2],m[3]))
    r=subprocess.run([sys.executable,"-c",R5],cwd=d,capture_output=True,text=True,timeout=200); shutil.rmtree(d); return f"{m[0]} | {r.stdout.strip() or r.stderr[-300:]}"
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,[("no mutant","const.py",None,None)]+[m for m in M if m[0].startswith(("quarter","valve draw","carried")) and m[2]!='np.where(on_slab, slab[zone], air[zone])']): print(r,flush=True)
