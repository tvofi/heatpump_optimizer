"""One line for the houses billed by hour and one for the control billed by day; then every control row that moved."""
import runpy, sys
argv, sys.argv = sys.argv, ["peaks_join.py", sys.argv[1], sys.argv[2]]
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("peaks_join.py")
a, b = g["a"], g["b"]
for days in "01":
    keys = [k for k in a if k in b and k[6] == days]
    d = [b[k][1] - a[k][1] for k in keys]
    m = [b[k][0] - a[k][0] for k in keys]
    share = [100 * (b[k][1] - a[k][1]) / abs(a[k][1]) for k in keys]
    print(f"days={days}: houses {len(d)} worse {sum(x > 0.01 for x in d)} better {sum(x < -0.01 for x in d)} objective mean {sum(d) / len(d):+.3f} ({sum(share) / len(share):+.2f} %) "
          f"worst {max(d):+.3f} best {min(d):+.3f}; bill mean {sum(m) / len(m):+.3f} worst {max(m):+.3f} best {min(m):+.3f}")
for k in a:
    if k in b and k[6] == "1" and (abs(b[k][1] - a[k][1]) > 1e-9 or abs(b[k][0] - a[k][0]) > 1e-9):
        print("control moved", k, a[k], b[k])
big = sorted((b[k][1] - a[k][1], k) for k in a if k in b)
for d, k in big[-4:] + big[:3]:
    print(f"{d:+.3f}", k, a[k], b[k])
