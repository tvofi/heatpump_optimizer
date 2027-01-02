"""How small and how still a heat step may be: highest judged value over 24-minute cycles, 12 minutes off the clock. COMMAND: python3 steps.py <folder>"""
import sys
import numpy as np
import held
import stream

G = ("true modulate", "light modulate", "light blocks", "true blocks", "light 1 K sensor", "light mild", "light airing", "light stove", "true sun", "fan light")
B = ("bad .15 modulate", "bad .15 cold", "bad 0.1", "bad 0.15", "bad .15 1 K sensor", "fan bad .2")
P = ((.5, .25), (.35, .25), (.35, .15), (.25, .15), (.25, .1))
print("p10 p50 max (houses with evidence), by smallest step / stillness, of the mean heat: " + " | ".join(f"{a}/{b}" for a, b in P))
for n in G + B:
    g = np.load(f"{sys.argv[1]}/{n.replace(' ', '_')}.npz"); g = {k: g[k] for k in g.files}; line = []
    for big, still in P:
        t = [stream.verdicts(held.held(g, j, 2, 1, still, big), 9., 24)[1] for j in range(40)]; t = [x for x in t if x > -1]
        line.append(f"{np.percentile(t, 10):.3f} {np.median(t):.3f} {max(t):.3f} ({len(t)})" if t else "none")
    print(f"{n:20s} | " + " | ".join(line), flush=True)
