"""Join two runs of peaks.py by house and read what the later tree's plans cost against the earlier one's.

usage: peaks_join.py <base.out> <head.out>
"""
import re, sys
from collections import defaultdict
LINE = re.compile(r"^(\d+x\d+) two=(\d) dhw=(\d) (\S+) (\S+) k=(\d) days=(\d): bill (\S+) objective (\S+) peak (\S+) read (\S+) under (\S+) evals (\S+) cpu (\S+)")


def rows(path):
    out = {}
    for line in open(path):
        m = LINE.match(line)
        if m:
            g = m.groups()
            out[g[:7]] = tuple(float(x) for x in g[7:])
    return out


a, b = rows(sys.argv[1]), rows(sys.argv[2])
both = [k for k in a if k in b]
print(f"rows {len(a)} {len(b)} joined {len(both)}")
kinds = defaultdict(list)
for key in both:
    steps, two, dhw, day, load, k, days = key
    kinds[(f"days={days}", f"k={k}", load)].append((b[key][1] - a[key][1], b[key][0] - a[key][0], b[key][2] - a[key][2], key))
for kind in sorted(kinds):
    d = kinds[kind]
    moved = [x for x in d if abs(x[0]) > 1e-9 or abs(x[1]) > 1e-9]
    print(kind, f"n {len(d)} moved {len(moved)} objective mean {sum(x[0] for x in d) / len(d):+.4f} worst {max(x[0] for x in d):+.4f} best {min(x[0] for x in d):+.4f} "
          f"bill mean {sum(x[1] for x in d) / len(d):+.4f} worst {max(x[1] for x in d):+.4f}")
worst = sorted(((b[k][1] - a[k][1], k) for k in both), reverse=True)
print("worst objective:")
for d, k in worst[:12]:
    print(f"  {d:+.4f} ({100 * d / abs(a[k][1]):+.2f} %)", k, "bill", a[k][0], b[k][0], "objective", a[k][1], b[k][1], "peak", a[k][2], b[k][2], "read", a[k][3], b[k][3], "evals", a[k][5], b[k][5])
print("best objective:")
for d, k in worst[::-1][:8]:
    print(f"  {d:+.4f} ({100 * d / abs(a[k][1]):+.2f} %)", k, "bill", a[k][0], b[k][0], "objective", a[k][1], b[k][1], "peak", a[k][2], b[k][2], "read", a[k][3], b[k][3])
off = [(b[k][3] / b[k][2] - 1, a[k][3] / a[k][2] - 1, k) for k in both if a[k][2] > 0 and b[k][2] > 0]
if off:
    print("shipped plans' peak as read against exact, lowest: base %.4f head %.4f" % (min(x[1] for x in off), min(x[0] for x in off)))
print(f"evaluations {sum(a[k][5] for k in both):.0f} {sum(b[k][5] for k in both):.0f} cpu {sum(a[k][6] for k in both):.1f} {sum(b[k][6] for k in both):.1f}")
