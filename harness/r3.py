exec(open('BOX/rv/shardreplay.py').read().split("print('--- finer cuts')")[0].split("print(f'today")[0])
FT='tests/features.py'; SC={}
_mk=mk
def mk(d,n,l,cut): return _mk({s:v*SC.get(s,1) for s,v in d.items()} if cut!=() or 1 else d,n,l,cut)
for lab,sc,c in (('whole scripts',{},{}),('entities x.58, whole',{E:.58},{}),('entities x.58, features+plan cut',{E:.58},{Pn:(.256,)*4,FT:(.275,)*4}),('entities x.58 cut in 3, features+plan cut',{E:.58},{E:(.4,.4,.3),Pn:(.256,)*4,FT:(.275,)*4})):
    SC.clear(); SC.update(sc); CUT.clear(); CUT.update(c)
    for cv in(0,1):
        for n in(2,3):
            r=med(lambda m,J:arm(m,J,n,1,cv,tuple(c))); print(f'{lab:42} {"both    " if cv else "closures"} N<={n} {S.median(r):5.1f} min  -{100*(1-S.median(r)/S.median(B)):4.1f} %')
