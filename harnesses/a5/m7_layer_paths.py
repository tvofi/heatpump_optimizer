"""Print, for each layer violation, a shortest import path to a higher-layer module."""
import sys, tempfile
from collections import deque
from pathlib import Path
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(root))
from tools.audit.archscore import counters as K
from tools.audit.archscore.metrics import layering, common as C
with tempfile.TemporaryDirectory() as tmp:
    flat = Path(tmp); K.flatten(root, flat, inline=True)
    pkg = C.load(str(flat)); edges, ext, cross = layering.graph(pkg)
    rank = {m: max([layering.LAYERS[x] for x in ext[m] if x in layering.LAYERS], default=0) for m in pkg.mods}
    for m in pkg.mods:
        seen = {m: None}; q = deque([m])
        while q:
            u = q.popleft()
            for v in edges.get(u, ()):
                if v not in seen:
                    seen[v] = u; q.append(v)
        for r in sorted({rank[n] for n in seen if n != m}):
            if r > rank[m]:
                tgt = next(n for n in seen if rank[n] == r and n != m)
                # shortest: BFS order
                tgt = min((n for n in seen if rank[n] == r), key=lambda n: list(seen).index(n))
                path = [tgt]
                while seen[path[-1]] is not None: path.append(seen[path[-1]])
                print(f"{m} ({rank[m]} -> {r}): {' -> '.join(reversed(path))}  ext={sorted(ext[tgt])}")
