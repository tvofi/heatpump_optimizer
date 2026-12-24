import json,sys,numpy as np
a,b=json.load(open(sys.argv[1])),json.load(open(sys.argv[2]));n=0
for k in a:
    x,y=np.array(a[k]),np.array(b[k])
    if x.shape!=y.shape: print(k,"shape");n+=1
    elif not np.array_equal(x,y,equal_nan=True): n+=1; print(k,"max diff",np.nanmax(abs(x-y)))
print("differ",n,"of",len(a))
