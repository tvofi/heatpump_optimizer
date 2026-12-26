"""Round 3 spike runner: runs explicit house indices with live progress and load provenance."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import concurrent.futures as cf
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import house3  # noqa: E402
import generality_matrix as M  # noqa: E402


def main():
    rows_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    args = sys.argv[3:]
    do_twin = "--no-twin" not in args
    force_cold = "--force-cold" in args
    source = "r2" if "--source-r2" in args else "r3"
    rows = json.loads(rows_path.read_text())["houses"]
    _, _, spec = M.load_population()

    idx_s = args[args.index("--idx") + 1]
    picks = [int(x) for x in idx_s.split(",") if x.strip()]
    jobs = [(i, rows[i], spec, do_twin, force_cold, source) for i in picks]

    t = time.time()
    workers = int(os.environ.get("HOUSE3_WORKERS", "1"))
    done = 0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with cf.ProcessPoolExecutor(workers) as ex, open(out_path, "a") as f:
        futs = {ex.submit(house3.one, j): j[0] for j in jobs}
        for fut in cf.as_completed(futs):
            o = fut.result()
            done += 1
            f.write(json.dumps(o, default=str) + "\n")
            f.flush()
            cy = [x[0] for x in o.get("cycles", [])]
            tw = o.get("twin")
            cr = o.get("cold_rerun")
            print(
                f"[{done}/{len(jobs)} @{round(time.time()-t,1)}s load={o.get('load_start')}->{o.get('load_end')}] "
                f"{o['source']} i={o['i']} {o['layout']} buf={o['buf']} hw={o['hw']} sz={o['house_size']} "
                f"clim={o['orig_climate']}->{o.get('climate')} day={o['day']} gfm={o.get('grid_fee_mode')} "
                f"pmax={o.get('p_max')} cyc={cy} lg={o.get('letgo_s')} kwh={o.get('kwh')} dhw={o.get('dhw_kwh')} "
                f"over={o.get('over_max')} over_cap={o.get('over_cap')} "
                f"oc={len(o.get('oc_diff', []))} tp={len(o.get('tp_diff', []))} capd={o.get('cap_diff')} "
                f"unr_s={o.get('unread_stored_count')} unr_e={len(o.get('unread_ents', []))} "
                f"cold={(None if not cr else ([x[0] for x in cr['cycles']], cr['kwh'], cr['over_cap']))} "
                f"twin={(None if not tw else (tw['confound_keys'], tw['changed_kwh'], tw['changed_writes'], tw['kwh'], tw['dhw_kwh']))} "
                f"err={o.get('error')}",
                flush=True,
            )
    print(f"DONE: source={source} houses={len(jobs)} wall={round(time.time()-t,1)}s", flush=True)


if __name__ == "__main__":
    main()
