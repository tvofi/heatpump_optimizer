import json,sys
a,b=(json.load(open(p)) for p in sys.argv[1:3])
for k in a:
    d=[f for f in ("doc","tracked","path","space") if a[k][f]!=b[k][f]]
    print(k,"equal" if not d else "MOVED "+",".join(d),"end %.3f %.3f folds %s %s echo %s"%(a[k]["path"][-1],b[k]["path"][-1],a[k]["doc"]["cop_samples"],b[k]["doc"]["cop_samples"],b[k]["echo"]))
