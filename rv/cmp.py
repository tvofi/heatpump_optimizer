import collections,sys
a=[l.split() for l in open(sys.argv[1])];b=[l.split() for l in open(sys.argv[2])];c={}
for x,y in zip(a,b):
  if x[1]=="ERR" or y[1]=="ERR": print(x,y); continue
  d=float(y[-1])-float(x[-1]);r=c.setdefault(x[0],[0,0,0,0,0.]);r[0]+=1;r[1]+=d<-.05;r[2]+=d>.05;r[3]+=d<-.05 and float(y[-1]) not in(45.,55.);r[4]=min(r[4],d)
print("house cells falls rises falls-not-by-cap largest-fall")
for k,v in c.items(): print(k,*v[:4],round(v[4],1))
