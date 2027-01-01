"""replay.py <repo> <n>: over the last n first-parent merges of origin/main, how many owe the Docs: line, by review_packet.docs_owed."""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
os.chdir(sys.argv[1]); sys.path.insert(0, "tools/audit/seat")
import review_packet as r
def one(m):
    owed = r.docs_owed(m + "^1", m)
    _, files = r.docs_scope(m + "^1", m, None)
    return m[:10], len(files), owed
if __name__ == "__main__":
    ms = subprocess.run(["git", "log", "--first-parent", "--merges", "-n", sys.argv[2], "--format=%H", "origin/main"], capture_output=True, text=True).stdout.split()
    with ProcessPoolExecutor(3) as ex:
        rows = list(ex.map(one, ms))
    for m, n, o in rows:
        print(m, n, len(o), ",".join(o[:4]))
    print(f"RESULT merges={len(rows)} touch_code_roots={sum(n > 0 for _, n, _ in rows)} owe={sum(bool(o) for *_, o in rows)}"
          f" owe_product={sum(any(p.startswith('custom_components/') for p in o) for *_, o in rows)}"
          f" touched_but_free={sum(n > 0 and not o for _, n, o in rows)}")
