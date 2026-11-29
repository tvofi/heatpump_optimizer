import ast,sys,re
sys.path.insert(0,'tests')
import case_select as cs
src=open(sys.argv[1]).read(); tree=ast.parse(src)
h,_,spans,t=cs.split(src,tree)
pat=sys.argv[2]
for s in spans:
    if re.search(pat,s.id):
        f=min([s.stmts[0].lineno]+[d.lineno for d in getattr(s.stmts[0],'decorator_list',[])]); l=s.stmts[-1].end_lineno
        print(f,l,s.id[:90])
