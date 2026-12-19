# Counts profiles.py price-comment claims the profiles' own arrays contradict:
# (a) profiles other than winter_narrow whose cheap:dear ratio lies outside the range the
#     winter_narrow comment states; (b) winter_typical peak windows (inclusive hour spans in its
#     comment) that differ from the hours priced >= 2 SEK/kWh. Usage: python3 h.py [profiles.py path]
import sys, re, importlib.util, datetime as d, numpy as np
path = sys.argv[1] if len(sys.argv) > 1 else 'tests/profiles.py'
src = open(path).read()
spec = importlib.util.spec_from_file_location('p', path); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
names = re.findall(r'profile == "(\w+)"', src.split('def weather')[0])
lo, hi = map(float, re.search(r'ratio of (-?[\d.]+)(?:-| to )(-?[\d.]+)', src).groups())
bad = 0
for n in names:
    if n == 'winter_narrow': continue
    p = P.prices(n, d.datetime(2026, 1, 15)); r = p.min() / p.max()
    if not (lo - 1e-9 <= round(r, 2) <= hi + 1e-9): bad += 1
spans = re.search(r'sharp (\d+)-(\d+) and (\d+)-(\d+) peaks', src).groups()
said = set(); s = list(map(int, spans))
for a, b in ((s[0], s[1]), (s[2], s[3])): said |= set(range(a, b + 1))
p = P.prices('winter_typical', d.datetime(2026, 1, 15)); h = P._h(d.datetime(2026, 1, 15))
real = {int(x) for x in h[p >= 2.0]}
bad += len(said ^ real) > 0
print(bad)
