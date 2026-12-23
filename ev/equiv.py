# language equivalence: round-1 regex vs head regex, random token strings and all agreement-style shapes
import sys,importlib.util,random,time
def L(n,p):
  s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); sys.modules[n]=m; s.loader.exec_module(m); return m
o=L("o",sys.argv[1]);h=L("h",sys.argv[2])
T=[" ","\t","  ","\n","\r","\u2028","Claude","Cursor","Devin","Devin AI","Amp","Jules","AI","Bot","[bot]","copilot","GPT-4","Alice","<",">","@","noreply@anthropic.com","cursoragent@cursor.com","1+claude[bot]@users.noreply.github.com","1+alice@users.noreply.github.com","a@b.com","x@devin.ai","_",".","%","[","]","x%y@devin.ai","+","-","Co-Authored-"+"By:"]
random.seed(int(sys.argv[3]));d=hit=N=0;t0=time.time()
while time.time()-t0<30:
  for _ in range(500):
    s=random.choice([""," ","\t"])+"Co-Authored-"+"By"+random.choice([""," "])+":"+"".join(random.choice(T) for _ in range(random.randint(0,7)))
    a,b=o.attribution(s),h.attribution(s);N+=1;hit+=bool(a);d+=a!=b
    if a!=b and d<5: print(repr(s),a,b)
print(f"RESULT equiv N={N} hits={hit} differ={d}")
