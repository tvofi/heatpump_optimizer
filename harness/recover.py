import sys; S=sys.argv[2]; T=sys.argv[1]; days=int(sys.argv[3]); sig=None if sys.argv[4]=="none" else 1; sys.argv=[sys.argv[0],T]; src=open(S+"/probe.py").read().split("for kind in")[0]
src=src.replace("sys.argv,A=[sys.argv[0],sys.argv[1]],sys.argv[1:]","").replace("__file__","'"+S+"/probe.py'"); exec(src)
p=L.house(E.EMITTER_FLOOR); lr=EL.EmitterLearner(); lr.load(json.load(open(S+"/st_floor.json")),p); plant(lr,p,days,h0=240.,sig=sig)
print("UPGRADED floor house, true 0.3, stored 0.1 |",("no meter, no running signal" if sig is None else "running signal"),"| after",days,"days learned",round(float(lr.scales[0]),3),"windows",lr.count,"reason",lr.reason,flush=True)
