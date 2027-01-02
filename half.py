"""The rest of the table, the most deciding runs first."""
import json
from multiprocessing import Pool
import worth as w
WANT = """half two_zone all power dhw outdoor lower floor_return indoor
half store all buffer outdoor lower floor_return power dhw
half one_zone_dhw all floor_return outdoor power dhw indoor
tight radiators all indoor power outdoor
tight store_one all buffer dhw outdoor"""


def main():
    jobs = []
    for line in WANT.splitlines():
        truth, name, *ks = line.split()
        first = w.sets_of(name)[0]
        jobs += [(name, truth, x, first[x], 3.0, 3.0) for x in (k if k in ("all",) else "-" + k for k in ks)]
    with Pool(2) as pool:
        for out in pool.imap(w.job, jobs):
            print(json.dumps(out), flush=True)


if __name__ in ("__main__",):
    main()
