"""The frost-leg builder's eight-day house (eight.py over house_run.py), with the plant's seed chosen: orig.py SEED then eight.py's arguments."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
seed = int(sys.argv.pop(1))
import house_run as h
_house, _seed = h.hp.House, seed
h.hp.House = lambda c, p, s, t, *a, **k: _house(c, p, _seed, t, *a, **k)
exec(compile(open(here + "/eight.py").read(), "eight.py", "exec"))
