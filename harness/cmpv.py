import json,sys
a,b=(json.load(open(p)) for p in sys.argv[1:3]); ks=sorted(a)
w=sorted(((b[k]["kwh"]/a[k]["kwh"],b[k]["starts"]-a[k]["starts"],b[k]["set_max"],a[k]["set_max"],b[k]["kwh"],a[k]["kwh"],k) for k in ks),reverse=True)
print(len(ks),"cases; kWh base",round(sum(a[k]["kwh"] for k in ks),1),"head",round(sum(b[k]["kwh"] for k in ks),1),"| head over 1.1 x base:",sum(x[0]>1.1 for x in w),"| more starts:",sum(x[1]>0 for x in w),"| higher set-point:",sum(x[2]>x[3] for x in w))
print("ratio, more starts, highest head, base, kWh head, base, step,stop_k,loss,start_k")
for x in w[:14]: print([round(y,2) if isinstance(y,float) else y for y in x])
