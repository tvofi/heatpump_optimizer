"""The finder's two-zone winter days at real currencies' levels: the whole objective beside the bought energy.

python3 twozone.py (from a tree root, the finder's m4_money.py for the head beside it as m4_money_head.py)."""
import io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = ["x", "--signed"]
src = open(os.path.join(sys.path[0], "m4_money_head.py")).read().split('if "--clamped" in sys.argv:')[0]
exec(src)
for shape in ("winter_moderate", "flat", "shoulder", "winter_typical"):
    base = None
    for k in (1.0, 0.088132904, 0.65847, 0.1, 15.328, 31.4):
        r, br, marg, mean = run(shape, "winter_cold", True, k)
        v = [x / k for x in (r.objective_value, r.predicted_cost, r.deferred_energy_cost)]
        base = base or v
        print(f"{shape} k={k:g} objective {v[0]:.3f} ({v[0] / base[0]:.4f}) bought {v[1]:.3f} ({v[1] / base[1]:.4f}) left at the end {v[2]:.3f} breach {br:.3f} mean {mean:.2f}", flush=True)
