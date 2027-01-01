#!/usr/bin/env python3
"""D7.M7 enumerator: every arch-score site of the baseline, one `SITE <metric> <where>` line, then the vector.

Metric: each SCORE_METRICS / GATE_ONLY counter of tools/audit/archscore/vector.py:measure, and its sites.
Run (from the root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py [ROOT] [--vector-only]
Expected: the RESULT lines in REPORT.md, tolerance 0 (static counts). Baseline 9b111749; Linux container, 4 cores.
Hooks: vector.measure and the per-metric site functions over the production tree. AppleDouble `._*` files are left out.
The counters are independent, so they run in up to 4 processes; the merged vector equals the serial one.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import contextlib
import shutil
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[6]
sys.path[:0] = [str(REPO / "tools/audit")]
from archscore import counters as K, vector  # noqa: E402
from archscore.metrics import (common as C, footprint, hub_solve_writes, layering, literal_clones,  # noqa: E402
                               shared_inplace_writes)

JOBS = ("structure", "hub_solve_writes", "shared_inplace_writes", "untyped_payload_keys", "family_splits",
        "public_unused", "footprint", "layering", "literal_clone_copies", "card", "shape_copies",
        "reflective_writes", "computed_attr_access", "family_orphan_overrides", "unread_private_globals")


@contextlib.contextmanager
def clean(root):
    with tempfile.TemporaryDirectory(prefix="d7s4_") as t:
        shutil.copytree(Path(root) / "custom_components", Path(t) / "custom_components",
                        ignore=shutil.ignore_patterns("._*", "__pycache__"))
        yield Path(t)


def _job(arg):
    root, name = arg
    t0 = time.time()
    v = vector.measure(Path(root), only={name})
    return name, v, time.time() - t0


def fast_vector(root, times=None):
    out = {}
    with clean(root) as t, ProcessPoolExecutor(4) as ex:
        for name, v, dt in ex.map(_job, [(str(t), n) for n in JOBS]):
            out.update(v)
            if times is not None:
                times[name] = round(dt, 1)
    return out


def _sites(arg):
    root, what = arg
    t = Path(root)
    out = []
    if what == "literal":
        for key, occ in sorted(literal_clones.specs(t).items(), key=lambda kv: str(kv[1])):
            out.append(f"literal_clone {len(occ)} " + " ".join(f"{m}:{ln}" for m, ln in occ))
    elif what == "dup":
        S = vector.load_structure(t)
        S.PACKAGE_DIR = t / "custom_components/heatpump_optimizer"
        trees = [(p, C.parsed(p, t)) for p in sorted(S.PACKAGE_DIR.rglob("*.py"))]
        for g in K.gapped_clones(S, trees):
            out.append("duplication " + " | ".join(f"{Path(a).name}:{l}:{b}" for a, b, l in g))
    elif what == "params":
        out += [f"params {m}" for m in footprint.params_over_10_sites(K.trees(t))]
    elif what == "layer":
        d = layering.measure(t)["details"]
        out += [f"private_cross {x}" for x in d["crossings"]] + [f"layer {x}" for x in d["violations"]]
    else:
        mod = {"hub": hub_solve_writes, "shared": shared_inplace_writes}[what]
        d = mod.measure(t)["details"]
        out += [f"{what} {x}" for x in d["sites"]] + [f"{what}_borrow {x}" for x in d.get("borrow_restore", [])]
    return out


def main(argv):
    root = next((a for a in argv if not a.startswith("--")), str(REPO))
    times = {}
    if "--vector-only" not in argv:
        with clean(root) as t, ProcessPoolExecutor(4) as ex:
            for part in ex.map(_sites, [(str(t), w) for w in ("literal", "dup", "params", "layer", "hub", "shared")]):
                for line in part:
                    print("SITE", line)
    v = fast_vector(root, times)
    for k in sorted(v):
        print(f"RESULT {k}={v[k]} count" if isinstance(v[k], (int, float)) else f"NOTE {k}={str(v[k])[:200]}")
    print("NOTE job seconds", times)


if __name__ == "__main__":
    main(sys.argv[1:])
