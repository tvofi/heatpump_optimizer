"""Per production file: lines a side added that the join lacks, and lines a side deleted that the join holds (counted, multiset)."""
import subprocess,collections as c,sys
# run inside the repository: audit.py <base> <batch head> <late head> <merge>
R='.'; B,P,L,J=sys.argv[1:5]
def g(*a): return subprocess.run(['git','-C',R,*a],capture_output=True,text=True).stdout
def ls(r,f): return c.Counter(x.strip() for x in g('show',f'{r}:{f}').split('\n') if len(x.strip())>6)
paths=['custom_components','README.md','docs','.github','tools']
for side,ref,oth in (('late',L,P),('preview',P,L)):
    for f in g('diff','--name-only',B,ref,'--',*paths).split():
        if f.endswith(('.png','.svg')): continue
        b,s,j,o=ls(B,f),ls(ref,f),ls(J,f),ls(oth,f)
        lost=[x for x in s if s[x]>b[x] and j[x]<min(s[x],j[x]+1) and j[x]<s[x]-b[x]+min(b[x],o[x])]
        back=[x for x in b if b[x]>s[x] and j[x]>s[x] and o[x]<=b[x]]
        for t,l in (('LOST',lost),('BACK',back)):
            for x in l: print(f'{side} {t} {f.split("/")[-1]}: {x[:190]}')
