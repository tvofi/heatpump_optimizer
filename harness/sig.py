import sys; S=sys.argv[2]; T=sys.argv[1]; sys.argv=[sys.argv[0],T]; src=open(S+"/probe.py").read().split("for kind in")[0]
src=src.replace("sys.argv,A=[sys.argv[0],sys.argv[1]],sys.argv[1:]","").replace("__file__","'"+S+"/probe.py'"); exec(src)
for k in (E.EMITTER_RADIATORS,E.EMITTER_FLOOR):
  for hid,share in ((0,0),(3.,.1),(3.,.3)):
    p=L.house(k); lr=EL.EmitterLearner(); lr.ensure_specs(p); plant(lr,p,14,hid=hid,share=share,sig=1); print("RUNNING SIGNAL fresh",k,"unseen by plan",hid,share,"learned",round(float(lr.scales[0]),3),"(true 0.3) windows",lr.count,lr.reason)
