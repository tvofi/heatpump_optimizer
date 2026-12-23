"""Builds LEDGER.tsv for fi.json from parts/*.tsv, running every probe the parts name.

Metric: rows per verdict over every D6 unit of fi.json; a `true` row counts only when each probe it names ran and
returned ok, so the count is keyed on what production returns, not on the text.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s10/assemble.py
then: python3 tools/audit/text_ledger.py check --dim D6 dev/audit/rounds/round12/D6/s10/LEDGER.tsv --plant custom_components/heatpump_optimizer/translations/fi.json
"""
import os
for _k in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"): os.environ.setdefault(f"{_k}_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import collections, importlib, sys, traceback
from pathlib import Path
HERE = Path("dev/audit/rounds/round12/D6/s10")
sys.path[:0] = [".", str(HERE)]
import pairs

def clean(s): return " ".join(str(s).split()) or "-"

def run_probes():
    out = {}
    for f in sorted((HERE / "probes").glob("*.py")):
        if f.stem == "example": continue
        mod = importlib.import_module(f"probes.{f.stem}")
        for name, fn in mod.PROBES.items():
            try: ok, res = fn(); out[name] = (bool(ok), clean(res)[:400], f.name)
            except Exception as e: out[name] = (None, f"{type(e).__name__}: {e}"[:200], f.name)
    return out

def main():
    units, probes = pairs.rows(), run_probes()
    given, order = {}, sorted((HERE / "parts").glob("*.tsv"))   # overrides.tsv sorts after c*.tsv and wins
    for f in order:
        for l in f.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = (l.split("\t") + [""] * 5)[:5]; given[r[0].split("#")[-1]] = r[1:]
    bytext = {}
    for u, p, e, f in units:
        k = u.split("#")[1]
        if k in given: bytext.setdefault((e, f), given[k])
    cnt, demoted, out = collections.Counter(), [], ["\t".join("unit line kind command result verdict truth".split())]
    for u, p, e, f in units:
        k = u.split("#")[1]
        r = given.get(k) or bytext.get((e, f))
        if r is None: cnt["missing"] += 1; continue
        kind, names, verdict, note = r
        if kind == "no-claim": out.append("\t".join((u, "0", kind, "-", "-", "-", clean(note)))); cnt[kind] += 1; continue
        ns = [n.strip() for n in names.split(",") if n.strip() not in ("", "-")]
        got = [probes.get(n, (None, "no such probe", "-")) for n in ns]
        if verdict == "true" and (not got or not all(g[0] for g in got)):
            demoted.append((k, names, [g[:2] for g in got])); verdict, note = "unverifiable", "the named probe did not confirm it"
        cmd = "assemble.py " + ",".join(ns) if ns else "pairs.py (read against the English and the code)"
        res = clean("; ".join(g[1] for g in got))[:600] if got else "no executed probe decides it"
        out.append("\t".join((u, "0", "claim", cmd, res, verdict, clean(note) if verdict != "true" else "-"))); cnt[verdict] += 1
    (HERE / "LEDGER.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    for k in ("true", "false", "stale", "unverifiable", "no-claim", "missing"): print(f"RESULT {k.replace('-', '_')}={cnt[k]} units")
    print(f"RESULT probes={len(probes)} probes\nRESULT probe_errors={sum(v[0] is None for v in probes.values())} probes\nRESULT demoted={len(demoted)} units")
    if "-v" in sys.argv:
        for d in demoted: print("  demoted", *d)
        for n, v in probes.items():
            if v[0] is None: print("  error", n, v[1])

if __name__ == "__main__": main()
