"""#4014 remerge: the breach rewrite against the old clip-and-guard form on five gaps."""
import numpy as np
for g in [np.array([]), np.array([-1., -2.]), np.array([-1., 0.5, 0.2]), np.array([np.nan, 1.]), np.array([np.inf])]:
    a = 0.0 if not g.size else float(np.max(np.clip(g, 0.0, None)))
    b = float(np.max(g, initial=0.0))
    print(g, a, b, "SAME" if (a == b or (a != a and b != b)) else "DIFF")
