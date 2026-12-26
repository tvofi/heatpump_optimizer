import subprocess
import sys; W=sys.argv[1]
def t(r):
    o=subprocess.check_output(["git","-C",W,"ls-tree","-r",r],text=True)
    return {l.split("\t")[1]:l.split()[2] for l in o.splitlines()}
M,A,B,J=(t(r) for r in ("659aa761","9a1f7442","72f45c77","f0fca11d")); D=t("32ae616b")
odd=[]; mixed=[]
for p in sorted(set(M)|set(A)|set(B)|set(J)|set(D)):
    m,a,b,j,d=(x.get(p) for x in (M,A,B,J,D))
    if b==d: want=a          # learn-freeze did not touch it
    elif a==d or a==m==d: want=b
    else: want=None
    if want is None: mixed.append((p, "=why-now" if j==a else "=learn-freeze" if j==b else "=main" if j==m else "merged"))
    elif j!=want: odd.append((p,want,j))
print("not as expected",odd); print(*mixed,sep="\n")
