"""The smaller rule: state only where the two ends (own: the gap closes by every surprise that closes it; shared) agree within SHARE of the bill."""
import re,sys
R=[]
for f in sys.argv[2:]:
  for l in open(f):
    m=re.search(r'^(.*?) bill\s+(\S+) true\s+(\S+) (none stated|stated) .*today\s+(\S+)\s+this\s+(\S+)\s+before\s+(\S+)\s+alone\s+(\S+) ',l)
    if m: R.append((m[1].strip(),*map(float,(m[2],m[3],m[6],m[7],m[8])),m[4][0]=='s'))
c=float(sys.argv[1]); ins=0
for n,b,t,o,lo,hi,s in sorted(R,key=lambda r:abs(r[5]-r[4])/r[1]):
    w=abs(hi-lo)/b; i=min(lo,hi)-.02*b<=0<=max(lo,hi)+.02*b; ins+=i
    print(f"{100*w:5.1f}% {'S' if w<=c else '-'} design {'S' if s else '-'} {n:56s} bill {b:5.0f} true {t:6.0f} design {o:+5.0f} own {lo:+5.0f} shared {hi:+5.0f} {'' if i else 'OUTSIDE'}")
print("inside",ins,"of",len(R))
