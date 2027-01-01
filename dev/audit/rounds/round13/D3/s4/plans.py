"""Index this seat's mutants and precompute each one's function-code swap.

metric: sites of the d3-sites universe in the files listed, with the swap class of each (swap, noswap, same-bytecode)
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/plans.py FILES.txt OUTDIR
expected: 2951 sites; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import collections, json, marshal, os, sys
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = ["tests", os.path.dirname(os.path.abspath(__file__))]
import mutation_table as mt, forkdrive as fd
def one(m):
    p = fd.swap_plan(m); return marshal.dumps(p if p is None or p == "same" else list(p.items()))
if __name__ == "__main__":
    rows, out = mt.read_rows(), Path(sys.argv[2])
    inv = mt.inventory([Path(l.strip()).absolute() for l in open(sys.argv[1])]); seen = collections.Counter()
    for s in inv:
        k = f"{s['file']}:{s['line']} {s['kind']}"; seen[k] += 1; s["key"] = k + (f" ~{seen[k]}" if seen[k] > 1 else "")
        a = mt.ledger_key(s); s["ledger"] = a
        s["killer"] = rows["killed_by"].get(a, {}).get("killed_by"); s["triage"] = rows["survivor_triage"].get(a)
    with Pool(4) as p: plans = p.map(one, inv, chunksize=20)
    json.dump(inv, open(out / "inv.json", "w")); marshal.dump({s["key"]: b for s, b in zip(inv, plans)}, open(out / "plans.bin", "wb"))
    open(out / "all.txt", "w").write("\n".join(s["key"] for s in inv))
    c = collections.Counter("same" if (x := marshal.loads(b)) == "same" else "noswap" if x is None else "swap" for b in plans)
    print("RESULT sites", len(inv), "keys", len(set(s["key"] for s in inv)), dict(c))
