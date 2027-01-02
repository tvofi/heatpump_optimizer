"""Simulate every kind of house once and keep what a 10-minute cycle reads. COMMAND: python3 make.py <folder> [only-prefix]"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys
from multiprocessing import Pool
import numpy as np
import rooms_sim as R
R.DT = 1 / 15.0
N, DAYS = 40, 21
TRUE = dict(ua=(.4, 2.5), mass=(50, 260))
LIGHT = dict(ua=(.8, 2.5), mass=(50, 90))
K = {}
for near in (.05, .1, .15, .2, .3):
    K[f"bad {near}"] = dict(TRUE, near=near)
for c in ("blocks", "onoff", "modulate"):
    K[f"true {c}"] = dict(TRUE, control=c); K[f"light {c}"] = dict(LIGHT, control=c)
    K[f"true {c} tank"] = dict(TRUE, control=c, tank=True); K[f"bad .15 {c} tank"] = dict(TRUE, control=c, tank=True, near=.15)
K["bad .15 onoff"] = dict(TRUE, near=.15, control="onoff"); K["bad .15 modulate"] = dict(TRUE, near=.15, control="modulate")
K["leaky light"] = dict(ua=(2., 3.), mass=(50, 90))
K["floor"] = dict(TRUE, emitter="floor"); K["fan"] = dict(TRUE, emitter="fan"); K["fan light"] = dict(LIGHT, emitter="fan")
K["floor bad .2"] = dict(TRUE, emitter="floor", near=.2); K["fan bad .2"] = dict(TRUE, emitter="fan", near=.2)
for who, base in (("true", TRUE), ("light", LIGHT)):
    K[f"{who} sun"] = dict(base, sunny=.05); K[f"{who} sun with the heat"] = dict(base, sunny=.05, synced=True)
    K[f"{who} stove"] = dict(base, stove=.7); K[f"{who} stove with the heat"] = dict(base, stove=.7, synced=True)
    K[f"{who} airing"] = dict(base, airing=1.6); K[f"{who} airing with the heat"] = dict(base, airing=2., synced=True)
    K[f"{who} boost daily"] = dict(base, boost=1.)
K["true 0.5 K sensor"] = dict(TRUE, quant=.5); K["true 1 K sensor"] = dict(TRUE, quant=1.); K["light 1 K sensor"] = dict(LIGHT, quant=1.)
K["bad .15 0.5 K sensor"] = dict(TRUE, quant=.5, near=.15); K["bad .15 1 K sensor"] = dict(TRUE, quant=1., near=.15)
K["true mild"] = dict(TRUE); K["light mild"] = dict(LIGHT); K["bad .15 mild"] = dict(TRUE, near=.15)
K["true cold"] = dict(TRUE); K["light cold"] = dict(LIGHT); K["bad .15 cold"] = dict(TRUE, near=.15)
for who, base in (("true", TRUE), ("light", LIGHT), ("bad .15", dict(TRUE, near=.15)), ("bad .25", dict(TRUE, near=.25))):
    K[f"{who} cycle"] = dict(base, control="cycle")
K["moved"] = dict(TRUE, near=.15)
T_OUT = {"mild": 8.0, "cold": -12.0}


def one(a):
    i, name, folder = a; h = dict(K[name]); ua, mass = h.pop("ua"), h.pop("mass"); rng = np.random.default_rng(100 + i)
    o = R.run(R.house(N, rng, ua=ua, mass=mass, emitter=h.pop("emitter", "radiator"), **h), DAYS, T_OUT.get(name.split()[-1], 0.0),
              **({"move_day": 10} if name in ("moved",) else {}))
    g = R.cycles(o, 12); np.savez_compressed(f"{folder}/{name.replace(' ', '_')}.npz", **g); return name


if __name__ == "__main__":
    folder = sys.argv[1]; os.makedirs(folder, exist_ok=True); pre = sys.argv[2] if len(sys.argv) > 2 else ""
    with Pool(3) as p:
        for n in p.imap_unordered(one, [(i, n, folder) for i, n in enumerate(K) if n.startswith(pre)]):
            print(n, flush=True)
