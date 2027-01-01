"""300 random weeks of Off windows, other cycles and offsets, against the note's rule for cold_unwatched and the real step(). usage: windows_fuzz.py <tree> <spike>"""
import random, sys, io, contextlib
sys.argv, spike = sys.argv[:2], sys.argv[2]; sys.path.insert(0, spike)
with contextlib.redirect_stdout(io.StringIO()): import windows as w
r = random.Random(5); hm = lambda m: f"{m//60:02d}:{m%60:02d}"; bad = []; n = [0, 0, 0]
for _ in range(300):
    cuts = sorted(r.sample(range(0, 97), 2*r.randint(1, 5))); spec = ",".join(f"{hm(a*15)}-{hm(b*15) if b < 96 else '24:00'}" for a, b in zip(cuts[::2], cuts[1::2]))
    try: w.off_steps(spec)
    except Exception as e: continue
    for m in r.sample((5, 10, 15, 30, 45, 60, 90, 120), 2):
        say = w.watched(spec, m); got = [w.found(spec, m, o) for o in r.sample(range(m), min(3, m))]
        n[0] += 1; n[1] += say; n[2] += None not in got
        if say and None in got: bad.append((spec, m, got))
        if not say and got.count(None) < len(got): n.append((spec, m, got))
print('cases', n[0], 'called watched', n[1], 'found at every offset', n[2], '| watched and not found', len(bad), bad[:3], '| unwatched yet found', len(n)-3, n[3:5])
