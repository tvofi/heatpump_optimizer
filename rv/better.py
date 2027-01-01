"""Could a dead pump on the first holiday date be found sooner? One more rule, tried beside the note's.

The note: an older, lower floor excuses the room for 5 days at most. Tried: it also stops excusing once the floor has stood at
the new level for H hours and the room has not gained 0.2 K in those H hours (a house that gets heat is on its way up).
usage: better.py <spike dir> <tree> <seed>
"""
import sys
spike, tree, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
sys.path.insert(0, spike); sys.argv = ['floors.py', tree, 'none of them']
src = open(spike+'/floors.py').read().split("\nfor name in picked")[0]; exec(compile(src, 'floors.py', 'exec'))
rng = np.random.default_rng(seed); e = rng.normal(0, 2.2, (151, M)); w = np.zeros((151, M))
for d in range(1, 151): w[d] = .8*w[d-1]+e[d]
H.w = w
real = cw.step


def stalled(hours):
    k = int(hours/DT); past = []
    def step(was, now, room, floor, ok=True):
        if not was.readings: past.clear()
        past.append((room, floor))
        if len(past) > k:
            old = past[-k-1:]
            if min(f for _, f in old) == floor and room < old[0][0]+.2 and len(was.floors) > 1:
                was = was._replace(floors=((was.floors[-1][0], floor),))
        return real(was, now, room, floor, ok)
    return step


for name in ('holiday dates at 16', '10 days away at 15', 'weekday absences at 16'):
    opt, dates, state = ARMS[name]; held, rails, _ = floors(opt, dates, state); fl = rails[:, 0]
    for dead in (None, 480, 720):
        H.rng = np.random.default_rng(seed); X = H.traces(-15, lambda t: held[int(t+1e-9), 0], None, dead)[0]
        for what, f in (('the note', real), ('and 12 h without a rise', stalled(12)), ('and 24 h without a rise', stalled(24))):
            cw.step = f; print(f"{name:24s} {'pump dies at h '+str(dead) if dead else 'healthy':20s} {what:24s} {count(X, fl, dead)}", flush=True)
