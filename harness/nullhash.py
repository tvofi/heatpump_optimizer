"""house2.py with every solve's whole plan hashed unrounded: nullhash.py <case>. Same hash = byte-identical plan arrays in every step."""
import dataclasses, hashlib, os, runpy, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, numpy as np
H = hashlib.sha256(); N = [0, 0]; real = rig.solve
def solve(co):
    out = real(co); r = co._optimization_result
    for f in sorted(x.name for x in dataclasses.fields(r)):
        v = getattr(r, f)
        if isinstance(v, (list, tuple, np.ndarray)) and len(v) and isinstance(v[0], (int, float, np.floating)):
            H.update(f.encode()); H.update(np.asarray(v, dtype=float).tobytes()); N[1] += 1
    N[0] += 1; return out
rig.solve = solve
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "house2.py"), run_name="__main__")
print("HASH", sys.argv[1], "solves", N[0], "arrays", N[1], H.hexdigest()[:16])
