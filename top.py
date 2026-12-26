"""top.py <pst> <cycles> [n]: the loop's functions by cumulative ms a cycle, then who calls the repeated ones."""
import pstats, sys, os
s = pstats.Stats(sys.argv[1]); c = int(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 90
f = lambda k: f"{os.path.basename(k[0])}:{k[1]}:{k[2][:46]}"
for k, (cc, nc, tt, ct, cal) in sorted(s.stats.items(), key=lambda kv: -kv[1][3])[:n]:
    print(f"{ct*1000/c:7.2f} {tt*1000/c:6.2f} {nc/c:8.1f} {f(k):62} <- " + ", ".join(f"{f(q).split(':',1)[1][:34]}x{v[0]/c:.0f}" for q, v in sorted(cal.items(), key=lambda t: -t[1][3])[:3]))
