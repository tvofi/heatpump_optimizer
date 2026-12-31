"""Plant each fault in a copy of the head and run the step-speed pins of guard_pins (head's, and for one row the base's). argv: headtree basetree"""
import os,shutil,subprocess,sys; from concurrent.futures import ThreadPoolExecutor
H,B=map(os.path.abspath,sys.argv[1:3]); W=os.path.expanduser("~/mut"); rel="custom_components/heatpump_optimizer/zone_physics.py"; src=open(f"{H}/{rel}").read()
L="        (self.params, self.watch), self.emitter_factor = _own_copy(p), emitter_factor\n"
M={"none":("","",H),"stamp taken after the copy":(L,L+"        self.stamp = _stamp(p)\n",H),"stamp after the copy, the BASE's pins":(L,L+"        self.stamp = _stamp(p)\n",B),
"nothing copied":("copy.deepcopy(v) for n, v in held","v for n, v in held",H),"copied one level deep only":("copy.deepcopy(v) for n, v in held","copy.copy(v) for n, v in held",H),
"judged by kind (list, dict), not by hash":("type(v) not in _SCALARS and _editable(v)","isinstance(v, (list, dict))",H),"nothing watched":('*(n for n in inside if not n.startswith("_"))',"*()",H),
"caches watched":('*(n for n in inside if not n.startswith("_"))',"*inside",H),"everything but scalars copied":("not in _SCALARS and _editable(v)","not in _SCALARS",H),
"whole deep copy, as the base":("    held = p.__dict__.copy()","    held = copy.deepcopy(p).__dict__",H),"seen read from the live parameters":("self.seen = self.watch(self.params)","self.seen = self.watch(p)",H),
"parameters shared":("    own = object.__new__(type(p))\n    own.__dict__.update(held, **inside)\n","    own = p\n",H)}
PY="import sys;r=sys.argv[1];sys.path[:0]=[r+'/tests',r+'/tests/hastub',r+'/custom_components'];import guard_pins as g;d=g._step_speed_prepared_plant_pins();print('killed by' if not all(d.values()) else 'SURVIVES',[k[:70] for k,v in d.items() if not v])"
def one(kv):
    i,(k,(a,b,t))=kv; assert not a or src.count(a)==1,k; d=f"{W}/{i}"; shutil.rmtree(d,ignore_errors=True)
    ig=shutil.ignore_patterns("golden","mutation_ledger","closures_recorded","__pycache__","www")
    shutil.copytree(f"{t}/tests",d+"/tests",ignore=ig); shutil.copytree(f"{H}/custom_components",d+"/custom_components",ignore=ig); open(f"{d}/{rel}","w").write(src.replace(a,b) if a else src)
    r=subprocess.run([sys.executable,"-c",PY,d],capture_output=True,text=True,cwd=d); return k,(r.stdout or r.stderr).strip().split("\n")[-1]
with ThreadPoolExecutor(2) as e:
    for k,o in e.map(one,enumerate(M.items())): print(f"{k:42} {o}")
