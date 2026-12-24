"""law.py: the K-group re-anchor law. One split against thermal_model.reanchor_heat_loss bit for bit, then K = 3..32 against its own properties."""
import sys, math, random
sys.path[:0] = ['tests/hastub', 'custom_components']
from heatpump_optimizer.thermal_model import reanchor_heat_loss
def solve(u, ls_then, ls_now, scale, ratios, a, bs, u_then):
    total = scale * (u_then + sum_(l * r for l, r in zip(ls_then, ratios)))
    held = [scale * l * r for l, r in zip(ls_then, ratios)]
    q = u + sum_((1.0 - b) * l for b, l in zip(bs, ls_now)); kept = sum_(b * h for b, h in zip(bs, held))
    return total, held, q, kept
def sum_(it):
    it = iter(it); s = next(it, 0.0)
    for x in it: s += x
    return s
def law(then, now, scale, ratios, conf, sb, rb):
    (ut, lt), (un, ln) = then, now; a, bs = conf[0], list(conf[1])
    voided = set(); scale_reset = False
    while True:
        total, held, q, kept = solve(un, lt, ln, scale, ratios, a, bs, ut)
        lin = kept - (1.0 - a) * q - a * total
        const = sum_(-(1.0 - a) * b * h for b, h in zip(bs, held))
        root = math.sqrt(lin * lin - 4.0 * q * const)
        s = (root - lin) / (2.0 * q) if lin <= 0 else -2.0 * const / (lin + root)
        if a and not sb[0] <= s <= sb[1]:
            a, scale_reset = 0.0, True; continue
        new = [(1.0 - b) + b * h / (l * s) if l > 0 else r for b, h, l, r in zip(bs, held, ln, ratios)]
        bad = [k for k, (r, b, l) in enumerate(zip(new, bs, ln)) if l > 0 and b and not rb[0] <= r <= rb[1]]
        if not bad: return s, new, scale_reset, voided
        for k in bad: bs[k] = 0.0; voided.add(k)
rng = random.Random(3); B = dict(scale_bounds=(0.3, 3.0), ratio_bounds=(0.3, 3.0)); diff = resets = n = 0
for _ in range(200000):
    then = (rng.uniform(.01, .4), rng.uniform(.01, .4)); now = (rng.uniform(.01, .4), rng.uniform(.01, .4)); s, r = rng.uniform(.3, 3), rng.uniform(.3, 3)
    c = (rng.choice((0.0, 1.0, rng.random())), rng.choice((0.0, 1.0, rng.random())))
    old = reanchor_heat_loss(then, now, s, r, c, **B); got = law((then[0], [then[1]]), (now[0], [now[1]]), s, [r], (c[0], [c[1]]), (.3, 3.), (.3, 3.))
    diff += (old[0], old[1], old[2], old[3]) != (got[0], got[1][0], got[2], bool(got[3])); n += 1; resets += old[2] or old[3]
print(f'K=2: {diff} of {n} differ in a bit; {resets} of them reset')
worst0 = worst1 = worstid = 0.0
for _ in range(20000):
    k = rng.randint(3, 32); lt = [rng.uniform(.01, .1) for _ in range(k - 1)]; r = [rng.uniform(.6, 1.6) for _ in lt]; ut = rng.uniform(.01, .1); s = rng.uniform(.6, 1.6)
    f = [rng.uniform(.8, 1.25) for _ in lt]; ln = [l * x for l, x in zip(lt, f)]; un = ut * rng.uniform(.8, 1.25); wide = ((0, 1e9), (0, 1e9))
    s0, r0, *_ = law((ut, lt), (un, ln), s, r, (0.0, [0.0] * (k - 1)), *wide); worst0 = max(worst0, abs(s0 - 1), *(abs(x - 1) for x in r0))
    s1, r1, *_ = law((ut, lt), (un, ln), s, r, (1.0, [1.0] * (k - 1)), *wide)
    worst1 = max(worst1, *(abs(s1 * a * b / (s * c * d) - 1) for a, b, c, d in zip(ln, r1, lt, r)), abs(s1 * un / (s * ut) - 1))
    # one zone's nameplate edited: the others keep what they measured, at full confidence
print(f'K=3..32: zero evidence off the configuration by {worst0:.1e}; full evidence off the measurement by {worst1:.1e}')
