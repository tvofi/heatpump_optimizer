#!/usr/bin/env python3
"""D7.M7: per cell (one package module), how many arch-score sites it holds at ROOT, one CELL line each.

Metric: sites of duplication_copies, literal_clone_copies, params_over_10, private_cross_module, layer_violations,
coordinator_private_reach, coord_footprint (charged statements) by the module they sit in; the zero-valued censuses
(hub_solve, shared_inplace, untyped_payload_keys, family_splits, import_cycle, dead_members) are in arch_sites.py.
Run (from the root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_cells.py [ROOT]
Expected: 160 CELL lines, RESULT cells=160, tolerance 0. Baseline 9b111749; Linux container, 4 cores.
Hooks: the archscore site functions over the production modules. Perturbation: ROOT with patches/ applied.
"""
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arch_sites import REPO, clean  # noqa: E402  (pins the threads first)
from archscore import counters as K, vector  # noqa: E402
from archscore.metrics import footprint, layering, literal_clones  # noqa: E402

COLS = ("dup", "literal", "params", "private", "layer", "reach", "footprint")


def part(arg):
    root, what = Path(arg[0]), arg[1]
    out = Counter()
    if what == "structure":
        load, seen = vector.load_structure, []

        def recording(r):
            S = load(r)
            measure = S.measure

            def measured():
                sites, clones = S.private_reach_sites, S.duplicate_clones
                S.private_reach_sites = lambda roles: [seen.append(("reach", s)) or s for s in sites(roles)]
                S.duplicate_clones = lambda *a, **k: [seen.append(("dup", g)) or g for g in clones(*a, **k)]
                return measure()
            S.measure = measured
            return S
        vector.load_structure = recording
        with tempfile.TemporaryDirectory(prefix="d7s4_flat_") as flat:
            K.flatten(root, Path(flat), inline=True)
            vector.structure_rows(Path(flat))
        for kind, x in seen:
            for site in (x if kind == "dup" else [x]):
                out[Path(str(site[0])).stem, kind] += 1
                if kind == "reach":
                    print("SITE reach", site, file=sys.stderr)
    elif what == "literal":
        for occ in literal_clones.specs(root).values():
            for m, _ln in occ:
                out[m.split(".")[-1], "literal"] += 1
    elif what == "layer":
        d = layering.measure(root)["details"]
        for x in d["crossings"]:
            out[x.split(" ")[0], "private"] += 1
        for x in d["violations"]:
            out[x.split(" ")[0], "layer"] += 1
    else:
        for m in footprint.params_over_10_sites(K.trees(root)):
            out[m.split(".")[0], "params"] += 1
        for x in footprint.measure(root)["charged"]:
            name, n = x.rsplit(":", 1)
            out[name.split(".")[0], "footprint"] += int(n)
    return out


def main(root):
    got = Counter()
    with clean(root) as t, ProcessPoolExecutor(4) as ex:
        for c in ex.map(part, [(str(t), w) for w in ("structure", "literal", "layer", "footprint")]):
            got.update(c)
    rows = defaultdict(dict)
    for (m, k), n in got.items():
        rows[m][k] = n
    cells = [Path(x.split()[-1]).stem for x in (Path(__file__).parent / "cells.txt").open() if x.strip()]
    for m in cells:
        print("CELL", m, " ".join(f"{k}={rows[m].get(k, 0)}" for k in COLS))
    for k in COLS:
        print(f"RESULT sites_{k}={sum(n for (_, c), n in got.items() if c == k)} count")
    print("NOTE outside the cells:", sorted(set(rows) - set(cells)))
    print(f"RESULT cells={len(cells)} count")
    print(f"RESULT cells_with_a_site={sum(1 for m in cells if any(rows[m].get(k) for k in COLS))} count")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else REPO)
