"""Own arms on the designer's floors.py (its houses, its floors(), its count()), with two other random seeds.

usage: floors2.py <spike dir> <tree> [seed ...]
Healthy arms: two weeks of holiday dates, holiday every weekend, holiday inside an away trip, a shallow holiday (18),
a room list of three zones with weekday absences, a list over holiday dates, a first zone at 22 with a pump that has
power to spare (it holds 21 at -20 instead of -15), a night offset of 1, 2 and 3 K.
A dead pump: on the first date of each, and in an ordinary week.
"""
import sys
spike, tree, *seeds = sys.argv[1:]; seeds = [int(s) for s in seeds] or [11, 23]
sys.path.insert(0, spike); sys.argv = ['floors.py', tree, 'none of them']
src = open(spike+'/floors.py').read().split("\nfor name in picked")[0]; exec(compile(src, 'floors.py', 'exec'))
days = lambda *ds: frozenset((Z+timedelta(days=d)).date() for d in ds)
WEEKS, WEEKENDS = days(*range(20, 34)), days(*[d for d in range(150) if (Z+timedelta(days=d)).weekday() > 4])
shallow = replace(HOUSE, holiday_comfort_day=18., holiday_comfort_night=18.)
MINE = {  # name: (configuration, dates, away, size, zones heard, hours the pump dies at)
    'two weeks of dates at 16': (HOLIDAY, WEEKS, home, -15, 1, (480, 1000)),
    'every weekend at 16': (HOLIDAY, WEEKENDS, home, -15, 1, (720, 768)),
    'dates at 16 inside a trip at 15': (HOLIDAY, DATES, trip(15.), -15, 1, (480, 800)),
    'dates at 18': (shallow, DATES, home, -15, 1, (480,)),
    'list of 3 zones, weekday absences': (zoned(HOUSE, 21., 18., 16.), frozenset(), work(16.), -15, 3, (720,)),
    'list of 2 zones, two weeks at 16': (zoned(HOLIDAY, 21., 12.), WEEKS, home, -15, 2, (480, 1000)),
    'first zone at 22': (zoned(HOUSE, 22., 18.), frozenset(), home, -15, 1, (720,)),
    'first zone at 22, pump to spare': (zoned(HOUSE, 22., 18.), frozenset(), home, -20, 1, (720,)),
    'night 1 K lower': (replace(HOUSE, night_min_offset=1.), frozenset(), home, -15, 1, ()),
    'night 2 K lower': (replace(HOUSE, night_min_offset=2.), frozenset(), home, -15, 1, ()),
    'night 3 K lower': (replace(HOUSE, night_min_offset=3.), frozenset(), home, -15, 1, ()),
    'night 3 K, pump to spare': (replace(HOUSE, night_min_offset=3.), frozenset(), home, -20, 1, ()),
}
import os; lo, hi = map(int, os.environ.get('PICK', '0:99').split(':'))  # which arms, to run two halves side by side
for name, (opt, dates, state, size, heard, deaths) in list(MINE.items())[lo:hi]:
    held, rails, _ = floors(opt, dates, state); fl = rails[:, :heard].mean(axis=1)
    for seed in seeds:
        rng = np.random.default_rng(seed); e = rng.normal(0, 2.2, (151, M)); w = np.zeros((151, M))
        for d in range(1, 151): w[d] = .8*w[d-1]+e[d]
        H.w = w
        for dead in (None, *deaths):
            xs = []
            for z in range(heard):
                H.rng = np.random.default_rng(seed); xs.append(H.traces(size, lambda t: held[int(t+1e-9), z], None, dead)[0])
            X = np.round(sum(xs)/len(xs), 1)
            print(f"{name:34s} seed {seed:3d} {'pump dies at h '+str(dead) if dead else 'healthy':22s} floor {fl.min():4.1f}..{fl.max():4.1f}  {count(X, fl, dead)}", flush=True)
