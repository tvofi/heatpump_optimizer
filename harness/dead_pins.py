"""dead_pins.py <tree>: call the two functions of tests/guard_pins.py that nothing calls"""
import sys,os,ast; T=sys.argv[1]; os.chdir(T); sys.path[:0]=[T+'/tests',T+'/tests/hastub']
s=open('tests/guard_pins.py').read(); t=ast.parse(s); ns={'__name__':'dead','__file__':T+'/tests/guard_pins.py'}
pre=[n for n in t.body[:max(i for i,n in enumerate(t.body) if isinstance(n,ast.ImportFrom) and n.lineno<200)+1] if isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign,ast.Expr))]
for n in pre:
    try: exec(compile(ast.Module([n],[]),'pre','exec'),ns)
    except Exception as e: print('prelude skipped line',n.lineno,type(e).__name__)
for f in ('_r12_batch_e_kill36_pins','_r12_batch_e_v13_pins'):
    exec(compile(ast.Module([n for n in t.body if isinstance(n,ast.FunctionDef) and n.name==f],[]),f,'exec'),ns)
    try: r=ns[f](); print(f,len(r),'checks, false:',[k for k,v in r.items() if not v])
    except Exception as e: print(f,'raises',type(e).__name__,str(e)[:200])
