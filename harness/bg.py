import os,sys; sys.path.insert(0,os.getcwd()+"/tools/policy"); import budget_raise_gate as g
p="tests/structure_budgets.json"; b=g._show("HEAD^",p); print("base text read:",b is not None,"| raises named:",g.file_raises(p,b,g._show("HEAD",p)))
