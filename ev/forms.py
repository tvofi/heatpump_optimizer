import sys,json,collections;sys.path.insert(0,'tools/audit/seat');import roster_lib as R
for f in sys.argv[1:]:
    C=[(g['group'],i,R.carry_text(c),R.carry_mark(c)) for g in json.load(open(f))['groups'] for i,c in enumerate(g.get('carry') or []) if isinstance(c,str)]
    T={t for *_,t,_ in C}; pre=collections.Counter(); odd=[]
    for g,i,t,m in C:
        for u in T:
            if u!=t and t.endswith(': '+u):
                p=t[:-len(u)]; (pre.update(['Routed from']) if p.startswith('Routed from') else odd.append((g,i,p[-90:],u[:50])))
    ws=[(g,i) for g,i,t,_ in C if t!=t.strip() or '\n' in t or '  ' in t or not t.strip()]
    inner=[(g,i,t[-80:]) for g,i,t,_ in C if any('['+k+':' in t for k in('implemented','moved','dismissed'))]
    colon=collections.Counter(' '.join(t.split(': ')[-1].split()[:1]) for *_,t,_ in C if ': ' in t and len(t.split(': ')[-1])<40)
    print(f[-34:],'carries',len(C),'wrapped',dict(pre),'other prefix',odd[:12],len(odd),'| odd white space/blank',ws[:6],len(ws),'| mark inside text',inner[:4],len(inner))
