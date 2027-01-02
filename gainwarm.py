"""The designer's own gain row (limits.py gain_row) at the outdoor temperatures its table leaves out. Run from his spike folder's path: gainwarm.py <spike folder>"""
import sys; sys.path.insert(0, sys.argv[1])
import limits as L, bare, spike as sp
from multiprocessing import Pool
if __name__ == "__main__":
    bare.lib(); sp._lib()
    with Pool(4) as p:
        for r in p.imap(L.gain_row, [(n, o) for o in (5, 10) for n in L.ROOMS], 1): print(r, flush=True)
