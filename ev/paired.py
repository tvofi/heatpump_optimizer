import json, sys, statistics as st
def load(f): return {tuple(x[:3]): x[3] for x in map(json.loads, open(f))}
b, h = load(sys.argv[1]), load(sys.argv[2])
print("row, measure: mean change, its standard error, runs lower/higher/same; null (jitter redrawn): mean, sd, largest")
for n in dict.fromkeys(k[0] for k in b):
    ks = [k for k in b if k[0] == n]
    for q in b[ks[0]]:
        d = [h[k][q] - b[k][q] for k in ks]; nu = [b[n, s, 1][q] - b[n, s, 0][q] for s in sorted({k[1] for k in ks})]
        print(f"{n:22} {q:16} {st.mean(d):+.4f} se {st.stdev(d)/len(d)**.5:.4f}  {sum(x<-1e-9 for x in d)}/{sum(x>1e-9 for x in d)}/{sum(abs(x)<=1e-9 for x in d)} worst {min(d):+.3f} {max(d):+.3f} | null {st.mean(nu):+.4f} {st.stdev(nu):.4f} {max(map(abs,nu)):.3f} | base {st.mean(b[k][q] for k in ks):+.3f}")
