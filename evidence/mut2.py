import ast,re,sys,yaml
root=sys.argv[1]
src=open(root+'/tests/entities.py').read(); yml=open(root+'/.github/workflows/tests.yml').read()
t=ast.parse(src); b=t.body
i=next(k for k,n in enumerate(b) if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='_CLOSURES_CAP')
names=lambda nm:[n.lineno for n in ast.walk(t) if isinstance(n,ast.Name) and n.id==nm and isinstance(n.ctx,ast.Store)]+[n.lineno for n in ast.walk(t) if isinstance(n,(ast.Import,ast.ImportFrom)) for a in n.names if (a.asname or a.name)==nm]
print('cap at',b[i].lineno,'_yaml bound',names('_yaml'),'_TESTS_YML bound',names('_TESTS_YML'))
code=compile(ast.Module(b[i:i+2],[]),'x','exec')
m=re.search(r'(?ms)^  closures:\n.*?(?=^  \S)',yml); job=m.group(0)
def run(label,j):
    out=[]
    class R: check=staticmethod(lambda n,ok,d='':out.append((ok,d)))
    exec(code,{'_yaml':yaml,'_TESTS_YML':yml.replace(job,j),'R':R}); print(label,out)
L='    timeout-minutes: 150\n'; assert job.count(L)==1
run('head',job)
for v in ('100','111','112','149','"150"','${{ 150 }}'): run(v,job.replace(L,f'    timeout-minutes: {v}\n'))
run('absent',job.replace(L,'')); run('step-only',job.replace(L,'').replace('    steps:\n','    steps:\n      - run: x\n        timeout-minutes: 150\n',1))
