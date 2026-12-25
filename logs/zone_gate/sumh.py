import json, numpy as np
def load(n): return [json.loads(l) for l in open(f"<box>/wf/logs/heldout-{n}.txt")]
g, f = load("gatein"), load("sepout")
print("self-check max |train-regime rmse rebuilt - drive's|:", round(max(abs(r['train']-r['drive']) for r in g+f), 4))
print("row | calling | duty | rmse zone1/2/3: gate-in | sep-out | unlearned(1.0, level 1.0)  [mean of 3 seeds]")
for row in dict.fromkeys(r['row'] for r in g):
    a=[r for r in g if r['row']==row]; b=[r for r in f if r['row']==row]
    print(row, "gate-in ratios", np.mean([r['ratios'] for r in a],0).round(2).tolist(), "sep-out", np.mean([r['ratios'] for r in b],0).round(2).tolist())
    for k in "012":
        fm=lambda v:"/".join(f"{x:.2f}" for x in v)
        x=np.mean([r[k][0] for r in a],0); y=np.mean([r[k][0] for r in b],0); u=np.mean([r[k][1] for r in a],0)
        print(f"  only g{int(k)+1} duty={np.mean([r[k][2] for r in a]):.2f} | {fm(x)} | {fm(y)} | {fm(u)}")
print("all-zone rmse per stretch, gate-in -> sep-out (mean of 3 seeds); * = sep-out worse")
for row in dict.fromkeys(r['row'] for r in g):
    out=[]
    for k in "012":
        rm=lambda d:np.mean([np.sqrt(np.mean(np.square(r[k][0]))) for r in d if r['row']==row])
        x,y=rm(g),rm(f); out.append(f"g{int(k)+1} {x:.3f}->{y:.3f}{'*' if y>x else ''}")
    print(row, " ".join(out))
