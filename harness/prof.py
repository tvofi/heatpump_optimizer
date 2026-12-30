"""prof.py <label> <lines>: cProfile of one solve of a sweep scenario, by own time. Run from a tree root."""
import sys, cProfile, pstats
label, k = sys.argv[1], int(sys.argv[2]); sys.argv = sys.argv[:1]
import stress
c = dict(next(c for c in stress.sweep_combinations() if c["label"] == label)); c.pop("label"); stress.build_case(**c)
pr = cProfile.Profile(); pr.enable(); stress.build_case(**c); pr.disable()
pstats.Stats(pr).strip_dirs().sort_stats("tottime").print_stats(k)
