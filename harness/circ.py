import json,sys,importlib.util
s=importlib.util.spec_from_file_location("h","dev/audit/harnesses/r12_circulation_tank_stop.py"); h=importlib.util.module_from_spec(s); s.loader.exec_module(h)
cs=list(h.cases(json.load(open(sys.argv[1]))))
for q,four in ((225,False),(0,False)):
    row,w=cs[q]
    try: g=h.play(row,w,"stop",four,True,1+four,65.,(),3,h.STEP_H,True,True,0); print("ROW",q,"played; keys",sorted(g)[:6])
    except Exception as e: print("ROW",q,"ERROR",type(e).__name__,str(e)[:120])
