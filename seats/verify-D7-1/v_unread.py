"""D7-s1-03. Metric: the finder's 19 members whose name has no load in the package, found in the compiled bytecode (LOAD_ATTR and string constants), not by the finder's AST walk.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/v_unread.py
Null: each owner's other fields. Also lists reads in tests/, the card and tools."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import vlib as V
import dataclasses, importlib, re
from pathlib import Path
M="""dhw_planner.DhwPlan.windows_learned fd_gradient._ThreadHandle.library optimizer.OptimizationResult.manual_pins_active optimizer.OptimizationResult.space_drivers
optimizer.OptimizationResult.store_flux optimizer.OptimizationResult.upper_slab_temp_trajectory optimizer.OptimizationResult.wood_temp_trajectory quiet_windows.QuietCompose.silent_dropped
solve_gate.SolveGate.recovered sysid.SysIdResult.sensor_drift_c_per_h emitter_learning.EmitterLearner._last_separable sysid.SystemIdentification._slab_fit_used thermal_model.ThermalModel._last_store_below_refused
thermal_model.ThermalModel._step_buffer_refused thermal_model.ThermalModel._step_dhw_draw_kw thermal_model.ThermalModel._step_dhw_floor_injected thermal_model.ThermalModel._step_dhw_refused
thermal_model.ThermalModel._step_store_below_refused thermal_model.ThermalModel._step_wood_refused""".split()
import dis
LOAD={"LOAD_ATTR","LOAD_METHOD","LOAD_SUPER_ATTR","IMPORT_FROM","DELETE_ATTR"}; got={}
def walk(co,f):
    ins=list(dis.get_instructions(co))
    for j,i in enumerate(ins):
        nx=next((x for x in ins[j+1:j+4] if x.opname!='EXTENDED_ARG'),None)
        if nx is not None and (nx.opname.startswith('CALL_KW') or nx.argval=='__static_attributes__'): continue   # keyword names, the class's own list
        if i.opname in LOAD and isinstance(i.argval,str): got.setdefault(i.argval,[]).append((f,i.positions.lineno))
        if isinstance(i.argval,(str,tuple)) and i.opname in("LOAD_CONST","RETURN_CONST"):
            for x in ([i.argval] if isinstance(i.argval,str) else i.argval):
                if isinstance(x,str) and len(x)<80:
                    for w in x.split("."): got.setdefault(w,[]).append((f,i.positions.lineno,"string"))
    for c in co.co_consts:
        if hasattr(c,"co_code"): walk(c,f)
for p,s in V.src().items(): walk(compile(s,str(p),"exec"),p.name)
# a class body stores each annotation's/attribute's name as a string and every class lists __static_attributes__; those name, they do not read
def reads(name): return [r for r in got.get(name,[]) if not (len(r)==3 and r[:2] in bodies)]
import ast
bodies=set()
for p,s in V.src().items():
    for c in ast.walk(ast.parse(s)):
        if isinstance(c,ast.ClassDef):
            bodies.add((p.name,c.lineno)); bodies|={(p.name,d.lineno) for d in c.decorator_list}
            bodies|={(p.name,l) for x in c.body if isinstance(x,ast.AnnAssign) for l in range(x.lineno,x.end_lineno+1)}
un=0; outside=0; notests=[]
ext=[p for g in ("tests/**/*.py","tests/**/*.mjs","tools/**/*.py","custom_components/**/*.js") for p in Path(".").glob(g) if p.is_file() and not p.name.startswith("._")]
txt={str(p):p.read_text(errors="ignore") for p in ext}
for m in M:
    mod,c,n=m.split("."); r=reads(n); un+=not r
    o=sorted({Path(f).name for f,s in txt.items() if re.search(r"\b"+n+r"\b",s)}); outside+=bool(o)
    if not o: notests.append(m)
    print("  ",m,"package reads:",r,"| named in:",o[:6])
V.R("members_checked",len(M)); V.R("unread_by_bytecode",un); V.R("named_by_tests_tools_or_card",outside); print("   named nowhere else:",notests); V.R("named_nowhere_else",len(notests))
O=importlib.import_module("heatpump_optimizer.optimizer").OptimizationResult
fs=[f.name for f in dataclasses.fields(O)]; z=[f for f in fs if not reads(f)]
V.R("OptimizationResult_fields",len(fs)); V.R("OptimizationResult_unread",len(z)); print("  ",z)
V.R("control_read_fields",len(fs)-len(z)); V.tail()
