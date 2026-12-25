"""Work saved by lockstep.run_together and tariff._checked_bracket, one solve per arm, interleaved, best of N.
usage: python3 lane_bench.py <tree> <row> <repeats>   (one process per solve; run on a quiet box)"""
import re, subprocess, sys, statistics as st
tree, row, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
got = {}
for _ in range(n):
    for arm in (sys.argv[4].split(",") if len(sys.argv)>4 else ("ship", "no_lanes", "no_bracket")):
        out = subprocess.run([sys.executable, "ret/ablate2.py", "--tree", tree, "--rows", row, "--arms", arm, "--jobs", "1"],
                             capture_output=True, text=True).stdout.splitlines()
        head, x = out[0].split("\t"), out[1].split("\t")
        got.setdefault(arm, []).append((float(x[head.index("wall_s")]), x[head.index("objective_value")]))
for arm, v in got.items():
    print(row, arm, "best_s", min(w for w, _ in v), "median_s", st.median(w for w, _ in v), "spread_s",
          round(max(w for w, _ in v) - min(w for w, _ in v), 2), "objective", sorted({o for _, o in v}), flush=True)
