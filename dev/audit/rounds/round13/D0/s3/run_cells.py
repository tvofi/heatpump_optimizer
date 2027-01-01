import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle
from concurrent.futures import ProcessPoolExecutor, as_completed
if __name__ == "__main__":
    out = "rows.jsonl"; done = {json.loads(l)["cell"] for l in open(out)} if os.path.exists(out) else set()
    todo = [c for c in open("cells.txt").read().split() if c not in done]
    with ProcessPoolExecutor(4) as ex, open(out, "a") as f:
        for fu in as_completed([ex.submit(oracle.one, (c, False)) for c in todo]):
            f.write(json.dumps(fu.result()) + "\n"); f.flush()
