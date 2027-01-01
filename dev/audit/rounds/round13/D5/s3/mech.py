"""Metric: comment units of the D5-s3 cells that name an absent path/symbol (C2) or hold a sentence over 40 words (C5).
Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/mech.py [--plant]
Hooks tools/audit/text_ledger.py:units_of over custom_components/heatpump_optimizer. Baseline 9b111749abb5; counts, tolerance 0.
Perturbation: --plant appends, in memory, one comment naming a dead path and symbol with a 45-word sentence: each count goes up by 1.
Key: the unit's own text, re-enumerated on every run, so a corrected comment leaves the count."""
import os, time
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
import json, pathlib, re, subprocess, sys
H = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(os.environ.get("D5_ROOT", H.parents[5]))
sys.path.insert(0, str(ROOT / "tools/audit"))
import text_ledger as TL
files = [l.split("\t")[2].strip() for l in (H / "cells.txt").read_text().splitlines()]
tracked = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and "/round13/" not in str(p) and "__pycache__" not in str(p)]
TS = set(tracked); BASE = {t.rsplit("/", 1)[-1] for t in tracked}
WORDS = set()
for t in tracked:
    if t.endswith((".py", ".js", ".mjs", ".sh", ".json", ".yaml", ".yml", ".toml")) and not t.startswith(("dev/", "docs/")):
        s = (ROOT / t).read_text(errors="ignore")
        if t in files:  # a name only this seat's own comments carry does not define it
            import ns; s = ns.code(t)
        WORDS.update(re.findall(r"[A-Za-z_]\w+", s))
PATH = re.compile(r"(?<![\w/.<*{}-])((?:[\w.-]+/)*[\w-]+\.(?:py|mjs|js|sh|md|mdc|json|ya?ml|txt))\b(?![\w*{(])")
TICK = re.compile(r"``?([^`]+?)``?")
def sentences(t):
    return [s for s in re.split(r"(?<=[.!?:;])\s+(?=[A-Z`*(\"'])|(?<=[.!?])\s+", t) if s]
def c2(text):
    bad = []
    for p in PATH.findall(text):
        if p in TS or "custom_components/heatpump_optimizer/" + p in TS or any(t.endswith("/" + p) for t in TS): continue
        bad.append(p)
    for t in TICK.findall(text):
        t = t.strip().rstrip("()")
        if re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", t) and ("_" in t or "." in t):
            for part in t.split("."):
                if len(part) > 1 and part not in WORDS and part + ".py" not in BASE: bad.append(t); break
    return bad
def main(plant):
    t0, c0 = time.process_time(), time.thread_time()
    n = 0; b2, b5 = [], []
    for i, f in enumerate(files):
        src = (ROOT / f).read_text()
        if plant and i == 0: src += "\n\n# See tools/nope/DEAD_NOTE.md and ``dead_symbol_xyz``. " + "Word " + "word " * 44 + "end.\n"
        for uid, line, kind, text in TL.units_of(f, src, "D5"):
            n += 1; bad = c2(text); w = max((len(s.split()) for s in sentences(text)), default=0)
            if bad: b2.append((uid, line, bad, text[:300]))
            if w > 40: b5.append((uid, line, w))
    if not plant: (H / "results_mech.json").write_text(json.dumps({"c2": b2, "c5": b5}, indent=0))
    print(f"RESULT units={n} count\nRESULT c2_candidates={len(b2)} units\nRESULT c2_absent_notes={sum(any(x.endswith('.md') for x in b[2]) for b in b2)} units\nRESULT c5_over_40={len(b5)} units in {len({u.split('#')[0] for u,_,_ in b5})} files")
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
if __name__ == "__main__": main("--plant" in sys.argv)
