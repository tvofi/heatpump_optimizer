"""D0.M8: runs the cells a list names through `oracle.one`, unchanged, and appends one row per cell (no measurement of its own).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/run_cells.py CELLS.txt ROWS.jsonl [JOBS=4]
A cell that already has a row in ROWS.jsonl is not run again."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle
from concurrent.futures import ProcessPoolExecutor, as_completed

if __name__ == "__main__":
    cells, out = sys.argv[1:3]; jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    done = {json.loads(l)["cell"] for l in open(out)} if os.path.exists(out) else set()
    todo = [c for c in open(cells).read().split() if c not in done]
    with ProcessPoolExecutor(jobs) as ex, open(out, "a") as f:
        for n, fu in enumerate(as_completed([ex.submit(oracle.one, (c, False)) for c in todo]), 1):
            f.write(json.dumps(fu.result()) + "\n"); f.flush(); print(n, len(todo), flush=True)
