import attack as A
H=dict(step=.5,start_k=3.,stop_k=1.,hyst=True,load=6.,pmin=.95); L=dict(step=1.,start_k=2.,stop_k=.5,hyst=True,load=6.)
C={"hover .45":H,"min +.3":dict(H,pmin=.8),"steady, stop .5":L,"lag 1":dict(L,lag=1.),"lag 2":dict(L,lag=2.),"lag 5":dict(L,lag=5.),"lag 5 stop1 step2":dict(step=2.,start_k=3.,stop_k=1.,hyst=True,load=6.,lag=5.)}
for n,c in C.items(): print(A.T.name,n,*((("outside stop at 20" if k else "none"),r["starts"],r["starts_at"][:8],r["kwh"],r["low_stop"][11:16]) for k in(None,20) for r in[A.run(**c,kill=k)]),flush=True)
