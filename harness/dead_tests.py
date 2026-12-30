"""dead_tests.py <base> <head>: where _oy_ev is bound and read in tests/features_model.py, and which combi checks stand after the crash line"""
import ast,sys,re
for n,t in(('base',sys.argv[1]),('head',sys.argv[2])):
    s=open(t+'/tests/features_model.py').read(); T=ast.parse(s); L=s.splitlines(); b=[];u=[]
    for x in ast.walk(T):
        if isinstance(x,ast.Name) and x.id=='_oy_ev': (b if isinstance(x.ctx,ast.Store) else u).append(x.lineno)
        if isinstance(x,(ast.Import,ast.ImportFrom)) and any((a.asname or a.name)=='_oy_ev' for a in x.names): b.append(x.lineno)
    print(n,'lines',len(L),'_oy_ev bound',b,'read',sorted(u)[:6])
    if n=='head':
        stop=min(u); after=[x.lineno for x in ast.walk(T) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr=='check' and x.lineno>stop]
        print('R.check calls in the file',sum(isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr=='check' for x in ast.walk(T)),'of them after line',stop,':',len(after))
        for i,l in enumerate(L,1):
            if i>stop and ('R.section(' in l): print(' never reached',i,l.strip()[:170])
