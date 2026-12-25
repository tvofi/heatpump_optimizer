from k6 import *
import bisect
STUDY=os.environ['STUDY']  # the study base's commit
o,mods=owners('cuts_fine.txt');size={}
for r in base:
    m=next((o[n] for n in r['names']),None) or 'register';size[m]=size.get(m,0)+r['to']-r['from']+1
# post hoc: the dictionary stays where it is, only the other boundaries are shuffled
R=[];O=[]
random.seed(2)
def score(bnd,n0):
    ls=[]
    for _,new,a,b in D:
        off=next(r['to'] for r in graph(new) if 'STRINGS' in r['names']); tot2=sum(1 for _ in open(new)); sc=(tot-n0)/(tot2-off)
        h={next(i for i,(e,_) in enumerate(bnd) if (x-off)*sc<=e+1) for x in b if x>off};ls.append(sum(bnd[i][1] for i in h))
    return st.median(ls)
n0=size['strings']+size['identity'];rest=[size[m] for m in mods if m not in('strings','identity')]
def B(z):
    c=0;q=[]
    for v in z:c+=v;q.append((c,v))
    return q
real=score(B(rest),n0)
for _ in range(400):
    z=rest[:];random.shuffle(z);R.append(score(B(z),n0))
R.sort();print('POST HOC without strings: real',real,'shuffled median',R[200],'5..95',R[20],R[380],'share of shuffles at or below real',sum(x<=real for x in R)/400)
L=open(card(STUDY)).read().split('\n');h=[i+1 for i,l in enumerate(L) if re.match('// ---- ',l)]
d=[r['start']-h[bisect.bisect_right(h,r['start'])-1] for r in base if r['start']>h[0] and r['names']];print('lines up to the heading that names the owner: median',st.median(d),'90%',sorted(d)[int(.9*len(d))])
