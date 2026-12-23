"""D6-s5 sub-verification: one row per ledger sentence. Run from a tree root:
   python3 <this dir>/run.py [--only N,N]   (prints n, finding, presence, verdict, evidence; TSV)."""
import json, os, sys, importlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.append("tools/audit")
import lib, text_ledger
from c_a import C
for m in ("c_b", "c_c", "c_d"):
    if (HERE / (m + ".py")).exists(): importlib.import_module(m)
S = json.load(open(HERE / "sentences.json"))
only = [int(x) for x in sys.argv[2].split(",")] if "--only" in sys.argv else None
cache = {}
for s in S:
    n = s["n"]
    if only and n not in only: continue
    if s["file"] not in cache:
        cache[s["file"]] = {u[-1] for u in text_ledger.units_of(s["file"], Path(s["file"]).read_text(), "D6")} if Path(s["file"]).exists() else set()
    present = s["sentence"] in cache[s["file"]]
    try:
        holds, ev = C[n]()
    except Exception as e:
        holds, ev = None, f"CHECK-ERROR {type(e).__name__}: {e}"[:300]
    v = "NC" if holds is None else ("HOLDS" if holds else "NOT")
    print("\t".join([str(n), s["id"], f"{s['file']}:{s['line']}", "present" if present else "gone", v, " ".join(str(ev).split())]), flush=True)
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
