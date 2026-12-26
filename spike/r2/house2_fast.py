"""Round 2 spike runner v2: streams each house as it finishes (as_completed),
supports explicit index lists (--idx) or sharding (K/N), and prints live progress.
Also skips duplicate twin solves when day == "ordinary"."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import concurrent.futures as cf
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import house2  # noqa: E402
import generality_matrix as M  # noqa: E402


def main():
    rows_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    args = sys.argv[3:]
    do_twin = "--no-twin" not in args
    force_cold = "--force-cold" in args
    rows = json.loads(rows_path.read_text())["houses"]
    _, _, spec = M.load_population()

    if "--idx" in args:
        idx_s = args[args.index("--idx") + 1]
        picks = [int(x) for x in idx_s.split(",") if x.strip()]
        jobs = [(i, rows[i], spec, do_twin, force_cold) for i in picks]
    else:
        shard = next((a for a in args if "/" in a), "0/1")
        k, n = map(int, shard.split("/"))
        jobs = [(i, r, spec, do_twin, force_cold) for i, r in enumerate(rows) if i % n == k]

    t = time.time()
    workers = int(os.environ.get("HOUSE2_WORKERS", "4"))
    done = 0
    with cf.ProcessPoolExecutor(workers) as ex, open(out_path, "a") as f:
        futs = {ex.submit(house2.one, j): j[0] for j in jobs}
        for fut in cf.as_completed(futs):
            o = fut.result()
            done += 1
            f.write(json.dumps(o, default=str) + "\n")
            f.flush()
            cy = [x[0] for x in o.get("cycles", [])]
            tw = o.get("twin")
            cr = o.get("cold_rerun")
            print(
                f"[{done}/{len(jobs)} @{round(time.time()-t,1)}s] i={o['i']} {o['layout']} buf={o['buf']} "
                f"hw={o['hw']} sz={o['house_size']} clim={o['orig_climate']} day={o['day']} "
                f"pmax={o.get('p_max')} cyc={cy} lg={o.get('letgo_s')} kwh={o.get('kwh')} dhw={o.get('dhw_kwh')} "
                f"sat={o.get('saturated')} over={o.get('over_max')} over_cap={o.get('over_cap')} "
                f"cold={(None if not cr else ([x[0] for x in cr['cycles']], cr['kwh']))} "
                f"twin={(None if not tw else ([x[0] for x in tw['cycles']], tw['changed_kwh'], tw['changed_writes']))} "
                f"err={o.get('error')}",
                flush=True,
            )
    print(f"DONE: houses={len(jobs)} wall={round(time.time()-t,1)}s", flush=True)


if __name__ == "__main__":
    main()
