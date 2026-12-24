import ast,subprocess,difflib
exec(open("move_check.py").read().split("print(\"left")[0])
P_="HeatPumpOptimizerCoordinator."
for a,c in ((P_+"_build_plan_views","plan_views"),("_apply_result_payload","solved_payload")):
    d=[l for l in difflib.unified_diff([x.strip() for x in ast.unparse(b[a]).splitlines()],[x.strip() for x in ast.unparse(n[c]).splitlines()],lineterm="",n=0) if not l.startswith(("---","+++","@@"))]
    print("=====",a,len(d)); print("\n".join(x[:400] for x in d))
x=ast.unparse(b[P_+"_build_data_dict"]).splitlines(); y=ast.unparse(h[P_+"_build_data_dict"]).splitlines()
print("===== _build_data_dict"); print("\n".join(l[:500] for l in difflib.unified_diff(x,y,lineterm="",n=3)))
