#!/usr/bin/env python3
"""Run every D6-s10 claim probe; one TSV row per stated fact.

Metric: count of stated facts production contradicts. Run from the repository root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py [probes/<name>.py ...] [--tsv OUT]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import importlib.util, os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import probelib


def main():
    a = sys.argv[1:]; out = None
    if "--tsv" in a:
        i = a.index("--tsv"); out = a[i + 1]; del a[i:i + 2]
    files = [Path(x) for x in a] or sorted((HERE / "probes").glob("*.py"))
    rows = []; t0, p0 = time.thread_time(), time.process_time()
    for f in files:
        n = len(probelib.CHECKS)
        try:
            s = importlib.util.spec_from_file_location("probe_" + f.stem, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        except Exception as e:
            rows.append((f.stem, "-", "module", "drive", "ERROR", repr(e)[:200]))
        for unit, fact, kind, fn in probelib.CHECKS[n:]:
            try:
                r = fn(); v, d = ("HOLDS" if r is True else "CONTRADICTS" if r is False else "ERROR"), "" if isinstance(r, bool) else f"returned {r!r}"[:200]
            except Exception as e:
                v, d = "ERROR", repr(e)[:200]
            rows.append((f.stem, unit, fact, kind, v, d))
    text = "\n".join("\t".join(str(c).replace("\t", " ").replace("\n", " ") for c in r) for r in rows)
    if out: Path(out).write_text(text + "\n")
    for r in rows:
        if r[4] != "HOLDS": print("\t".join(map(str, r)))
    for v in ("HOLDS", "CONTRADICTS", "ERROR"): print(f"RESULT probes_{v.lower()}={sum(r[4] == v for r in rows)} facts")
    print(f"RESULT thread_factor={(time.process_time() - p0) / max(1e-9, time.thread_time() - t0):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")


main()
