"""The quick-solve checks alone: guard_pins' function and features_plan's section, on tree argv[1]; prints the red ones."""
import sys,os
T=sys.argv[1]; os.chdir(T); sys.path[:0]=[T+"/tests/hastub",T+"/custom_components",T+"/tests"]
import io,contextlib
red=[]; n=0
with contextlib.redirect_stdout(io.StringIO()):
    import guard_pins as g
    try:
        r=g._r13_quick_solve_pins(); n+=len(r); red+=["P "+k for k,v in r.items() if not v]
    except Exception as e: red.append("P raises "+repr(e)[:80])
    if len(sys.argv)>2:
        try: ok=g._r12_4952_optimizer_solve_pins(); red+=["O "+k for k,v in ok.items() if not v]; n+=len(ok)
        except Exception as e: red.append("O raises "+repr(e)[:80])
    src=open("tests/features_plan.py").read(); s=src[src.index('R.section("R13-QUICK-SOLVE'):src.index('sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)")')]
    class Rr:
        def section(s,*a): pass
        def check(s,name,ok,*a):
            global n; n+=1
            if not ok: red.append("F "+name+" "+str(a)[:90])
    ns={"R":Rr(),"__name__":"x"}
    exec("import numpy as np\nfrom unittest import mock\nfrom dataclasses import replace\nfrom datetime import datetime,timedelta\n",ns)
    try: exec(s,ns)
    except Exception as e: red.append("F raises "+repr(e)[:80])
print(n,"checks, red",len(red)); [print("  RED",x[:170]) for x in red]
