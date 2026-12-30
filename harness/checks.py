"""checks.py SUB...: single checks of tests/features_plan.py by label, by plan_reds.py's closure, for a file that stops part-way. cwd = tree."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import plan_reds as PR, ast
ns=PR.fresh()
class R:
    def section(s,*a): pass
    def check(s,n,c,d=""): print("ok  " if c else "FAIL",n[:110],"|",str(d)[:600],flush=True)
ns["R"]=R()
for sub in sys.argv[1:]:
    for i in PR.find(sub):
        try: PR.closure(i,ns,PR.loads(PR.TOP[i])); exec(compile(ast.Module([PR.TOP[i]],[]),"p","exec"),ns)
        except Exception as e: print("ERR ",sub,type(e).__name__,e)
