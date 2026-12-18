import ast,re,sys,time,multiprocessing as mp0
mp=mp0.get_context("fork")
sys.path.insert(0,'tools/audit/seat')
def pat(path,key,flags=0):
    for n in ast.walk(ast.parse(open(path).read())):
        if isinstance(n,ast.Call) and getattr(n.func,'attr','') in('compile','search') and n.args and isinstance(n.args[0],ast.Constant) and isinstance(n.args[0].value,str) and key in n.args[0].value:
            return re.compile(n.args[0].value,flags)
P={'80':pat('tests/entities.py','(?:node|python3?)',re.M),'81':pat('tests/entities.py','nightly_ha=false'),'78':pat('tools/audit/seat/seat_gen.py','Antigravity')}
G={'80':[lambda n:'node\t-'+'!\x7f-'*n+'#', lambda n:'node\t-'+'!x7f-'*n+'#'],
   '81':[lambda n:'git diff --quiet "$BASE"..."$HEAD" -- \\\n'+'\t\x7f! \\\n'*n+'#', lambda n:'git diff --quiet "$BASE"..."$HEAD" -- \\\n'+'\tx7f! \\\n'*n+'#'],
   '78':[lambda n:'/Antigravity.app/Contents/'+'!/'*n+'#', lambda n:'/Antigravity.app/Contents/'+'!/'*n+' ']}
def t(k,i,n,q):
    s=G[k][i](n);t0=time.perf_counter();P[k].search(s);q.put(time.perf_counter()-t0)
for k in P:
  for i in range(2):
    for n in (10,20,24,1000,4000):
      q=mp.Queue();p=mp.Process(target=t,args=(k,i,n,q));p.start();p.join(8)
      if p.is_alive(): p.kill();print(k,i,n,'>8s');break
      print(k,i,n,'%.4f'%q.get())
