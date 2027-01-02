"""May the line speak before the cold alarm? A line is looked at, it does not ring, so it could be quicker.

Each rule reads the same measured room and the same floor as the alarm: colder than the floor by `under` K, on every
reading of `hold` h. Against a healthy year, and against a pump that stops without a word.
"""
import numpy as np
import replay as r

def days(mask): return int(mask[:17520].reshape(365, 48, r.M).any(1).sum())
def held(mask, n):
    run = np.zeros(mask.shape[1], int); out = np.zeros_like(mask)
    for c in range(len(mask)): run = np.where(mask[c], run + 1, 0); out[c] = run > n
    return out

if __name__ == '__main__':
    lay = np.array([r.LAY.index(l) for _, _, l in r.cells]); has = lay != 3
    good, dead = r.physics('healthy'), r.physics('pump stops, no signal')
    def floor(FL, mem):                       # the lowest floor of the last `mem` h, as the alarm remembers it (5 days)
        n = int(mem * 2); return FL if not n else np.stack([FL[max(0, c - n):c + 1].min(0) for c in range(len(FL))])
    print('under K, hold h, floor memory h | healthy: days shown, houses, longest h | dead pump: faults named before the repair, after h p50/p90/max')
    for mem in (0, 120):
        fg, fd = floor(good[2], mem), floor(dead[2], mem)
        for k in (.5, 1., 1.5, 2.):
            for hold in (0, 1, 2, 4):
                g = held((fg - good[0] > k) & has, int(hold * 2)); d = held((fd - dead[0] > k) & has, int(hold * 2)); bad = dead[5][::r.CYC]
                longest = 0; run = np.zeros(r.M)
                for c in range(len(g)): run = np.where(g[c], run + .5, 0); longest = max(longest, run.max())
                t = []; n = 0
                for j in np.flatnonzero(has):
                    b = bad[:, j].astype(int); starts = np.flatnonzero(np.diff(b) == 1) + 1; ends = np.flatnonzero(np.diff(b) == -1) + 1
                    for a, z in zip(starts, ends):
                        n += 1; hit = np.flatnonzero(d[a:z, j]); t += [hit[0] / 2] if hit.size else []
                print(f'{k} {hold} {mem} | {days(g)} {int(g.any(0).sum())} {longest:.1f} | {len(t)} of {n}, ' + '/'.join(f'{v:.1f}' for v in np.percentile(t, [50, 90, 100])), flush=True)
