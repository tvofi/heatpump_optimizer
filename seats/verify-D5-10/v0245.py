"""v0245.py: own numbers for D5-s10-02, -04, -05. Run from the baseline root: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-10/v0245.py
02: the six guarded pins' truth when the named production module is an EMPTY object (a pin that stays True tests nothing); control: entry_config pin on the same empty object must raise/fail.
04: dis: loads of `space_flow_val` in _r3_2z_parity, and loads of `_lay` outside the failure list; control: `ef`, `_two`.
05: forbidding sentences broken by the grants one prompt template carries, over every .claude/workflows file."""
import ast,dis,glob,re,types,numpy as np
from types import SimpleNamespace as N
g=ast.parse(open("tests/guard_pins.py").read()); E=N(); env=dict(dl=E,topo=E,aw=E,eh=E,cf=E,ec=E,vs=E,np=np,SimpleNamespace=N); ok=0;tot=0
def ev(e): return eval(compile(ast.Expression(e),"p","eval"),env)
for n in ast.walk(g):
    if isinstance(n,ast.Assign):
        t=ast.unparse(n.targets[0]); s=ast.unparse(n.value)
        if t.startswith("(c_held"): env.update(zip(("c_held","c_comf","c_mold"),ev(n.value)))
for n in ast.walk(g):
    if isinstance(n,ast.Assign):
        t=ast.unparse(n.targets[0])
        for k in("comfort_floor floor_series","dhw_learning draw table","topology emitter_kind","away margin helper","external_heat tank margin","_comfort_band clamp"):
            if k in t: tot+=1; r=bool(ev(n.value)); ok+=r; print("  empty module ->",r,t)
        if "entry_config two_zone_configured" in t:
            try: c=ev(n.value)
            except AttributeError as e: c="raises AttributeError"
            print("  control entry_config ->",c)
f=next(n for n in ast.walk(g) if isinstance(n,ast.If) and ast.unparse(n.test)=="vs_fn is not None" and "v_eq" in ast.unparse(n)); env["vs_fn"]=getattr(E,"wood_valve_position",None)
exec(compile(ast.Module([f],[]),"p","exec"),env); tot+=1; ok+=env["vs_ok"]; print("  empty module ->",env["vs_ok"],"wood_valve_position")
print(f"RESULT pins_true_on_empty_module={ok} of {tot} pins")
c=compile(open("tests/features_model.py").read(),"f","exec")
p=next(k for k in c.co_consts if isinstance(k,types.CodeType) and k.co_name=="_r3_2z_parity")
cnt=lambda code,name:sum(1 for i in dis.get_instructions(code) if i.opname.startswith("LOAD") and (i.argval==name or isinstance(i.argval,tuple) and name in i.argval))
print("  loads: space_flow_val",cnt(p,"space_flow_val"),"ef (control)",cnt(p,"ef"),"| module _lay",cnt(c,"_lay"),"_two (control)",cnt(c,"_two"))
print(f"RESULT unread_case_inputs={(cnt(p,'space_flow_val')==0)+(cnt(c,'_lay')<=1)} cases")
v=0
for w in sorted(glob.glob(".claude/workflows/*")):
    s=open(w,errors="replace").read(); d=dict(re.findall(r"const (GH_\w+) = `([^`]*)`",s))
    for l in re.findall(r"const mergePrompt.*",s):
        have=set(re.findall(r"\$\{(GH_\w+)\}",l)); b=("Never together with the merge grant" in d.get("GH_WRITE","") and {"GH_WRITE","GH_MERGE"}<=have)+("Do not hold the read grant" in d.get("GH_MERGE","") and {"GH_READ","GH_MERGE"}<=have); v+=b; print("  ",w,sorted(have),"broken sentences",b)
print(f"RESULT broken_grant_sentences={v} sentences")
