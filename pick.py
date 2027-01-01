"""The rest of the table, the most deciding runs first."""
import json
from multiprocessing import Pool
import worth as w
WANT = """lossy store buffer floor_return
tight one_zone_dhw all indoor power dhw outdoor floor_return
lossy radiators all indoor power outdoor
tight two_zone all indoor power dhw outdoor lower floor_return
lossy store_one all buffer dhw outdoor
crossed one_zone_dhw all indoor power dhw outdoor
tight store all buffer outdoor power indoor
lossy mild all indoor power dhw outdoor"""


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
