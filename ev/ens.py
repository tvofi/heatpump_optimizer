"""Reviewer's own, on rows.py's plants, learned profiles and score: one scored day per draw of weather, price, start hour and start temperature, paired
across base, null (base + 0.001 kW) and head. RUN from the head tree: python3 ens.py <base fabric_learning.py> <rows.jsonl> <out.jsonl> <first draw> <last draw> <layouts>"""
import rows as R, json, sys, time, numpy as np
from multiprocessing import get_context
def world(d):
    g = np.random.default_rng(1000+d); h0 = int(g.integers(24)); R.N = 96; R.h = h0+np.arange(192)/4
    R.OUT = g.uniform(-9, 4)+g.uniform(1, 5)*np.sin(2*np.pi*(R.h-9)/24)+np.repeat(g.normal(0, .5, 48), 4)
    R.PRICE = np.maximum(.1, g.uniform(.6, 1.6)+g.uniform(.1, .7)*np.sin(2*np.pi*(R.h-g.uniform(5, 11))/24)+g.uniform(0, 1.5)*np.isin(R.h.astype(int) % 24, (17, 18, 19, 20))); return h0, float(g.uniform(-.7, .7))
def job(a):
    l, t, d, arm, m = a; h0, dT = world(d); s0 = time.time(); init = R.Plant.__init__; tz = R.T0
    R.Plant.__init__ = lambda s, lay, loss, mass, T=21.: init(s, lay, loss, mass, T+dT); R.T0 = tz+R.timedelta(hours=h0)
    try: return dict(lay=l, truth=t, draw=d, arm=arm, score=R.score(l, t, *m), sec=round(time.time()-s0, 1))
    finally: R.Plant.__init__ = init; R.T0 = tz
if __name__ == "__main__":
    L = {(d['lay'], d['truth'], d['seed']): d['res'] for d in map(json.loads, open(sys.argv[2])) if d['kind'] == 'learn'}; J = []
    for d in range(int(sys.argv[4]), int(sys.argv[5])):
        for l in sys.argv[6].split(","):
            for t in R.TRUTH:
                r = L[l, t, d % 4+1]; (bs, bp), (hs, hp) = r['base'], r['head']
                J += [(l, t, d, 'base', (bs, bp)), (l, t, d, 'null', (bs, [x+.001 for x in bp])), (l, t, d, 'head', (hs, hp))]
    with open(sys.argv[3], "a") as f, get_context('fork').Pool(2) as pool:
        for x in pool.imap(job, J): f.write(json.dumps(x)+"\n"); f.flush()
